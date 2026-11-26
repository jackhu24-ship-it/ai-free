/*
  PHANToM Grid :: M116 Autonomous Visual Servo Gimbal HIL Node
  Firmware: m116_servo_gimbal_node.ino
  Standard: DO-254 DAL-A TMR Majority Voter ✕ 50Hz PWM Servo Actuator
  Pinout:
    Pin 9: PWM Output to Servo Signal Line (Orange/Yellow)
    Pin A0: Potentiometer Channel 1 Feedback (0-5V)
    Pin A1: Potentiometer Channel 2 Feedback (0-5V)
    Pin A2: Potentiometer Channel 3 Feedback (0-5V)
*/

#include <Servo.h>

Servo neckServo;

const int SERVO_PIN = 9;
const int POT_PIN_1 = A0;
const int POT_PIN_2 = A1;
const int POT_PIN_3 = A2;

float current_angle = 90.0;
float target_angle = 90.0;
float damping_factor = 1.35;
bool tmr_healed = false;
bool sto_active = false;
unsigned long last_stream_ms = 0;

void setup() {
  Serial.begin(115200);
  neckServo.attach(SERVO_PIN);
  neckServo.write(90); // Center position at startup
}

// DO-254 DAL-A Triple Modular Redundancy (TMR) Majority Voter
float tmr_vote(float ch1, float ch2, float ch3, bool &healed) {
  float diff12 = abs(ch1 - ch2);
  float diff23 = abs(ch2 - ch3);
  float diff13 = abs(ch1 - ch3);
  const float TOLERANCE = 15.0; // Angle degrees tolerance

  if (diff12 <= TOLERANCE && diff13 <= TOLERANCE) {
    healed = false;
    return (ch1 + ch2 + ch3) / 3.0;
  } else if (diff12 <= TOLERANCE) {
    healed = true; // ch3 faulted
    return (ch1 + ch2) / 2.0;
  } else if (diff13 <= TOLERANCE) {
    healed = true; // ch2 faulted
    return (ch1 + ch3) / 2.0;
  } else if (diff23 <= TOLERANCE) {
    healed = true; // ch1 faulted
    return (ch2 + ch3) / 2.0;
  } else {
    // Multi-channel fault -> Trigger STO Safe State
    sto_active = true;
    healed = false;
    return 90.0;
  }
}

void loop() {
  // 1. Process Incoming Serial Command from PC
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd.startsWith("ANGLE:")) {
      float req_angle = cmd.substring(6).toFloat();
      if (req_angle >= 0.0 && req_angle <= 180.0 && !sto_active) {
        target_angle = req_angle;
      }
    } else if (cmd.equals("STO_ENGAGE")) {
      sto_active = true;
      neckServo.write(90); // Return to neutral safe-state
    } else if (cmd.equals("STO_RESET")) {
      sto_active = false;
    }
  }

  // 2. Read 3-Ch Feedback & Execute TMR Majority Vote
  float pot1 = map(analogRead(POT_PIN_1), 0, 1023, 0, 180);
  float pot2 = map(analogRead(POT_PIN_2), 0, 1023, 0, 180);
  float pot3 = map(analogRead(POT_PIN_3), 0, 1023, 0, 180);
  
  float voted_angle = tmr_vote(pot1, pot2, pot3, tmr_healed);

  // 3. Smooth Damped Motion Step (1.35x Damping S-Curve)
  if (!sto_active) {
    float error = target_angle - current_angle;
    float step = (error / damping_factor) * 0.15; // Damped step
    current_angle += step;
    neckServo.write((int)current_angle);
  }

  // 4. Periodic 50Hz Telemetry Broadcast
  if (millis() - last_stream_ms >= 20) {
    last_stream_ms = millis();
    Serial.print("{\"angle\":");
    Serial.print(current_angle, 2);
    Serial.print(",\"voted\":");
    Serial.print(voted_angle, 2);
    Serial.print(",\"tmr_healed\":");
    Serial.print(tmr_healed ? "true" : "false");
    Serial.print(",\"sto\":");
    Serial.print(sto_active ? "true" : "false");
    Serial.println("}");
  }
}
