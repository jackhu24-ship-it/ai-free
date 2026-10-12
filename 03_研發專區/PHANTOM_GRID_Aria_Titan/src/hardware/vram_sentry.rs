//! PHANTOM GRID :: ARIA TITAN
//! Module: vram_sentry.rs (Level 2/3 Hardware Governance Sentry)
//! Specification: SPEC_04_RUST_COMPUTE_PLANE.md
//! Organization: Office 3 (Automation Pipeline & Chaos Verifier)

use std::slice;
use std::os::raw::{c_float, c_int};

/// 快速掃描張量緩衝區是否含有 NaN 或 Inf，並檢驗指針安全邊界
#[inline]
pub unsafe fn sentry_inspect_buffer(
    buffer_ptr: *const c_float,
    len: usize,
    max_safe_len: usize,
) -> c_int {
    if buffer_ptr.is_null() {
        return -1; // NULL_POINTER
    }
    if len == 0 {
        return -2; // OUT_OF_BOUNDS: Zero length
    }
    let effective_max = if max_safe_len == 0 { 67_108_864 } else { max_safe_len };
    if len > effective_max {
        return -2; // OUT_OF_BOUNDS: Exceeded safety boundary
    }

    let s = slice::from_raw_parts(buffer_ptr, len);
    for &val in s.iter() {
        if val.is_nan() {
            return 1; // NAN_DETECTED
        }
        if val.is_infinite() {
            return 2; // INF_DETECTED
        }
    }
    0 // HEALTHY
}

/// ZDR 物理銷毀：多輪覆寫歸零 (0xAA -> 0x55 -> 0x00)
#[inline]
pub unsafe fn zdr_physical_wipe_memory(buffer_ptr: *mut u8, byte_len: usize) -> c_int {
    if buffer_ptr.is_null() {
        return -1;
    }
    if byte_len == 0 {
        return 0;
    }

    let s = slice::from_raw_parts_mut(buffer_ptr, byte_len);

    // 第一輪: 0xAA (10101010b)
    s.fill(0xAA);
    std::sync::atomic::compiler_fence(std::sync::atomic::Ordering::SeqCst);

    // 第二輪: 0x55 (01010101b)
    s.fill(0x55);
    std::sync::atomic::compiler_fence(std::sync::atomic::Ordering::SeqCst);

    // 第三輪: 0x00 (00000000b)
    s.fill(0x00);
    std::sync::atomic::compiler_fence(std::sync::atomic::Ordering::SeqCst);

    0
}

/// FFI export (ctypes): phantom_rust_sentry_inspect(float* buf, size_t len, size_t max_safe_len) -> int
#[no_mangle]
pub unsafe extern "C" fn phantom_rust_sentry_inspect(
    buffer_ptr: *const c_float,
    len: usize,
    max_safe_len: usize,
) -> c_int {
    sentry_inspect_buffer(buffer_ptr, len, max_safe_len)
}

/// FFI export (ctypes): phantom_rust_zdr_physical_wipe(uint8_t* buf, size_t len) -> int
#[no_mangle]
pub unsafe extern "C" fn phantom_rust_zdr_physical_wipe(buffer_ptr: *mut u8, byte_len: usize) -> c_int {
    zdr_physical_wipe_memory(buffer_ptr, byte_len)
}
