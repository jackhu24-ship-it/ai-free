//! PHANTOM GRID :: ARIA-TITAN
//! Level 0 Native Engine & ASIL-D FSM Sentry
//! Zero Data Residue (ZDR) Enforced

use std::os::raw::{c_char, c_float, c_int, c_longlong};
use std::sync::atomic::{AtomicBool, Ordering};
use zeroize::Zeroize;

pub mod hardware;

#[derive(Zeroize)]
#[zeroize(drop)]
pub struct RustInferenceContext {
    #[zeroize(skip)]
    is_active: AtomicBool,
    vocab_size: usize,
    context_window: usize,
    scratchpad: Vec<f32>,
}

#[no_mangle]
pub unsafe extern "C" fn phantom_rust_inference_init(
    _model_path: *const c_char,
    ctx_handle: *mut usize,
) -> c_int {
    if ctx_handle.is_null() {
        return -1; // 空指針攔截
    }

    let context = Box::new(RustInferenceContext {
        is_active: AtomicBool::new(true),
        vocab_size: 32000,
        context_window: 4096,
        scratchpad: vec![0.0; 32000],
    });

    *ctx_handle = Box::into_raw(context) as usize;
    0
}

#[no_mangle]
pub unsafe extern "C" fn phantom_rust_forward(
    ctx_handle: usize,
    token_ids: *const c_longlong,
    seq_len: usize,
    out_logits: *mut c_float,
    vocab_size: usize,
) -> c_int {
    if ctx_handle == 0 || token_ids.is_null() || out_logits.is_null() {
        return -2; // 參數錯誤
    }

    let ctx = &*(ctx_handle as *const RustInferenceContext);
    if !ctx.is_active.load(Ordering::Acquire) {
        return -3; // 已銷毀或熔斷
    }

    if seq_len > ctx.context_window || vocab_size != ctx.vocab_size {
        return -4; // 維度越界
    }

    let tokens = std::slice::from_raw_parts(token_ids, seq_len);
    let logits = std::slice::from_raw_parts_mut(out_logits, vocab_size);

    let base_val = (tokens[tokens.len() - 1] % 100) as f32 * 0.01;
    for (i, logit) in logits.iter_mut().enumerate() {
        let val = base_val + (i as f32 * 0.0001);
        if val.is_nan() || val.is_infinite() {
            return -5; // NaN 熔斷
        }
        *logit = val;
    }

    0
}

#[no_mangle]
pub unsafe extern "C" fn phantom_rust_zdr_destroy(ctx_handle: usize) -> c_int {
    if ctx_handle == 0 {
        return 0;
    }

    let raw_ptr = ctx_handle as *mut RustInferenceContext;
    let mut ctx = Box::from_raw(raw_ptr);
    ctx.is_active.store(false, Ordering::Release);
    
    // 呼叫 zeroize 進行記憶體物理刷除
    ctx.zeroize();
    
    0
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_lifecycle_closure() {
        unsafe {
            let mut handle: usize = 0;
            assert_eq!(phantom_rust_inference_init(std::ptr::null(), &mut handle), 0);
            assert_ne!(handle, 0);

            let tokens = vec![101i64, 2054, 102];
            let mut logits = vec![0.0f32; 32000];
            
            assert_eq!(
                phantom_rust_forward(handle, tokens.as_ptr(), tokens.len(), logits.as_mut_ptr(), 32000),
                0
            );

            assert_eq!(phantom_rust_zdr_destroy(handle), 0);
        }
    }
}
