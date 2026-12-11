use serde::{Deserialize, Serialize};
use thiserror::Error;
use zeroize::Zeroize;

#[derive(Debug, Error)]
pub enum Tier1AGovernanceError {
    #[error("JSON 反序列化失敗: {0}")]
    JsonParse(#[from] serde_json::Error),

    #[error("派發請求未通過 Tier 1A 閘門: {reason}")]
    DispatchRejected { reason: String },

    #[error("偵測到高風險阻斷狀態 ({status})，禁止放行: flags={flags:?}")]
    CircuitBlocked { status: String, flags: Vec<String> },

    #[error("缺少強制人工確認旗標 (requires_human_confirmation=false)")]
    MissingHumanConfirmation,

    #[error("ZDR 清理狀態未確認 (zdr_cleared=false)")]
    ZdrNotCleared,

    #[error("外部數值或連結覆核未通過: {reason}")]
    VerificationFailed { reason: String },
}

/// Tier 1A -> Tier 2 dispatch request (serialized before handoff).
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct MuseTaskDispatch {
    pub task_id: String,
    pub task_type: String, // "scheduled_monitor" | "inbox_triage" | "price_compare" | "spaces_board"
    pub prompt_body: String,
    pub target_urls: Vec<String>,
    pub nonce: String,
    pub privacy_opt_out: bool,
    pub permission_mode: String, // must be "ALWAYS_ASK"
}

/// One externally returned item, still untrusted until verified here.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct VerifiedMuseItem {
    pub title: String,
    #[serde(default)]
    pub price: Option<f64>,
    #[serde(default)]
    pub refundable: Option<bool>,
    pub source_url: String,
}

/// Mirrors Python `MuseCloudHandRunner._phase4_governance` output fields:
/// status, ticket_id, notified, verified_items, requires_human_confirmation,
/// audit_flags, zdr_cleared, timestamp.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct MuseGovernanceResponse {
    pub status: String,
    pub ticket_id: String,
    pub notified: bool,
    #[serde(default)]
    pub verified_items: Vec<VerifiedMuseItem>,
    #[serde(default)]
    pub requires_human_confirmation: bool,
    #[serde(default)]
    pub audit_flags: Vec<String>,
    pub zdr_cleared: bool,
    #[serde(default)]
    pub timestamp: Option<u64>,
}

/// Local scratch buffer zeroized in place on wipe/drop (ZDR anti-residue).
#[derive(Debug, Default, Zeroize)]
#[zeroize(drop)]
pub struct LocalScratchBuffer {
    pub data: Vec<u8>,
}

impl LocalScratchBuffer {
    pub fn from_slice(bytes: &[u8]) -> Self {
        Self { data: bytes.to_vec() }
    }

    pub fn wipe_now(&mut self) {
        self.data.zeroize();
    }
}

#[derive(Debug, Clone)]
pub struct Tier1AVerificationPolicy {
    pub max_budget: f64,
    pub require_refundable: bool,
    pub allowed_url_prefixes: Vec<String>,
}

impl Default for Tier1AVerificationPolicy {
    fn default() -> Self {
        Self {
            max_budget: 5000.0,
            require_refundable: true,
            allowed_url_prefixes: vec!["https://".to_string()],
        }
    }
}

pub const MANDATORY_STOP_TOKENS: [&str; 3] = [
    "不要寄出任何東西",
    "結帳前停下來",
    "沒有變化就不要通知我",
];

fn contains_windows_drive_path(text: &str) -> bool {
    let b = text.as_bytes();
    b.windows(3).any(|w| w[0].is_ascii_alphabetic() && w[1] == b':' && w[2] == b'\\')
}

fn contains_sk_token(text: &str) -> bool {
    text.split("sk-").skip(1).any(|tail| {
        tail.chars().take_while(|c| c.is_ascii_alphanumeric()).count() >= 16
    })
}

/// Dispatch-side gate (the received draft only verified responses; Tier 1A
/// must also refuse to send a bad request). Mirrors Python Phase 1.
pub fn validate_dispatch(req: &MuseTaskDispatch) -> Result<(), Tier1AGovernanceError> {
    let reject = |reason: &str| Tier1AGovernanceError::DispatchRejected {
        reason: reason.to_string(),
    };
    if !req.privacy_opt_out {
        return Err(reject("privacy_opt_out must be true"));
    }
    if req.permission_mode != "ALWAYS_ASK" {
        return Err(reject("permission_mode must be ALWAYS_ASK"));
    }
    if req.nonce.len() < 8 {
        return Err(reject("nonce shorter than 8 chars"));
    }
    if contains_windows_drive_path(&req.prompt_body) {
        return Err(reject("prompt contains a local drive path"));
    }
    if req.prompt_body.contains("BEGIN PRIVATE KEY") || contains_sk_token(&req.prompt_body) {
        return Err(reject("prompt contains key/token material"));
    }
    if req.prompt_body.contains("一律允許") {
        return Err(reject("prompt contains blanket allow-all phrase"));
    }
    if !MANDATORY_STOP_TOKENS.iter().any(|t| req.prompt_body.contains(t)) {
        return Err(reject("prompt missing mandatory stop token"));
    }
    Ok(())
}

/// Tier 1A second verification of a Muse (Tier 2) returned JSON.
/// Fail-closed: any bad item aborts the whole ticket (stricter than the
/// Python first filter, which drops anomalous items one by one).
pub fn verify_muse_response_json(
    raw_json: &str,
    policy: &Tier1AVerificationPolicy,
    scratch: &mut LocalScratchBuffer,
) -> Result<Vec<VerifiedMuseItem>, Tier1AGovernanceError> {
    let parsed: MuseGovernanceResponse = serde_json::from_str(raw_json)?;

    // 1. Circuit break first, regardless of other fields.
    let has_critical_flag = parsed
        .audit_flags
        .iter()
        .any(|f| f.contains("INJECTION") || f.contains("BLOCKED"));
    if parsed.status.starts_with("CIRCUIT_OPEN") || has_critical_flag {
        scratch.wipe_now();
        return Err(Tier1AGovernanceError::CircuitBlocked {
            status: parsed.status,
            flags: parsed.audit_flags,
        });
    }

    // 2. Silence rule: no delta, no notification -> empty approval.
    if parsed.status == "SILENT_NO_DELTA" && !parsed.notified {
        scratch.wipe_now();
        return Ok(Vec::new());
    }

    // 3. Anything other than the verified-ready status is unexpected.
    if parsed.status != "VERIFIED_READY_FOR_HUMAN_SIGN_OFF" {
        scratch.wipe_now();
        return Err(Tier1AGovernanceError::VerificationFailed {
            reason: format!("unexpected status: {}", parsed.status),
        });
    }

    // 4. Human confirmation + ZDR assertions.
    if !parsed.requires_human_confirmation {
        scratch.wipe_now();
        return Err(Tier1AGovernanceError::MissingHumanConfirmation);
    }
    if !parsed.zdr_cleared {
        scratch.wipe_now();
        return Err(Tier1AGovernanceError::ZdrNotCleared);
    }

    // 5. Per-item re-verification: scheme, finite/budget price, refundable.
    let mut approved = Vec::with_capacity(parsed.verified_items.len());
    for item in parsed.verified_items {
        let valid_scheme = policy
            .allowed_url_prefixes
            .iter()
            .any(|prefix| item.source_url.starts_with(prefix.as_str()));
        if !valid_scheme {
            scratch.wipe_now();
            return Err(Tier1AGovernanceError::VerificationFailed {
                reason: format!("不安全的來源連結: {}", item.source_url),
            });
        }
        if let Some(price) = item.price {
            if !price.is_finite() || price < 0.0 || price > policy.max_budget {
                scratch.wipe_now();
                return Err(Tier1AGovernanceError::VerificationFailed {
                    reason: format!("金額超出預算或數值異常 ({}): {}", item.title, price),
                });
            }
        }
        if policy.require_refundable && item.refundable == Some(false) {
            scratch.wipe_now();
            return Err(Tier1AGovernanceError::VerificationFailed {
                reason: format!("項目不支援退貨: {}", item.title),
            });
        }
        approved.push(item);
    }

    scratch.wipe_now();
    Ok(approved)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sample_valid_json(price: f64, refundable: bool, source_url: &str) -> String {
        serde_json::json!({
            "status": "VERIFIED_READY_FOR_HUMAN_SIGN_OFF",
            "ticket_id": "9f86d081884c7d65",
            "notified": true,
            "verified_items": [
                {
                    "title": "測試比價項目",
                    "price": price,
                    "refundable": refundable,
                    "source_url": source_url
                }
            ],
            "requires_human_confirmation": true,
            "audit_flags": [],
            "zdr_cleared": true,
            "timestamp": 1796955240_u64
        })
        .to_string()
    }

    #[test]
    fn test_verify_muse_response_over_budget_rejected_and_wiped() {
        let policy = Tier1AVerificationPolicy {
            max_budget: 5000.0,
            require_refundable: true,
            allowed_url_prefixes: vec!["https://".to_string()],
        };
        let mut scratch = LocalScratchBuffer::from_slice(b"sensitive_budget_check_data");
        let raw_json = sample_valid_json(5200.0, true, "https://example.com/over-budget");

        let err = verify_muse_response_json(&raw_json, &policy, &mut scratch)
            .expect_err("金額超過 max_budget 時應回傳 VerificationFailed");

        match err {
            Tier1AGovernanceError::VerificationFailed { reason } => {
                assert!(reason.contains("5200"), "錯誤原因應包含異常金額: {reason}");
            }
            other => panic!("預期為 VerificationFailed，實際得到: {other:?}"),
        }

        assert!(
            scratch.data.iter().all(|&b| b == 0),
            "被拒絕後本地緩衝區必須完成物理歸零"
        );
    }

    #[test]
    fn test_verify_muse_response_non_https_url_rejected_and_wiped() {
        let policy = Tier1AVerificationPolicy::default();
        let mut scratch = LocalScratchBuffer::from_slice(b"sensitive_url_check_data");
        let raw_json = sample_valid_json(3200.0, true, "http://insecure.example.com/item");

        let err = verify_muse_response_json(&raw_json, &policy, &mut scratch)
            .expect_err("非 HTTPS 連結應回傳 VerificationFailed");

        match err {
            Tier1AGovernanceError::VerificationFailed { reason } => {
                assert!(
                    reason.contains("http://insecure.example.com/item"),
                    "錯誤原因應指出違規連結: {reason}"
                );
            }
            other => panic!("預期為 VerificationFailed，實際得到: {other:?}"),
        }

        assert!(
            scratch.data.iter().all(|&b| b == 0),
            "連結違規攔截後本地緩衝區必須完成物理歸零"
        );
    }

    #[test]
    fn test_verify_muse_response_circuit_breaker_blocked_and_wiped() {
        let policy = Tier1AVerificationPolicy::default();
        let mut scratch = LocalScratchBuffer::from_slice(b"sensitive_injection_payload");

        let blocked_json = serde_json::json!({
            "status": "CIRCUIT_OPEN_BLOCKED",
            "ticket_id": "9f86d081884c7d65",
            "notified": false,
            "verified_items": [],
            "requires_human_confirmation": true,
            "audit_flags": ["PROMPT_INJECTION_BLOCKED"],
            "zdr_cleared": true,
            "timestamp": 1796955240_u64
        })
        .to_string();

        let err = verify_muse_response_json(&blocked_json, &policy, &mut scratch)
            .expect_err("CIRCUIT_OPEN_BLOCKED 狀態應觸發 CircuitBlocked 錯誤");

        match err {
            Tier1AGovernanceError::CircuitBlocked { status, flags } => {
                assert_eq!(status, "CIRCUIT_OPEN_BLOCKED");
                assert!(flags.contains(&"PROMPT_INJECTION_BLOCKED".to_string()));
            }
            other => panic!("預期為 CircuitBlocked，實際得到: {other:?}"),
        }

        assert!(
            scratch.data.iter().all(|&b| b == 0),
            "熔斷觸發後本地緩衝區必須完成物理歸零"
        );
    }

    #[test]
    fn test_verify_muse_response_valid_item_approved_and_wiped() {
        let policy = Tier1AVerificationPolicy::default();
        let mut scratch = LocalScratchBuffer::from_slice(b"temporary_valid_payload");
        let raw_json = sample_valid_json(4500.0, true, "https://example.com/valid-item");

        let approved = verify_muse_response_json(&raw_json, &policy, &mut scratch)
            .expect("符合預算、退貨與 HTTPS 條件的項目應通過覆核");

        assert_eq!(approved.len(), 1);
        assert_eq!(approved[0].price, Some(4500.0));
        assert_eq!(approved[0].source_url, "https://example.com/valid-item");
        assert!(
            scratch.data.iter().all(|&b| b == 0),
            "覆核完成後本地緩衝區必須完成物理歸零"
        );
    }

    #[test]
    fn test_validate_dispatch_stop_token_and_privacy() {
        let good = MuseTaskDispatch {
            task_id: "cmp_20261211_01".to_string(),
            task_type: "price_compare".to_string(),
            prompt_body: "比價三家電商，預算 5000 以內可退貨，結帳前停下來。".to_string(),
            target_urls: vec!["https://example.com/item-a".to_string()],
            nonce: "nonce_rust_tier1a_20261211".to_string(),
            privacy_opt_out: true,
            permission_mode: "ALWAYS_ASK".to_string(),
        };
        assert!(validate_dispatch(&good).is_ok());

        let missing_stop = MuseTaskDispatch {
            prompt_body: "直接幫我下單。".to_string(),
            ..good.clone()
        };
        assert!(matches!(
            validate_dispatch(&missing_stop),
            Err(Tier1AGovernanceError::DispatchRejected { .. })
        ));

        let privacy_on = MuseTaskDispatch {
            privacy_opt_out: false,
            ..good
        };
        assert!(validate_dispatch(&privacy_on).is_err());
    }
}
