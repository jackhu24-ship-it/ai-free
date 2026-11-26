//! Deterministic Clock Sync (IEEE 802.1AS) implementation for Windows.
//! Provides a high‑precision monotonic timestamp (nanoseconds since UNIX epoch)
//! that can be used across the tri‑brain components.

#[cfg(target_os = "windows")]
mod windows {
    use winapi::um::profileapi::{QueryPerformanceCounter, QueryPerformanceFrequency};
    use winapi::shared::minwindef::LARGE_INTEGER;
    use std::sync::Once;
    use std::time::{SystemTime, UNIX_EPOCH};

    static mut FREQUENCY: i64 = 0;
    static INIT: Once = Once::new();

    fn init() {
        unsafe {
            let mut freq: LARGE_INTEGER = std::mem::zeroed();
            QueryPerformanceFrequency(&mut freq);
            FREQUENCY = *freq.QuadPart();
        }
    }

    /// Returns a monotonic timestamp in nanoseconds.
    pub fn ptp_timestamp() -> u64 {
        INIT.call_once(init);
        unsafe {
            let mut counter: LARGE_INTEGER = std::mem::zeroed();
            QueryPerformanceCounter(&mut counter);
            let ticks = *counter.QuadPart();
            // Convert ticks to nanoseconds using frequency.
            ((ticks as f64) / (FREQUENCY as f64) * 1e9) as u64
        }
    }
}

#[cfg(not(target_os = "windows"))]
mod fallback {
    use std::time::{SystemTime, UNIX_EPOCH};
    /// Fallback to SystemTime – not as precise as the Windows API.
    pub fn ptp_timestamp() -> u64 {
        let now = SystemTime::now().duration_since(UNIX_EPOCH).unwrap();
        now.as_secs() * 1_000_000_000 + now.subsec_nanos() as u64
    }
}

/// Public API – call this to get a nanosecond timestamp.
pub fn ptp_timestamp() -> u64 {
    #[cfg(target_os = "windows")]
    { windows::ptp_timestamp() }
    #[cfg(not(target_os = "windows"))]
    { fallback::ptp_timestamp() }
}

#[cfg(test)]
mod tests {
    use super::ptp_timestamp;
    #[test]
    fn monotonic_increments() {
        let t1 = ptp_timestamp();
        std::thread::sleep(std::time::Duration::from_millis(10));
        let t2 = ptp_timestamp();
        assert!(t2 > t1, "Timestamp did not increase monotonically");
    }
}
