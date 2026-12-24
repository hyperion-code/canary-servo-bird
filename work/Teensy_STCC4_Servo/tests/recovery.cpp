// Compile as C++17 with this directory on the include path and assertions on.
#include "../Teensy_STCC4_Servo.ino"

void step() {
  tick = nextSensorActionMs;
  serviceSensor(tick);
  assert(transfers.empty() && !started && sda && scl);
}

void discover(int address, bool stopOk = true, bool startOk = true, bool conditionOk = true) {
  assert(sensorState == SensorState::kSearching || sensorState == SensorState::kWaitingAfterReset);
  expectWrite(0x64, {}, address == 0x64);
  expectWrite(0x65, {}, address == 0x65);
  if (address && resetPending) {
    expectWrite(0, {0x06}, false);  // The reset byte is not acknowledged.
    const auto resets = resetAttempts;
    step();
    assert(!resetPending && resetAttempts == resets + 1);
    assert(sensorState == SensorState::kWaitingAfterReset && sensorAddress == 0);
    assert(nextSensorActionMs - tick >= 10);
    serviceSensor(nextSensorActionMs - 1);
    discover(address, stopOk, startOk, conditionOk);
    return;
  }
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
  if (health.level == 2 || health.level >= 4) {
    expectWrite(address, {0x29, 0xBC}, conditionOk);
    step();
    if (!conditionOk) {
      assert(sensorState == SensorState::kSearching);
      return;
    }
    assert(nextSensorActionMs - tick >= 22000);
    serviceSensor(nextSensorActionMs - 1);
    assert(sensorState == SensorState::kWaitingAfterConditioning);
  }
  expectWrite(address, {0x21, 0x8B}, startOk);
  step();
  if (!startOk) {
    assert(sensorState == SensorState::kSearching);
    return;
  }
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
  // Five years including multiple clock wraps. 390 after a live sample can be real.
  assert(h.observe(now, 415, 0, false, 21, 45) == SensorHealth::Result::kLive);
  for (uint32_t i = 0; i < 5u * 365 * (86400000 / kSampleIntervalMs); ++i) {
    now += kSampleIntervalMs;
    assert(h.observe(now, 390, 0, false, 21, 45 + (i & 1)) == SensorHealth::Result::kLive);
    assert(h.warming == ((i + 1u) * uint64_t(kSampleIntervalMs) < SensorHealth::kWarmupMs));
  }
  for (int i = 0; i < 40; ++i) assert(h.restartDelay() <= 30000);
  assert(h.restartDelay() == 30000);
  h.start(now);
  h.observe(now, 500, 0, false, 20, 43);
  h.observe(now + 60000, 503, 0, false, 20, 44);
  assert(h.backoffMs == 0 && h.level == 0);
}

void testChannelHealth() {
  using R = SensorHealth::Result;
  SensorHealth h;
  const uint32_t t = UINT32_MAX - 19000;
  h.start(t);
  assert(h.observe(t + 1000, 390, 0, false, 20, 40) == R::kBypass);
  assert(h.observe(t + 21000, 390, 0, false, 21, 42) == R::kSuspect);
  assert(h.observe(t + 28000, 390, 256, false, 22, 43) == R::kStalled);
  h.start(t);
  assert(h.observe(t, 401, 256, false, 20, 40) == R::kLive);
  assert(h.observe(t + 1, 390, 256, false, 20, 42) == R::kLive && h.suspect);
  assert(h.observe(t + 1201, 390, 0, false, 20, 42) == R::kSuspect);
  assert(h.observe(t + 12001, 390, 256, false, 20, 44) == R::kStalled);
  h.start(t);
  assert(h.observe(t, 380, 256, false, 20, 40) == R::kLive);
  assert(h.observe(t + 180000, 380, 256, false, 23, 59) == R::kLive);
  assert(h.observe(t + 181000, 620, 0, false, 23, 59) == R::kLive);
  assert(h.observe(t + 361000, 620, 0, false, 23, 69) == R::kLive);
  assert(h.observe(t + 376000, 620, 0, false, 23, 59) == R::kStalled);
  assert(strcmp(h.stallReason, "flat_co2") == 0);
  h.start(t);
  // A low plateau with normal drift can last a minute on the bench.
  assert(h.observe(t, 382, 256, false, 23, 27) == R::kLive);
  assert(h.observe(t + 60000, 382, 256, false, 21.8f, 25) == R::kLive);
  assert(h.observe(t + 61000, 382, 256, false, 23, 41) == R::kLive);
  assert(h.observe(t + 75999, 382, 256, false, 23, 26) == R::kLive);
  assert(h.observe(t + 76000, 401, 256, false, 23, 27) == R::kLive);
  assert(!h.waitingForChange);
  h.start(t);
  assert(h.observe(t, 515, 0, false, 20, 30) == R::kLive);
  assert(h.observe(t + 5000, 515, 0, false, 22, 30) == R::kLive);
  assert(h.observe(t + 44999, 515, 0, false, 20, 30) == R::kLive);
  assert(h.observe(t + 45000, 515, 0, false, 20, 30) == R::kStalled);
  h.start(t);
  for (int i = 0; i < 3; ++i) {
    assert(!h.failedSample());
    assert(h.failedSample() == (i == 2));
    if (i < 2) h.observe(t + i, 420, 0, false, 22, 50);
  }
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
  discover(0x65);
  // Keep returning startup CO2 even as status and RH change. The first retry
  // is immediate. A reset needs a single responder, even after escalation.
  for (int cycle = 1; cycle <= 4; ++cycle) {
    for (int i = 0; i < 24; ++i) sample(390, i % 2 ? 0x0100 : 0, -1, 16000 + i);
    assert(sensorState == SensorState::kSearching && !sensorSampleOk && !servo.active);
    assert(health.level == cycle && resetPending == (cycle >= 3));
    assert(nextSensorActionMs - tick == (cycle <= 2 ? 0u : cycle == 3 ? 5000u : 10000u));
    if (cycle == 3) {
      discover(0);
      expectWrite(0x64, {});
      expectWrite(0x65, {});
      step();
      assert(resetAttempts == 0 && resetPending && sensorState == SensorState::kSearching);
    }
    discover(0x64);
  }
  assert(resetAttempts == 2 && recoveryCount == 4);
  sample(390);
  assert(!servo.active);
  checkReportedCo2(390);  // Bypass stays visible, with no automatic movement.
  sample(380);
  assert(latestRawCo2Ppm == 380 && sensorSampleOk);
  checkReportedCo2(380);
  sample(640, 0x0100);
  assert(!awaitingLiveCo2 && !health.suspect);
  checkReportedCo2(640);
  sample(999);
  checkReportedCo2(999);
  assert(servo.active && servo.angle == 0);
  sample(1000);
  checkReportedCo2(1000);
  assert(servo.angle == 170);
  sample(390, 0x0100);
  checkReportedCo2(390);
  assert(health.suspect && servo.angle == 170);
  handleCommand("SERVO:CO2");
  assert(servo.angle == 170);
  sample(1001, 0x0100);
  assert(!health.suspect && servo.angle == 170);
  sample(0);
  assert(!sensorSampleOk && servo.angle == 170);
  sample(1000);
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
  assert(sensorSampleOk && !health.suspect);
  for (int i = 0; i < 55; ++i) sample(450 + i);
  assert(health.level == 0 && health.backoffMs == 0);
  for (int i = 0; i < 11; ++i) sample(390, 0x0100, -1, 17000 + i);
  assert(!sensorSampleOk && health.level == 1);
  handleCommand("SERVO:HOLD:35");
  discover(0x64, false);
  discover(0x64, true, true, false);
  discover(0x64, true, false);
  assert(health.level == 4 && !sensorSampleOk && servo.angle == 35);
  discover(0x64);
  sample(1500);
  assert(servoMode == ServoMode::kHold && servo.angle == 35);
  handleCommand("SERVO:OFF");
  for (int i = 0; i < 39; ++i) sample(1300);
  assert(!servo.active && sensorState == SensorState::kSearching && !sensorSampleOk);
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
  assert(Serial.output.find("health") == std::string::npos);
  Serial.output.clear();
  handleCommand("HEALTH?");
  handleCommand("HEALTH?");
  Serial.space = 0;
  serviceTelemetry(nextTelemetryMs);
  assert(Serial.output.empty() && healthRequested);
  Serial.space = 512;
  serviceTelemetry(nextTelemetryMs);
  assert(!healthRequested && Serial.output.find("\"health\":1") != std::string::npos);
  assert(servoMode == ServoMode::kCo2 && servo.angle == 170);
  testChannelHealth();
  testLongRun();
  puts("PASS: bus, retries, conditioning, hot-plug, CRC, CO2 offset, servo, USB and rollover");
}
