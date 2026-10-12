// crates/phantom_core/src/lib.rs
use std::alloc::{alloc_zeroed, dealloc, Layout};
use std::sync::atomic::{AtomicUsize, Ordering};

#[cfg(target_arch = "x86_64")]
use core::arch::x86_64::*;

// ==========================================
// 1. RMSNorm 向量加速原語 (Level 0)
// ==========================================

/// AVX2 / FMA 加速的 RMSNorm 算子（相容性最廣，若 CPU 支援可無縫向量化）
#[target_feature(enable = "avx2", enable = "fma")]
pub unsafe fn rmsnorm_avx2(x: *const f32, weight: *const f32, out: *mut f32, n: usize, eps: f32) {
    let mut sum_vec = _mm256_setzero_ps();
    let steps = n / 8;

    for i in 0..steps {
        let v = _mm256_loadu_ps(x.add(i * 8));
        sum_vec = _mm256_fmadd_ps(v, v, sum_vec);
    }

    // 水平累加求和
    let mut acc = {
        let vlow = _mm256_castps256_ps128(sum_vec);
        let vhigh = _mm256_extractf128_ps(sum_vec, 1);
        let v128 = _mm_add_ps(vlow, vhigh);
        let shuf = _mm_movehl_ps(v128, v128);
        let sums = _mm_add_ps(v128, shuf);
        let shuf2 = _mm_shuffle_ps(sums, sums, 1);
        let single = _mm_add_ss(sums, shuf2);
        _mm_cvtss_f32(single)
    };

    // 處理非 8 倍數的尾部元素
    for i in (steps * 8)..n {
        let val = *x.add(i);
        acc += val * val;
    }

    let rms = 1.0 / ((acc / (n as f32) + eps).sqrt());
    let v_rms = _mm256_set1_ps(rms);

    for i in 0..steps {
        let v = _mm256_loadu_ps(x.add(i * 8));
        let w = _mm256_loadu_ps(weight.add(i * 8));
        let norm = _mm256_mul_ps(_mm256_mul_ps(v, v_rms), w);
        _mm256_storeu_ps(out.add(i * 8), norm);
    }

    for i in (steps * 8)..n {
        *out.add(i) = (*x.add(i) * rms) * (*weight.add(i));
    }
}

/// 通用純量 Fallback RMSNorm
pub fn rmsnorm_scalar(x: &[f32], weight: &[f32], out: &mut [f32], eps: f32) {
    let n = x.len();
    assert_eq!(n, weight.len());
    assert_eq!(n, out.len());

    let sum_sq: f32 = x.iter().map(|&v| v * v).sum();
    let rms = 1.0 / ((sum_sq / (n as f32) + eps).sqrt());

    for i in 0..n {
        out[i] = x[i] * rms * weight[i];
    }
}

// ==========================================
// 2. Lock-free 零拷貝環形緩衝 (SPSC)
// ==========================================

pub struct ZeroCopyRingBuffer<T, const CAP: usize> {
    buffer: [*mut T; CAP],
    head: AtomicUsize,
    tail: AtomicUsize,
}

unsafe impl<T, const CAP: usize> Send for ZeroCopyRingBuffer<T, CAP> {}
unsafe impl<T, const CAP: usize> Sync for ZeroCopyRingBuffer<T, CAP> {}

impl<T, const CAP: usize> ZeroCopyRingBuffer<T, CAP> {
    pub fn new() -> Self {
        assert!(CAP > 0 && (CAP & (CAP - 1)) == 0, "CAP 必須是 2 的冪次");
        Self {
            buffer: [std::ptr::null_mut(); CAP],
            head: AtomicUsize::new(0),
            tail: AtomicUsize::new(0),
        }
    }

    #[inline(always)]
    pub fn push(&mut self, ptr: *mut T) -> Result<(), *mut T> {
        let head = self.head.load(Ordering::Relaxed);
        let tail = self.tail.load(Ordering::Acquire);
        if head.wrapping_sub(tail) >= CAP {
            return Err(ptr); // 緩衝區已滿
        }
        self.buffer[head & (CAP - 1)] = ptr;
        self.head.store(head.wrapping_add(1), Ordering::Release);
        Ok(())
    }

    #[inline(always)]
    pub fn pop(&mut self) -> Option<*mut T> {
        let tail = self.tail.load(Ordering::Relaxed);
        let head = self.head.load(Ordering::Acquire);
        if tail == head {
            return None; // 緩衝區為空
        }
        let ptr = self.buffer[tail & (CAP - 1)];
        self.tail.store(tail.wrapping_add(1), Ordering::Release);
        Some(ptr)
    }
}

// ==========================================
// 3. ZDR (Zero-Driven-Reset) 安全記憶體原語
// ==========================================

pub struct ZdrSecureBuffer {
    ptr: *mut u8,
    layout: Layout,
}

impl ZdrSecureBuffer {
    pub fn allocate(size: usize, align: usize) -> Self {
        let layout = Layout::from_size_align(size, align).expect("無效記憶體對齊規格");
        let ptr = unsafe { alloc_zeroed(layout) };
        assert!(!ptr.is_null(), "ZDR 記憶體分配失敗");
        Self { ptr, layout }
    }

    pub fn as_mut_ptr(&self) -> *mut u8 {
        self.ptr
    }

    pub fn size(&self) -> usize {
        self.layout.size()
    }
}

impl Drop for ZdrSecureBuffer {
    fn drop(&mut self) {
        unsafe {
            // 強制易失性物理覆蓋為 0x00，阻斷編譯器優化
            std::ptr::write_bytes(self.ptr, 0x00, self.layout.size());
            std::sync::atomic::compiler_fence(Ordering::SeqCst);
            dealloc(self.ptr, self.layout);
        }
    }
}

// ==========================================
// 單元測試驗證
// ==========================================
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_ring_buffer_fifo() {
        let mut rb = ZeroCopyRingBuffer::<u64, 4>::new();
        let mut val = 42u64;
        let ptr = &mut val as *mut u64;

        assert!(rb.push(ptr).is_ok());
        let popped = rb.pop();
        assert_eq!(popped, Some(ptr));
        assert!(rb.pop().is_none());
    }

    #[test]
    fn test_zdr_buffer_lifecycle() {
        let buf = ZdrSecureBuffer::allocate(1024, 64);
        assert_eq!(buf.size(), 1024);
        unsafe {
            *buf.as_mut_ptr() = 0xAA;
        }
        // 離開作用域自動觸發 Drop 進行物理銷毀
    }

    #[test]
    fn test_rmsnorm_scalar() {
        let x = vec![1.0, 2.0, 3.0, 4.0];
        let weight = vec![1.0, 1.0, 1.0, 1.0];
        let mut out = vec![0.0; 4];
        rmsnorm_scalar(&x, &weight, &mut out, 1e-5);
        assert!(out[0] > 0.0);
    }
}