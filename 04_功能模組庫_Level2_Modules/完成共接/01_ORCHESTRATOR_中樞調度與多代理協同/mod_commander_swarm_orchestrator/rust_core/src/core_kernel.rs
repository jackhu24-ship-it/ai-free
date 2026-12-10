//! Pure `core`-only, zero-heap deterministic micro-kernel.
//! ISO 26262 ASIL-D / DO-254 DAL-A TMR Voter + 1.35x Rigid Damping + 3-Pass DoD ZDR.

use core::ptr;
use core::sync::atomic::{compiler_fence, Ordering};

pub const RIGID_DAMPING: f64 = 1.35;
pub const DRIFT_THRESHOLD: f64 = 0.25;
pub const SEU_TOLERANCE: f64 = 0.05;

#[repr(u8)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TmrState {
    Nominal = 0,
    SeuHealed = 1,
}

#[repr(u8)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum KernelError {
    NonFiniteInput = 1,
    MultiChannelFault = 2,
}

#[repr(C, align(64))]
#[derive(Debug, Clone, Copy)]
pub struct TmrVoteOutput {
    pub voted_value: f64,
    pub state: TmrState,
    pub seu_healed: bool,
    pub damping_applied: bool,
    pub damping_factor: f64,
}

#[inline(always)]
fn abs_f64(x: f64) -> f64 {
    if x < 0.0 { -x } else { x }
}

#[inline(always)]
pub fn vote_and_damp_nostd(
    channels: [f64; 3],
    drift_score: f64,
) -> Result<TmrVoteOutput, KernelError> {
    let [a, b, c] = channels;
    if !a.is_finite() || !b.is_finite() || !c.is_finite() || !drift_score.is_finite() {
        return Err(KernelError::NonFiniteInput);
    }

    let ab = abs_f64(a - b) <= SEU_TOLERANCE;
    let bc = abs_f64(b - c) <= SEU_TOLERANCE;
    let ac = abs_f64(a - c) <= SEU_TOLERANCE;

    let (voted, seu_healed, state) = if ab && bc {
        ((a + b + c) / 3.0, false, TmrState::Nominal)
    } else if ab {
        ((a + b) / 2.0, true, TmrState::SeuHealed)
    } else if bc {
        ((b + c) / 2.0, true, TmrState::SeuHealed)
    } else if ac {
        ((a + c) / 2.0, true, TmrState::SeuHealed)
    } else {
        return Err(KernelError::MultiChannelFault);
    };

    let damping_applied = drift_score > DRIFT_THRESHOLD;
    let factor = if damping_applied { RIGID_DAMPING } else { 1.0 };
    let output_val = voted / factor;

    Ok(TmrVoteOutput {
        voted_value: output_val,
        state,
        seu_healed,
        damping_applied,
        damping_factor: factor,
    })
}

#[inline(never)]
pub fn zdr_wipe_3pass_nostd(buf: &mut [u8]) -> bool {
    for pattern in [0xAAu8, 0x55u8, 0x00u8] {
        for byte in buf.iter_mut() {
            unsafe {
                ptr::write_volatile(byte, pattern);
            }
        }
        compiler_fence(Ordering::SeqCst);
    }

    for byte in buf.iter() {
        let val = unsafe { ptr::read_volatile(byte) };
        if val != 0x00 {
            return false;
        }
    }
    true
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_nominal_vote() {
        let out = vote_and_damp_nostd([1.0, 1.01, 0.99], 0.05).unwrap();
        assert_eq!(out.state, TmrState::Nominal);
        assert!(!out.seu_healed);
        assert!(!out.damping_applied);
    }

    #[test]
    fn test_seu_healed_and_damped() {
        let out = vote_and_damp_nostd([2.7, 2.7, 999.0], 0.40).unwrap();
        assert_eq!(out.state, TmrState::SeuHealed);
        assert!(out.seu_healed);
        assert!(out.damping_applied);
        assert!((out.voted_value - 2.0).abs() < 1e-6);
    }

    #[test]
    fn test_multi_fault_and_nan_rejected() {
        assert_eq!(vote_and_damp_nostd([1.0, 5.0, 9.0], 0.0).unwrap_err(), KernelError::MultiChannelFault);
        assert_eq!(vote_and_damp_nostd([f64::NAN, 1.0, 1.0], 0.0).unwrap_err(), KernelError::NonFiniteInput);
    }

    #[test]
    fn test_3pass_zdr_wipe() {
        let mut buf = [0xFFu8; 256];
        assert!(zdr_wipe_3pass_nostd(&mut buf));
        assert!(buf.iter().all(|&b| b == 0));
    }
}
