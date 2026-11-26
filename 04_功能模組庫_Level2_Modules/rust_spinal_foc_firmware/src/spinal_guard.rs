//! Microsecond Spinal Nociceptive Reflex & ZDR Hardware Guard
//! Pure ASCII Compliant. Zero-Heap Allocation.

pub struct SpinalReflexLimits {
    pub max_current_a: f32,
    pub max_torque_nm: f32,
    pub max_tilt_deg: f32,
    pub damping_factor: f32,
}

impl Default for SpinalReflexLimits {
    fn default() -> Self {
        Self {
            max_current_a: 180.0,
            max_torque_nm: 85.0,
            max_tilt_deg: 35.0,
            damping_factor: 1.35,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum ReflexStatus {
    Nominal,
    OverCurrentTrip,
    CollisionTorqueTrip,
    PostureInstabilityTrip,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct ReflexDecision {
    pub status: ReflexStatus,
    pub sto_engaged: bool,
    pub damping_scalar: f32,
    pub pwm_inhibit: bool,
}

pub struct SpinalGuard {
    pub limits: SpinalReflexLimits,
    static_scratchpad: [u8; 1024],
}

impl SpinalGuard {
    pub fn new(limits: SpinalReflexLimits) -> Self {
        Self {
            limits,
            static_scratchpad: [0u8; 1024],
        }
    }

    /// Hard reflexive evaluation without dynamic memory allocation (<= 1.85us target)
    #[inline(always)]
    pub fn evaluate_nociceptive_threshold(
        &mut self,
        current_a: f32,
        torque_nm: f32,
        tilt_deg: f32,
    ) -> ReflexDecision {
        let abs_current = if current_a < 0.0 { -current_a } else { current_a };
        let abs_torque = if torque_nm < 0.0 { -torque_nm } else { torque_nm };
        let abs_tilt = if tilt_deg < 0.0 { -tilt_deg } else { tilt_deg };

        if abs_current > self.limits.max_phase_current_a() {
            ReflexDecision {
                status: ReflexStatus::OverCurrentTrip,
                sto_engaged: true,
                damping_scalar: self.limits.damping_factor,
                pwm_inhibit: true,
            }
        } else if abs_torque > self.limits.max_torque_nm {
            ReflexDecision {
                status: ReflexStatus::CollisionTorqueTrip,
                sto_engaged: true,
                damping_scalar: self.limits.damping_factor,
                pwm_inhibit: true,
            }
        } else if abs_tilt > self.limits.max_tilt_deg {
            ReflexDecision {
                status: ReflexStatus::PostureInstabilityTrip,
                sto_engaged: true,
                damping_scalar: self.limits.damping_factor,
                pwm_inhibit: true,
            }
        } else {
            ReflexDecision {
                status: ReflexStatus::Nominal,
                sto_engaged: false,
                damping_scalar: 1.0,
                pwm_inhibit: false,
            }
        }
    }

    /// 2-Pass Static Buffer Overwrite (0xAA -> 0x00)
    pub fn execute_2pass_zdr_wipe(&mut self) -> bool {
        // Pass 1: 0xAA
        for b in self.static_scratchpad.iter_mut() {
            *b = 0xAA;
        }
        // Pass 2: 0x00
        for b in self.static_scratchpad.iter_mut() {
            *b = 0x00;
        }

        let mut sum: u32 = 0;
        for &b in self.static_scratchpad.iter() {
            sum += b as u32;
        }
        sum == 0
    }
}

impl SpinalReflexLimits {
    #[inline(always)]
    pub fn max_phase_current_a(&self) -> f32 {
        self.max_current_a
    }
}
