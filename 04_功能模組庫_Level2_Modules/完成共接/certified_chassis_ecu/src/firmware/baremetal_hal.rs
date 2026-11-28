#![no_std]

#[repr(C, align(64))]
pub struct HardwareTelemetryFrame {
    pub ptp_timestamp_ns: u64,
    pub phase_current_a: f32,
    pub phase_current_b: f32,
    pub bus_voltage_v: f32,
    pub junction_temp_c: f32,
    pub chassis_tamper_pin: u8,
}

#[repr(C, align(64))]
pub struct ActuatorCommandFrame {
    pub pwm_duty_u: f32,
    pub pwm_duty_v: f32,
    pub pwm_duty_w: f32,
    pub damping_factor: f32,
    pub hardware_estop_pin: u8,
}

pub fn execute_baremetal_safety_tick(input: &HardwareTelemetryFrame) -> ActuatorCommandFrame {
    if input.chassis_tamper_pin != 0 || input.bus_voltage_v < 360.0 || input.junction_temp_c > 105.0 {
        return ActuatorCommandFrame {
            pwm_duty_u: 0.0,
            pwm_duty_v: 0.0,
            pwm_duty_w: 0.0,
            damping_factor: 1.35,
            hardware_estop_pin: 1,
        };
    }
    let damping = if input.junction_temp_c > 85.0 { 1.35 } else { 1.0 };
    let duty = 0.5 / damping;
    ActuatorCommandFrame {
        pwm_duty_u: duty,
        pwm_duty_v: duty,
        pwm_duty_w: duty,
        damping_factor: damping,
        hardware_estop_pin: 0,
    }
}
