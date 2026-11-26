//! PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS
//! Layer 4: 2-Pass (0xAA -> 0x00) Physical Memory Zeroing with Compiler Fence.

use core::sync::atomic::{compiler_fence, Ordering};

pub fn wipe_buffer_2pass(buf: &mut [u8]) -> bool {
    for b in buf.iter_mut() {
        *b = 0xAA;
    }
    compiler_fence(Ordering::SeqCst);
    for b in buf.iter_mut() {
        *b = 0x00;
    }
    compiler_fence(Ordering::SeqCst);
    buf.iter().all(|&b| b == 0x00)
}
