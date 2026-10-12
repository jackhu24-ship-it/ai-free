use std::alloc::{alloc_zeroed, dealloc, Layout};
use std::ptr;
use std::sync::atomic::{AtomicUsize, Ordering};

pub static ACTIVE_ZDR_ALLOCATIONS: AtomicUsize = AtomicUsize::new(0);

pub struct ZdrBuffer {
    ptr: *mut u8,
    layout: Layout,
    len: usize,
}

unsafe impl Send for ZdrBuffer {}
unsafe impl Sync for ZdrBuffer {}

impl ZdrBuffer {
    pub fn new(len: usize, align: usize) -> Result<Self, &'static str> {
        if len == 0 {
            return Err("Buffer length must be greater than zero");
        }
        let layout = Layout::from_size_align(len, align).map_err(|_| "Invalid layout")?;
        let ptr = unsafe { alloc_zeroed(layout) };
        if ptr.is_null() {
            return Err("Failed to allocate zeroed memory");
        }

        ACTIVE_ZDR_ALLOCATIONS.fetch_add(1, Ordering::SeqCst);
        Ok(Self { ptr, layout, len })
    }

    #[inline(always)]
    pub fn as_ptr(&self) -> *const u8 {
        self.ptr
    }

    #[inline(always)]
    pub fn as_mut_ptr(&mut self) -> *mut u8 {
        self.ptr
    }

    #[inline(always)]
    pub fn len(&self) -> usize {
        self.len
    }
}

impl Drop for ZdrBuffer {
    fn drop(&mut self) {
        if !self.ptr.is_null() {
            unsafe {
                ptr::write_bytes(self.ptr, 0, self.len);
                dealloc(self.ptr, self.layout);
            }
            self.ptr = ptr::null_mut();
            ACTIVE_ZDR_ALLOCATIONS.fetch_sub(1, Ordering::SeqCst);
        }
    }
}
