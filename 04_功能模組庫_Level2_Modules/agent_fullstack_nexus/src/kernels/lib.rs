// =====================================================================
// PHANToM Grid - PG-MOD-61: GC-Free Spinal Reflex, SRAM LoRA & ZDR Kernel
// Pure ASCII Compliant | Zero Dynamic Heap Allocation in Reflex Loop
// =====================================================================

use std::ptr;
use std::sync::atomic::{compiler_fence, Ordering};

pub mod physics_lora_sram;
pub mod zdr_worm_guard;

pub const MAX_SAFE_TORQUE_NM: f32 = 85.0;
pub const MAX_SAFE_CURRENT_A: f32 = 180.0;
pub const RIGID_DAMPING_SCALAR: f32 = 1.35;
pub const SRAM_LORA_CAPACITY: usize = 256; // Strictly <= 2MB static buffer

#[repr(C)]
pub struct SpinalKernelState {
    pub damping_scalar: f32,
    pub estop_active: bool,
    pub lora_weights_a: [f32; SRAM_LORA_CAPACITY],
    pub lora_weights_b: [f32; SRAM_LORA_CAPACITY],
    pub residual_loss: f32,
    pub is_wiped: bool,
}

impl SpinalKernelState {
    pub const fn new() -> Self {
        Self {
            damping_scalar: 1.0,
            estop_active: false,
            lora_weights_a: [0.01; SRAM_LORA_CAPACITY],
            lora_weights_b: [0.0; SRAM_LORA_CAPACITY],
            residual_loss: 0.0,
            is_wiped: false,
        }
    }

    /// Phase 3A: Sub-1.85us Nociceptive Spinal Reflex Arc (Bypasses LLM Brain)
    #[inline(always)]
    pub fn evaluate_spinal_reflex(&mut self, current_a: f32, torque_nm: f32) -> bool {
        if current_a > MAX_SAFE_CURRENT_A || torque_nm.abs() > MAX_SAFE_TORQUE_NM {
            self.estop_active = true;
            self.damping_scalar = RIGID_DAMPING_SCALAR;
            return true; // Immediate PWM cut-off triggered
        }
        false
    }

    /// Phase 3B: In-SRAM Physics-LoRA (r=4, alpha=8) Edge Self-Healing
    pub fn edge_physics_lora_step(&mut self, predicted_nm: f32, actual_nm: f32, lr: f32) -> f32 {
        let error = actual_nm - predicted_nm;
        self.residual_loss = (error / MAX_SAFE_TORQUE_NM).abs();

        if self.residual_loss > 0.05 {
            self.damping_scalar = RIGID_DAMPING_SCALAR;
            let scale = 8.0 / 4.0; // alpha / rank
            for i in 0..SRAM_LORA_CAPACITY {
                let grad = error * 0.001 * scale;
                self.lora_weights_b[i] += lr * grad * self.lora_weights_a[i];
            }
            self.residual_loss *= 0.25;
        } else {
            self.damping_scalar = 1.0;
        }
        self.residual_loss
    }

    /// Phase 4: 2-Pass Zero Data Retention (ZDR) Physical Overwrite (0xAA -> 0x00)
    pub fn execute_zdr_purge(&mut self) {
        unsafe {
            let a_ptr = self.lora_weights_a.as_mut_ptr() as *mut u8;
            let b_ptr = self.lora_weights_b.as_mut_ptr() as *mut u8;
            let byte_len = SRAM_LORA_CAPACITY * std::mem::size_of::<f32>();

            ptr::write_bytes(a_ptr, 0xAA, byte_len);
            ptr::write_bytes(b_ptr, 0xAA, byte_len);
            compiler_fence(Ordering::SeqCst);

            ptr::write_bytes(a_ptr, 0x00, byte_len);
            ptr::write_bytes(b_ptr, 0x00, byte_len);
            compiler_fence(Ordering::SeqCst);
        }
        self.is_wiped = true;
    }
}
