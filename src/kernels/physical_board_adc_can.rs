#![no_std]
// =====================================================================
// PHANToM Grid - PG-MOD-43: Physical MCU ADC & Hardware PWM Cutoff Driver
// Target: ARM Cortex-M7 (STM32H7xx) / Infineon AURIX TC3xx
// Direct Memory-Mapped I/O (MMIO) | Zero Heap | <= 1.85us Trip
// =====================================================================

use core::ptr::{read_volatile, write_volatile};
use core::sync::atomic::{compiler_fence, Ordering};

// Example MMIO Register Addresses (STM32H7 ADC1 Data & TIM1 Break/E-STOP)
const ADC1_DR_ADDR: usize = 0x4002_2040;
const TIM1_BDTR_ADDR: usize = 0x4001_0044;
const TIM1_MOE_BIT: u32 = 1 << 15; // Main Output Enable

#[inline(always)]
pub unsafe fn hardware_adc_and_pwm_reflex_isr() -> bool {
    // 1. Read raw 16-bit ADC phase current sample directly from silicon register
    let raw_adc: u32 = read_volatile(ADC1_DR_ADDR as *const u32) & 0xFFFF;

    // Convert 16-bit ADC (0..65535 -> 0..250A); 180.0A threshold = 47185 counts
    if raw_adc > 47185 {
        // 2. Immediately clear TIM1 Main Output Enable (MOE) bit in hardware (< 50ns)
        let bdtr = read_volatile(TIM1_BDTR_ADDR as *const u32);
        write_volatile(TIM1_BDTR_ADDR as *mut u32, bdtr & !TIM1_MOE_BIT);
        compiler_fence(Ordering::SeqCst);
        return true; // Hardware PWM physically disconnected
    }
    false
}
