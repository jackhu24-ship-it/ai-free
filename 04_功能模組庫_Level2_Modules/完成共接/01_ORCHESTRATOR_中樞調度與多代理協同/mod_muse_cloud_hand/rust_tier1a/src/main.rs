use phantom_muse_tier1a_bridge::{
    validate_dispatch, verify_muse_response_json, LocalScratchBuffer, MuseTaskDispatch,
    Tier1AVerificationPolicy,
};

fn main() {
    // 1. Build + validate the Tier 1A -> Tier 2 dispatch request.
    let dispatch = MuseTaskDispatch {
        task_id: "cmp_20261211_01".to_string(),
        task_type: "price_compare".to_string(),
        prompt_body: "比價三家電商，預算 5000 以內可退貨，結帳前停下來。".to_string(),
        target_urls: vec!["https://example.com/item-a".to_string()],
        nonce: "nonce_rust_tier1a_20261211".to_string(),
        privacy_opt_out: true,
        permission_mode: "ALWAYS_ASK".to_string(),
    };
    if let Err(err) = validate_dispatch(&dispatch) {
        eprintln!("[Tier 1A 派發閘門攔截] {err}");
        std::process::exit(1);
    }
    let dispatch_json = serde_json::to_string_pretty(&dispatch).expect("dispatch serialization failed");
    println!("=== [Tier 1A -> Tier 2 dispatch JSON] ===\n{dispatch_json}");

    // 2. Simulated Tier 2 (Python MuseCloudHandRunner) returned draft JSON.
    //    In production this JSON arrives via the manual-handoff bridge.
    let simulated_return_json = r#"{
        "status": "VERIFIED_READY_FOR_HUMAN_SIGN_OFF",
        "ticket_id": "9f86d081884c7d65",
        "notified": true,
        "verified_items": [
            {
                "title": "目標項目比價結果 A",
                "price": 4500.0,
                "refundable": true,
                "source_url": "https://example.com/item-a"
            }
        ],
        "requires_human_confirmation": true,
        "audit_flags": [],
        "zdr_cleared": true,
        "timestamp": 1796955240
    }"#;

    let mut scratch = LocalScratchBuffer::from_slice(b"temp_tier1a_verification_payload");
    let policy = Tier1AVerificationPolicy {
        max_budget: 5000.0,
        require_refundable: true,
        allowed_url_prefixes: vec!["https://".to_string()],
    };

    match verify_muse_response_json(simulated_return_json, &policy, &mut scratch) {
        Ok(approved_items) => {
            println!("=== [Tier 1A verified items] ===");
            for item in approved_items {
                println!("- {} | price: {:?} | source: {}", item.title, item.price, item.source_url);
            }
            println!(
                "scratch zeroized (all zero): {}",
                scratch.data.iter().all(|&b| b == 0)
            );
        }
        Err(err) => {
            eprintln!("[Tier 1A verification blocked] {err}");
            std::process::exit(1);
        }
    }
}
