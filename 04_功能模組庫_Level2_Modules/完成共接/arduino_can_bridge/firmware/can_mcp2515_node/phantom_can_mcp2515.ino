// PHANToM Grid - Future CAN Upgrade Firmware (Arduino + MCP2515 SPI CAN Shield)
// Emits unified JSON CAN frames over 115200 bps USB Serial to unified_hal_bridge.py
#include <SPI.h>
// Requires standard mcp_can library when MCP2515 hardware is attached

void setup() {
  Serial.begin(115200);
  // CAN.begin(MCP_ANY, CAN_500KBPS, MCP_8MHZ);
  // CAN.setMode(MCP_NORMAL);
}

void loop() {
  // Placeholder frame structure matching UnifiedVehicleFrame CAN decoder
  // Format: {"mode":"CAN_BUS","can_id":291,"hex_data":"01F4000000000000"}
  delay(20);
}
