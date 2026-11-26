#![no_std]
// =====================================================================
// PHANToM Grid - PG-MOD-43: Physical MCU ADC & Hardware PWM Cutoff Driver
// Target: ARM Cortex-M7 (STM32H7xx) / Infineon AURIX TC3xx
// Direct Memory-Mapped I/O (MMIO) | Zero Heap | <= 1.85us Trip
// Pure ASCII Compliant per Section 3.4.24.
// =====================================================================

use core::ptr::{read_volatile, write_volatile};
use core::sync::atomic::{compiler_fence, Ordering};

pub const ADC1_DR_ADDR: usize = 0x4002_2040;
pub const TIM1_BDTR_ADDR: usize = 0x4001_0044;
pub const TIM1_MOE_BIT: u32 = 1 << 15;

#[inline(always)]
pub unsafe fn hardware_adc_and_pwm_reflex_isr() -> bool {
    let raw_adc: u32 = read_volatile(ADC1_DR_ADDR as *const u32) & 0xFFFF;
    if raw_adc > 47185 {
        let bdtr = read_volatile(TIM1_BDTR_ADDR as *const u32);
        write_volatile(TIM1_BDTR_ADDR as *mut u32, bdtr & !TIM1_MOE_BIT);
        compiler_fence(Ordering::SeqCst);
        return true;
    }
    false
}
