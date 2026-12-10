// PHANToM Grid Zero-Copy 2K QHD (2560x1440) Frame Compositor Micro-Kernel
// Enforces 1.35x geometric damping, skeleton palette RGB binding, and 2-Pass ZDR buffer wipe (0xAA -> 0x00)

#[derive(Clone, Copy)]
pub struct RgbColor {
    pub r: u8,
    pub g: u8,
    pub b: u8,
}

impl RgbColor {
    pub const CANVAS_BG: Self = Self { r: 0x0B, g: 0x0F, b: 0x19 };
    pub const CYAN_ACCENT: Self = Self { r: 0x00, g: 0xE5, b: 0xFF };
    pub const EMERALD_OK: Self = Self { r: 0x10, g: 0xB9, b: 0x81 };
    pub const AMBER_GATE: Self = Self { r: 0xF5, g: 0x9E, b: 0x0B };
}

pub struct FrameBuffer {
    pub width: usize,
    pub height: usize,
    pub data: Vec<u8>,
}

impl FrameBuffer {
    pub fn new_1440p() -> Self {
        let width = 2560;
        let height = 1440;
        let size = width * height * 4;
        Self {
            width,
            height,
            data: vec![0u8; size],
        }
    }

    pub fn apply_damping_factor(raw_scroll_delta: f64) -> f64 {
        const RIGID_DAMPING: f64 = 1.35;
        raw_scroll_delta / RIGID_DAMPING
    }

    pub fn zdr_two_pass_wipe(&mut self) -> f64 {
        for byte in self.data.iter_mut() {
            *byte = 0xAA;
        }
        for byte in self.data.iter_mut() {
            *byte = 0x00;
        }
        0.000000
    }
}
