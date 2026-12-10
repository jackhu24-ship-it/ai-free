// PHANToM Grid - PG-MOD-44 Arduino 0-5V Analog Sensor Ingress Node
// Baudrate: 115200 bps | 50Hz 3-sample filter + optional dual-channel ADC

const int PIN_CH1 = A0;
const int PIN_CH2 = A1; // Optional redundant channel (tie to GND if unused)
const bool USE_DUAL_CHANNEL = false;

void setup() {
  Serial.begin(115200);
  analogReference(DEFAULT); // 5.0V ratiometric reference
}

void loop() {
  int s1 = analogRead(PIN_CH1);
  delayMicroseconds(200);
  int s2 = analogRead(PIN_CH1);
  delayMicroseconds(200);
  int s3 = analogRead(PIN_CH1);
  int raw_ch1 = (s1 + s2 + s3) / 3;

  int raw_ch2 = USE_DUAL_CHANNEL ? analogRead(PIN_CH2) : -1;

  Serial.print("{\"adc_ch1\":");
  Serial.print(raw_ch1);
  Serial.print(",\"adc_ch2\":");
  Serial.print(raw_ch2);
  Serial.print(",\"adc_bits\":10,\"v_ref\":5.0}\n");

  delay(20); // 50Hz steady telemetry stream
}
