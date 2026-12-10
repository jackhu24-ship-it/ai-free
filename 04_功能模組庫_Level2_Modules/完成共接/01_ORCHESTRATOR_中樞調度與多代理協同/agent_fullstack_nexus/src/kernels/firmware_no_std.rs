#![no_std]
// =====================================================================
// PHANToM Grid - PG-MOD-61-SS-TIER: Bare-Metal #![no_std] Target Kernel
// Target: Infineon AURIX TC3xx / Rad-Hard FPGA | Zero Heap | Deterministic
// =====================================================================

use core::ptr;
use core::sync::atomic::{compiler_fence, Ordering};

#[repr(C)]
pub struct BareMetalSafetyEnvelope {
    pub pwm_enabled: bool,
    pub damping_q16: u32, // 1.35x in Q16.16 fixed-point = 88474
    pub static_scratch: [u8; 1024],
    pub zdr_sealed: bool,
}

impl BareMetalSafetyEnvelope {
    pub const fn new() -> Self {
        Self {
            pwm_enabled: true,
            damping_q16: 65536, // 1.0x
            static_scratch: [0xAA; 1024],
            zdr_sealed: false,
        }
    }

    #[inline(always)]
    pub fn hardware_trip_and_wipe(&mut self) {
        self.pwm_enabled = false;
        self.damping_q16 = 88474; // 1.35x rigid damping lock
        unsafe {
            let p = self.static_scratch.as_mut_ptr();
            ptr::write_bytes(p, 0xAA, 1024);
            compiler_fence(Ordering::SeqCst);
            ptr::write_bytes(p, 0x00, 1024);
            compiler_fence(Ordering::SeqCst);
        }
        self.zdr_sealed = true;
    }
}
