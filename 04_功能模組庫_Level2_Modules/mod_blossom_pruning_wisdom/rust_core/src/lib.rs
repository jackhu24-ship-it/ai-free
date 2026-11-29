use numpy::{PyReadwriteArray2, PyReadwriteArray3, PyReadwriteArrayDyn};
use pyo3::prelude::*;
use pyo3::types::PyDict;
use rayon::prelude::*;
use std::f32::consts::PI;
use zeroize::Zeroize;

#[pyfunction]
#[allow(clippy::too_many_arguments)]
fn compute_step_rs<'py>(
    py: Python<'py>,
    mut pose_buf: PyReadwriteArray3<'py, f32>,
    mut particle_buf: PyReadwriteArray2<'py, f32>,
    step_ratio: f32,
    backlight_intensity: f32,
    max_angular_velocity: f32,
    damping_factor: f32,
    primary_metallic: f32,
    primary_roughness: f32,
    particle_sss: f32,
    terminal_min: f32,
    terminal_max: f32,
    dt: f32,
) -> PyResult<Bound<'py, PyDict>> {
    let pose_slice = pose_buf.as_slice_mut()?;
    let particle_slice = particle_buf.as_slice_mut()?;

    let max_vel: f32 = pose_slice
        .par_chunks_exact(3)
        .map(|v| (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt())
        .reduce(|| 0.0_f32, f32::max);

    let at_critic_gate = (step_ratio - 0.33).abs() <= 0.02 || (step_ratio - 0.66).abs() <= 0.02;
    let damping_triggered = at_critic_gate || (max_vel > max_angular_velocity);

    if damping_triggered {
        pose_slice.par_chunks_exact_mut(3).for_each(|v| {
            v[0] /= damping_factor;
            v[1] /= damping_factor;
            v[2] /= damping_factor;
            let norm = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt();
            if norm > max_angular_velocity && norm > 1e-6 {
                let scale = max_angular_velocity / norm;
                v[0] *= scale;
                v[1] *= scale;
                v[2] *= scale;
            }
        });
    }

    let peak_post_vel: f32 = pose_slice
        .par_chunks_exact(3)
        .map(|v| (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt())
        .reduce(|| 0.0_f32, f32::max);

    let specular = backlight_intensity * primary_metallic * (1.0 - primary_roughness);
    let translucency = backlight_intensity * particle_sss;

    let sway = (step_ratio * PI * 2.0).sin() * 0.04;
    let mut vx = 0.18 + sway;
    let mut vy = -0.45_f32;
    let mut vz = 0.06 - sway * 0.5;
    let speed = (vx * vx + vy * vy + vz * vz).sqrt();
    let clamped_speed = speed.clamp(terminal_min, terminal_max);
    if speed > 1e-6 {
        let ratio = clamped_speed / speed;
        vx *= ratio;
        vy *= ratio;
        vz *= ratio;
    }
    let (dx, dy, dz) = (vx * dt, vy * dt, vz * dt);
    particle_slice.par_chunks_exact_mut(3).for_each(|p| {
        p[0] += dx;
        p[1] += dy;
        p[2] += dz;
    });

    let out = PyDict::new_bound(py);
    out.set_item("damping_triggered", damping_triggered)?;
    out.set_item("peak_pre_velocity", max_vel as f64)?;
    out.set_item("peak_post_velocity", peak_post_vel as f64)?;
    out.set_item("primary_specular", ((specular * 1e6).round() / 1e6) as f64)?;
    out.set_item("particle_translucency", ((translucency * 1e6).round() / 1e6) as f64)?;
    out.set_item("compute_backend", "rust_pyo3")?;
    Ok(out)
}

#[pyfunction]
fn zdr_zeroize_f32(mut arr: PyReadwriteArrayDyn<'_, f32>) -> PyResult<bool> {
    let slice = arr.as_slice_mut()?;
    slice.zeroize();
    Ok(slice.iter().all(|&x| x == 0.0))
}

#[pymodule]
fn mod_blossom_pruning_wisdom_rs(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(compute_step_rs, m)?)?;
    m.add_function(wrap_pyfunction!(zdr_zeroize_f32, m)?)?;
    Ok(())
}
