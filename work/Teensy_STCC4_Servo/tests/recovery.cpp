// Compile as C++17 with this directory on the include path and assertions on.
#include "../Teensy_STCC4_Servo.ino"

void step() {
  tick = nextSensorActionMs;
  serviceSensor(tick);
  assert(transfers.empty() && !started && sda && scl);
}

void discover(int address, bool stopOk = true) {
  assert(sensorState == SensorState::kSearching);
  expectWrite(0x64, {}, address == 0x64);
  expectWrite(0x65, {}, address == 0x65);
  if (address) expectWrite(address, {0}, false);  // Wake byte may NACK.
  step();
  if (!address) {
    assert(!sensorSampleOk && sensorState == SensorState::kSearching);
    return;
  }
  expectWrite(address, {0x3F, 0x86}, stopOk);
  step();
  if (!stopOk) {
    assert(sensorState == SensorState::kSearching);
    return;
  }
  assert(nextSensorActionMs - tick >= 1200);
  if (conditionAfterStop) {
    expectWrite(address, {0x29, 0xBC});
    step();
    assert(nextSensorActionMs - tick >= 22000);
    serviceSensor(nextSensorActionMs - 1);
    assert(sensorState == SensorState::kWaitingAfterConditioning);
  }
  expectWrite(address, {0x21, 0x8B});
  step();
  assert(sensorState == SensorState::kActive && sensorAddress == address);
}

void requestReading() {
  expectWrite(sensorAddress, {0xEC, 0x05});
  step();
  assert(sensorState == SensorState::kWaitingForMeasurementRead);
}

void sample(int ppm, int status = 0, int corruptIndex = -1, int rh = 16000) {
  requestReading();
  std::string drive = bits((sensorAddress << 1) | 1) + "1", reply = "111111110";
  int index = 0;
  for (int value : {ppm, 24500, rh, status}) {
    const uint8_t bytes[] = {uint8_t(value >> 8), uint8_t(value)};
    uint8_t crc = sensirionCrc8(bytes, 2) ^ (index == corruptIndex);
    reply += bits(bytes[0]) + "1" + bits(bytes[1]) + "1" + bits(crc) + "1";
    drive += "11111111011111111011111111";
    drive += index++ == 3 ? '1' : '0';  // Final NACK.
  }
  expect(drive, reply);
  step();
}

void testLongRun() {
  SensorHealth h;
  uint32_t now = UINT32_MAX - 12345;
  h.start(now);
  // Five simulated years at the production sample interval. Constant CO2
  // with a changing environmental word must survive multiple clock wraps.
  for (uint32_t i = 0; i < 5u * 365 * 43200; ++i) {
    now += 2000;
    assert(h.observe(now, 390, 0, false) ==
           (i < 9 ? SensorHealth::Result::kBypass : SensorHealth::Result::kLive));
    assert(h.warming == (i < 9));
  }
  for (int i = 0; i < 40; ++i) assert(h.restartDelay() <= 300000);
  assert(h.restartDelay() == 300000);
  h.start(now);
  h.observe(now, 500, 0, false);
  h.observe(now + 60000, 503, 0, false);
  assert(h.restartDelay() == 0);
}

void checkReportedCo2(int expected) {
  Serial.connected = true;
  Serial.space = 256;
  Serial.output.clear();
  emitTelemetry(tick);
  const std::string field = "\"co2_ppm\":" + std::to_string(expected) + ",";
  assert(Serial.output.find(field) != std::string::npos);
  Serial.output.clear();
  Serial.connected = false;
  Serial.space = 0;
}

int main() {
  tick = UINT32_MAX - 1500;
  setup();
  assert(!servo.active && servoMode == ServoMode::kCo2);
  const uint8_t check[] = {0xBE, 0xEF};
  assert(sensirionCrc8(check, 2) == 0x92);
  clockStuck = true;
  step();
  assert(us < 4200 && sensorState == SensorState::kSearching);
  clockStuck = false;
  stuckDataPulses = 9;
  discover(0);
  assert(stuckDataPulses == 0);
  expectWrite(0x64, {});
  expectWrite(0x65, {});
  step();
  assert(strcmp(lastSensorError, "ambiguous_address") == 0);
  discover(0x64, false);
  discover(0x65);
  for (int cycle = 0; cycle < 2; ++cycle) {
    for (int i = 0; i < 15; ++i) sample(390, 0x0100, -1, 16000 + i);
    assert(conditionAfterStop && !sensorSampleOk && !servo.active);
    assert(nextSensorActionMs - tick == (cycle == 0 ? 0u : 5000u));
    discover(0x64);
  }
  sample(390);
  assert(!servo.active);
  checkReportedCo2(390);  // Bypass stays visible, with no automatic movement.
  sample(380);
  assert(latestRawCo2Ppm == 380 && sensorSampleOk);
  checkReportedCo2(130);
  sample(640, 0x0100);
  assert(!awaitingLiveCo2 && !health.suspect);
  checkReportedCo2(390);  // An adjusted 390 is a valid live reading.
  sample(1249);
  checkReportedCo2(999);
  assert(servo.active && servo.angle == 0);
  sample(1250);
  checkReportedCo2(1000);
  assert(servo.angle == 170);
  sample(0);
  assert(!sensorSampleOk && servo.angle == 170);
  sample(1250);
  for (int i = 0; i < 3; ++i) {
    sample(450, 0, i);
    assert(!sensorSampleOk && servo.angle == 170);
  }
  assert(sensorState == SensorState::kSearching);
  discover(0);
  discover(0x65);
  requestReading();
  for (int attempt = 0; attempt < 2; ++attempt) {
    expect(bits(0xCB) + "1", "111111111");
    step();
    if (attempt == 0) assert(nextSensorActionMs - tick == 150);
  }
  assert(health.failures == 1 && sensorState == SensorState::kActive);
  sample(430, 0, 3);
  assert(!sensorSampleOk && servo.angle == 170);
  sample(430);
  assert(servo.angle == 0 && health.failures == 0);
  sample(415, 0x0100);
  assert(sensorSampleOk && !conditionAfterStop);
  for (int i = 0; i < 16; ++i) sample(390, 0x0100, -1, 17000 + i);
  assert(conditionAfterStop);
  discover(0x64);
  handleCommand("SERVO:OFF");
  for (int i = 0; i <= 150; ++i) sample(1300);
  assert(!servo.active && conditionAfterStop && !sensorSampleOk);
  discover(0x64);
  sample(1450);
  assert(!servo.active && sensorSampleOk);
  handleCommand("SERVO:CO2");
  assert(servo.active && servo.angle == 170);
  handleCommand("SERVO:HOLD:169");
  assert(servo.angle == 169);
  handleCommand("SERVO:HOLD:181");
  assert(servo.angle == 169);
  handleCommand("SERVO:HOLD:180");
  assert(servo.angle == 170 && servoDegrees == 170);
  handleCommand("SERVO:SWEEP");
  serviceServo(nextServoCommandMs);
  assert(servo.angle == 8);
  serviceServo(nextServoCommandMs);
  assert(servo.angle == 170);
  handleCommand("SERVO:CO2");
  assert(servoMode == ServoMode::kCo2 && servo.angle == 170);
  Serial.connected = true;
  Serial.input.assign(200, 'a');
  serviceSerialCommands();
  assert(Serial.input.size() == 136);
  Serial.connected = false;
  serviceSerialCommands();
  assert(!commandOverflow && commandLength == 0);
  Serial.connected = true;
  emitTelemetry(tick);
  assert(Serial.output.empty());
  Serial.space = 256;
  emitTelemetry(tick);
  assert(Serial.output.find("\"sensor_ok\":true") != std::string::npos);
  testLongRun();
  puts("PASS: bus, retries, conditioning, hot-plug, CRC, CO2 offset, servo, USB and rollover");
}
