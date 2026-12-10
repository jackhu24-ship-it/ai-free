// PHANToM Grid - M112 V2_SS Arduino 0-5V 3-Channel TMR Analog Sensor Node
// Baudrate: 115200 bps | Feeds hardware_mode="HIL_PHYSICAL"

const int PIN_TMR_CH1 = A0;
const int PIN_TMR_CH2 = A1;
const int PIN_TMR_CH3 = A2;

int readFilteredAdc(int pin) {
  int s1 = analogRead(pin);
  delayMicroseconds(150);
  int s2 = analogRead(pin);
  delayMicroseconds(150);
  int s3 = analogRead(pin);
  if ((s1 <= s2 && s2 <= s3) || (s3 <= s2 && s2 <= s1)) return s2;
  if ((s2 <= s1 && s1 <= s3) || (s3 <= s1 && s1 <= s2)) return s1;
  return s3;
}

void setup() {
  Serial.begin(115200);
  analogReference(DEFAULT);
}

void loop() {
  int c1 = readFilteredAdc(PIN_TMR_CH1);
  int c2 = readFilteredAdc(PIN_TMR_CH2);
  int c3 = readFilteredAdc(PIN_TMR_CH3);

  Serial.print("{\"ch1\":");
  Serial.print(c1);
  Serial.print(",\"ch2\":");
  Serial.print(c2);
  Serial.print(",\"ch3\":");
  Serial.print(c3);
  Serial.print(",\"bits\":10,\"v_ref\":5.0}\n");

  delay(20);
}
