//! Silent Auto‑Handoff Daemon
//! Watches the local `state/` directory for changes, computes a SHA‑256 hash of its contents,
//! and appends a JSON entry to `handoff.md` when a new hash is observed.
//! This daemon runs as a background process started from `start_tribrain.sh`.

use std::fs::{self, File, OpenOptions};
use std::io::{Write, BufReader, BufRead};
use std::path::Path;
use std::thread;
use std::time::Duration;
use sha2::{Sha256, Digest};
use serde_json::json;

const STATE_DIR: &str = "state";
const HANDOFF_FILE: &str = "handoff.md";
const POLL_INTERVAL_MS: u64 = 500; // 0.5 s poll

fn compute_hash() -> String {
    let mut hasher = Sha256::new();
    if let Ok(entries) = fs::read_dir(STATE_DIR) {
        for entry in entries.flatten() {
            if let Ok(content) = fs::read(entry.path()) {
                hasher.update(&content);
            }
        }
    }
    let result = hasher.finalize();
    hex::encode(result)
}

fn read_last_hash() -> Option<String> {
    if !Path::new(HANDOFF_FILE).exists() {
        return None;
    }
    let file = File::open(HANDOFF_FILE).ok()?;
    let reader = BufReader::new(file);
    // Find the last JSON line (starting with `{`).
    let mut last: Option<String> = None;
    for line in reader.lines().flatten() {
        if line.trim_start().starts_with('{') {
            last = Some(line);
        }
    }
    if let Some(json_line) = last {
        if let Ok(v) = serde_json::from_str::<serde_json::Value>(&json_line) {
            return v.get("hash").and_then(|h| h.as_str().map(|s| s.to_string()));
        }
    }
    None
}

fn append_handoff(hash: &str) {
    let entry = json!({
        "timestamp": chrono::Utc::now().to_rfc3339(),
        "hash": hash,
        "changed_files": "*"
    });
    let mut file = OpenOptions::new()
        .create(true)
        .append(true)
        .open(HANDOFF_FILE)
        .expect("Unable to open handoff.md");
    writeln!(file, "{}", entry.to_string()).expect("Failed to write handoff entry");
    // Placeholder for real cloud sync – just log.
    println!("[handoff] synced hash {}", hash);
}

fn main() {
    println!("[handoff daemon] started, watching '{}'", STATE_DIR);
    let mut last_hash = read_last_hash();
    loop {
        let current = compute_hash();
        if Some(&current) != last_hash.as_ref() {
            append_handoff(&current);
            last_hash = Some(current);
        }
        thread::sleep(Duration::from_millis(POLL_INTERVAL_MS));
    }
}
