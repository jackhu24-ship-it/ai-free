//! M112 v2.0-SS Bilateral Impedance, TMR Anti-SEU & 1.35x Geometric Damping Kernel
#[repr(C)]
#[derive(Debug, Clone, Copy)]
pub struct BilateralFrameSS {
    pub seq_id: u64,
    pub master_pos: f64,
    pub master_vel: f64,
    pub slave_pos: f64,
    pub slave_vel: f64,
    pub external_force_tmr: [f64; 3],
    pub crc32: u32,
}

#[inline(always)]
pub fn tmr_vote_f64(ch: [f64; 3]) -> (f64, bool) {
    if (ch[0] - ch[1]).abs() < 1e-6 {
        return (ch[0], (ch[0] - ch[2]).abs() >= 1e-6);
    }
    if (ch[0] - ch[2]).abs() < 1e-6 {
        return (ch[0], true);
    }
    if (ch[1] - ch[2]).abs() < 1e-6 {
        return (ch[1], true);
    }
    let mut sorted = ch;
    sorted.sort_by(|a, b| a.total_cmp(b));
    (sorted[1], true)
}
