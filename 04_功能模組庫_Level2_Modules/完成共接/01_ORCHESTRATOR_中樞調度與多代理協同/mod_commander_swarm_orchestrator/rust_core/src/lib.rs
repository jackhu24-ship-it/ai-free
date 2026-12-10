//! Track B2: Auto-dispatch to Rust no_std PyO3 Kernel with Pure-Python Fallback.
//! ISO 26262 ASIL-D / DO-254 DAL-A TMR Voter + 1.35x Rigid Damping + 3-Pass DoD ZDR.

#![cfg_attr(target_os = "none", no_std)]

pub mod core_kernel;

#[cfg(feature = "python")]
mod py_bindings {
    use crate::core_kernel::{
        vote_and_damp_nostd, zdr_wipe_3pass_nostd, KernelError, TmrState,
    };
    use pyo3::exceptions::{PyRuntimeError, PyValueError};
    use pyo3::prelude::*;
    use pyo3::types::{PyByteArray, PyDict};
    use std::time::Instant;

    #[pyclass(name = "TMRDampingKernel")]
    pub struct PyTMRDampingKernel;

    #[pymethods]
    impl PyTMRDampingKernel {
        #[new]
        pub fn new() -> Self {
            Self
        }

        #[pyo3(signature = (channels, drift_score=0.0))]
        pub fn vote_and_damp<'py>(
            &self,
            py: Python<'py>,
            channels: Vec<f64>,
            drift_score: f64,
        ) -> PyResult<(Bound<'py, PyDict>, f64)> {
            if channels.len() != 3 {
                return Err(PyValueError::new_err("TMR_INPUT_NON_FINITE_OR_INVALID"));
            }
            let ch_arr = [channels[0], channels[1], channels[2]];
            let (res, lat_us) = py.allow_threads(|| {
                let t0 = Instant::now();
                let out = vote_and_damp_nostd(ch_arr, drift_score);
                let elapsed_us = t0.elapsed().as_nanos() as f64 / 1000.0;
                (out, elapsed_us)
            });

            let out = match res {
                Ok(v) => v,
                Err(KernelError::NonFiniteInput) => {
                    return Err(PyValueError::new_err("TMR_INPUT_NON_FINITE_OR_INVALID"));
                }
                Err(KernelError::MultiChannelFault) => {
                    return Err(PyRuntimeError::new_err("TMR_MULTI_CHANNEL_FAULT_SAFE_STOP"));
                }
            };

            let state_str = match out.state {
                TmrState::Nominal => "TMR_NOMINAL",
                TmrState::SeuHealed => "TMR_SEU_HEALED",
            };

            let dict = PyDict::new_bound(py);
            let rounded = (out.voted_value * 1_000_000.0).round() / 1_000_000.0;
            dict.set_item("voted_value", rounded)?;
            dict.set_item("tmr_state", state_str)?;
            dict.set_item("tmr_seu_healed", out.seu_healed)?;
            dict.set_item("damping_applied", out.damping_applied)?;
            dict.set_item("damping_factor", out.damping_factor)?;
            dict.set_item("backend", "RUST_NOSTD_PYO3")?;
            Ok((dict, lat_us))
        }
    }

    #[pyfunction]
    pub fn zdr_wipe_3pass_inplace(buf: &Bound<'_, PyByteArray>) -> PyResult<bool> {
        let slice = unsafe { buf.as_bytes_mut() };
        Ok(zdr_wipe_3pass_nostd(slice))
    }

    #[pymodule]
    pub fn tmr_damping_kernel_rs(m: &Bound<'_, PyModule>) -> PyResult<()> {
        m.add_class::<PyTMRDampingKernel>()?;
        m.add_function(wrap_pyfunction!(zdr_wipe_3pass_inplace, m)?)?;
        Ok(())
    }
}

#[cfg(not(feature = "python"))]
pub mod fallback {
    use crate::core_kernel::{
        vote_and_damp_nostd, zdr_wipe_3pass_nostd, KernelError, TmrVoteOutput,
    };

    pub fn vote_and_damp_fallback(
        channels: [f64; 3],
        drift_score: f64,
    ) -> Result<TmrVoteOutput, KernelError> {
        vote_and_damp_nostd(channels, drift_score)
    }

    pub fn zdr_wipe_3pass_fallback(buf: &mut [u8]) -> bool {
        zdr_wipe_3pass_nostd(buf)
    }
}
