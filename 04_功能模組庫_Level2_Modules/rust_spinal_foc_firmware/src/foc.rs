//! Zero-Heap Field Oriented Control (FOC) & SVPWM Modulation Core
//! Pure ASCII Compliant.

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct PhaseCurrents {
    pub ia: f32,
    pub ib: f32,
    pub ic: f32,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct AlphaBeta {
    pub alpha: f32,
    pub beta: f32,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct DQCurrents {
    pub d: f32,
    pub q: f32,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct SvpwmDuty {
    pub duty_u: f32,
    pub duty_v: f32,
    pub duty_w: f32,
    pub sector: u8,
}

pub struct FocEngine {
    pub v_bus: f32,
}

impl FocEngine {
    pub const fn new(v_bus: f32) -> Self {
        Self { v_bus }
    }

    /// Clarke Transformation: (ia, ib, ic) -> (alpha, beta)
    #[inline(always)]
    pub fn clarke_transform(&self, currents: PhaseCurrents) -> AlphaBeta {
        let alpha = currents.ia;
        let beta = (currents.ia + 2.0 * currents.ib) * 0.577350269; // 1.0 / sqrt(3)
        AlphaBeta { alpha, beta }
    }

    /// Park Transformation: (alpha, beta, theta) -> (d, q)
    #[inline(always)]
    pub fn park_transform(&self, ab: AlphaBeta, sin_theta: f32, cos_theta: f32) -> DQCurrents {
        let d = ab.alpha * cos_theta + ab.beta * sin_theta;
        let q = -ab.alpha * sin_theta + ab.beta * cos_theta;
        DQCurrents { d, q }
    }

    /// Inverse Park Transformation: (vd, vq, theta) -> (v_alpha, v_beta)
    #[inline(always)]
    pub fn inv_park_transform(&self, vd: f32, vq: f32, sin_theta: f32, cos_theta: f32) -> AlphaBeta {
        let alpha = vd * cos_theta - vq * sin_theta;
        let beta = vd * sin_theta + vq * cos_theta;
        AlphaBeta { alpha, beta }
    }

    /// 7-Sector Space Vector PWM (SVPWM) Duty Cycle Generation (Zero Dynamic Alloc)
    #[inline(always)]
    pub fn calculate_svpwm(&self, v_cmd: AlphaBeta) -> SvpwmDuty {
        let v_max = self.v_bus * 0.577350269;
        let v_alpha = v_cmd.alpha.clamp(-v_max, v_max);
        let v_beta = v_cmd.beta.clamp(-v_max, v_max);

        // Sector identification
        let u1 = v_beta;
        let u2 = (1.7320508 * v_alpha - v_beta) * 0.5;
        let u3 = (-1.7320508 * v_alpha - v_beta) * 0.5;

        let mut sector: u8 = 0;
        if u1 > 0.0 { sector += 1; }
        if u2 > 0.0 { sector += 2; }
        if u3 > 0.0 { sector += 4; }

        let t_pwm = 1.0;
        let duty_u = (0.5 + v_alpha / self.v_bus).clamp(0.0, t_pwm);
        let duty_v = (0.5 + (-0.5 * v_alpha + 0.8660254 * v_beta) / self.v_bus).clamp(0.0, t_pwm);
        let duty_w = (0.5 + (-0.5 * v_alpha - 0.8660254 * v_beta) / self.v_bus).clamp(0.0, t_pwm);

        SvpwmDuty {
            duty_u,
            duty_v,
            duty_w,
            sector,
        }
    }
}
