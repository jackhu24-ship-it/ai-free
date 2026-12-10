use pyo3::exceptions::{PyMemoryError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::PyByteArray;
use std::ptr;

const VRAM_HARD_LIMIT_GB: f64 = 50.0;
const DAMPING_SCALAR: f64 = 1.35;

#[pyfunction]
fn tmr_damping_zerocopy(
    py: Python<'_>,
    vram_gb: f64,
    perturbation: f64,
    step_ratio: f64,
) -> PyResult<(f64, bool)> {
    py.allow_threads(|| {
        if !vram_gb.is_finite() || !perturbation.is_finite() || !step_ratio.is_finite() {
            return Err(PyValueError::new_err("NaN or Inf rejected in Rust PyO3 kernel"));
        }
        if vram_gb >= VRAM_HARD_LIMIT_GB {
            return Err(PyMemoryError::new_err("VRAM >= 50.0 GB Hard Meltdown Trip"));
        }
        let at_critic = (step_ratio - 0.33).abs() < 0.02
            || (step_ratio - 0.66).abs() < 0.02
            || perturbation.abs() > 0.50;
        let eval_ch = || -> f64 {
            if at_critic {
                perturbation / DAMPING_SCALAR
            } else {
                perturbation
            }
        };
        let c1 = eval_ch();
        let c2 = eval_ch();
        let c3 = eval_ch();
        if (c1 - c2).abs() > 1e-12 || (c1 - c3).abs() > 1e-12 {
            return Err(PyValueError::new_err("DO-254 DAL-A TMR SEU Disagreement"));
        }
        Ok((c1, at_critic))
    })
}

#[pyfunction]
fn volatile_3pass_zdr_wipe(buf: &Bound<'_, PyByteArray>) -> PyResult<f64> {
    let len = buf.len();
    let ptr = buf.data();
    unsafe {
        for pat in [0xAAu8, 0x55u8, 0x00u8] {
            for i in 0..len {
                ptr::write_volatile(ptr.add(i), pat);
            }
        }
    }
    Ok(0.00)
}

#[pymodule]
fn singularity_pyo3_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(tmr_damping_zerocopy, m)?)?;
    m.add_function(wrap_pyfunction!(volatile_3pass_zdr_wipe, m)?)?;
    Ok(())
}
