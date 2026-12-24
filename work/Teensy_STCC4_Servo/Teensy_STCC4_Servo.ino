#include <Arduino.h>
#include <Servo.h>
#include <string.h>
#include "LoopWatchdog.h"
#include "SensorHealth.h"
#include "Stcc4Bus.h"

// DFRobot Gravity STCC4 (SEN0678) uses the Sensirion STCC4 protocol.
// This sketch implements the small protocol surface directly so every
// measurement word can be CRC checked before it reaches the visualizer.

namespace {

constexpr uint8_t kServoPin = 23;
constexpr int kServoMinDegrees = 8;
constexpr int kServoMaxDegrees = 170;
constexpr int kServoHoldMinDegrees = 0;
constexpr int kHoldInputMaxDegrees = 180;  // Older USB clients use a 0-180 slider.
// Manual adjustment for this Canary. Set to zero for unadjusted readings.
constexpr int kCo2OffsetPpm = 0;
constexpr int16_t kCo2ThresholdPpm = 1000;
constexpr int kCo2BelowThresholdDegrees = 0;
constexpr int kCo2AtOrAboveThresholdDegrees = kServoMaxDegrees;
// Conservative wide-range SG90 calibration. This stays above the nominal
// 500 us extreme while still providing substantially more travel than the
// standard 1000-2000 us range.
constexpr uint16_t kServoMinPulseUs = 600;
constexpr uint16_t kServoMaxPulseUs = 2400;
// One endpoint command per second: alternate every 1000 ms.
constexpr uint32_t kServoEndpointIntervalMs = 1000;

constexpr uint8_t kStcc4PrimaryAddress = 0x64;
constexpr uint8_t kStcc4AlternateAddress = 0x65;
constexpr uint8_t kStcc4WakeCommand = 0x00;
constexpr uint16_t kStcc4StartContinuousCommand = 0x218B;
constexpr uint16_t kStcc4StopContinuousCommand = 0x3F86;
constexpr uint16_t kStcc4ConditionCommand = 0x29BC;
constexpr uint16_t kStcc4ReadMeasurementCommand = 0xEC05;
// Pins 0/1 form a dedicated sensor bus. Sensirion's soft reset is a
// general call, so disable this fallback before sharing those lines.
constexpr bool kDedicatedSensorBus = true;
constexpr uint32_t kResetIntervalMs = 25;
constexpr uint32_t kWakeIntervalMs = 10;
constexpr uint32_t kMeasurementReadyIntervalMs = 2;
constexpr uint32_t kMeasurementNackRetryMs = 150;
constexpr uint32_t kStopIntervalMs = 1300;
constexpr uint32_t kConditionIntervalMs = 22500;
constexpr uint32_t kSampleIntervalMs = 1200;
constexpr uint32_t kSensorRetryIntervalMs = 2000;
constexpr uint32_t kTelemetryIntervalMs = 200;
constexpr size_t kCommandMaxLength = 32;

Servo servo;
int servoDegrees = kServoMinDegrees;
uint32_t nextServoCommandMs = 0;
bool servoAttached = false;

enum class ServoMode : uint8_t {
  kSweep,
  kHold,
  kCo2,
  kOff,
};

ServoMode servoMode = ServoMode::kCo2;
char commandBuffer[kCommandMaxLength + 1] = {};
size_t commandLength = 0;
bool commandOverflow = false;

enum class SensorState : uint8_t {
  kSearching,
  kWaitingAfterReset,
  kWaitingAfterWake,
  kWaitingAfterConditioning,
  kActive,
  kWaitingForMeasurementRead,
  kWaitingAfterStop,
};

enum class MeasurementResult : uint8_t {
  kOk,
  kReadFailed,
  kCrcFailed,
};

SensorState sensorState = SensorState::kSearching;
uint8_t sensorAddress = 0;
uint32_t nextSensorActionMs = 0;
uint32_t nextTelemetryMs = 0;
SensorHealth health;
const char *lastSensorError = "not_found";
bool sensorSampleOk = false;
bool awaitingLiveCo2 = true;
bool resetPending = false;
bool healthRequested = false;
bool watchdogBoot = false;
uint32_t recoveryCount = 0;
uint32_t resetAttempts = 0;
uint32_t liveSamples = 0;
uint32_t lastLiveMs = 0;
const char *lastRecovery = "none";
int16_t latestRawCo2Ppm = 0;
float latestTemperatureC = 0.0f;
float latestHumidityPercent = 0.0f;
uint16_t latestSensorStatus = 0;
uint8_t measurementReadRetries = 0;

bool due(uint32_t now, uint32_t deadline) {
  return static_cast<int32_t>(now - deadline) >= 0;
}

bool probeAddress(uint8_t address) {
  return Stcc4Bus::write(address, nullptr, 0);
}

bool findExactlyOneSensor(uint8_t *address, const char **error) {
  const bool primaryPresent = probeAddress(kStcc4PrimaryAddress);
  const bool alternatePresent = probeAddress(kStcc4AlternateAddress);

  if (primaryPresent == alternatePresent) {
    *error = primaryPresent ? "ambiguous_address" : "not_found";
    return false;
  }

  *address = primaryPresent ? kStcc4PrimaryAddress : kStcc4AlternateAddress;
  *error = nullptr;
  return true;
}

bool sendCommand8(uint8_t address, uint8_t command) {
  return Stcc4Bus::write(address, &command, 1);
}

bool sendCommand16(uint8_t address, uint16_t command) {
  const uint8_t bytes[] = {static_cast<uint8_t>(command >> 8),
                           static_cast<uint8_t>(command)};
  return Stcc4Bus::write(address, bytes, sizeof(bytes));
}

uint8_t sensirionCrc8(const uint8_t *data, size_t length) {
  uint8_t crc = 0xFF;
  for (size_t index = 0; index < length; ++index) {
    crc ^= data[index];
    for (uint8_t bit = 0; bit < 8; ++bit) {
      crc = (crc & 0x80) != 0 ? static_cast<uint8_t>((crc << 1) ^ 0x31)
                               : static_cast<uint8_t>(crc << 1);
    }
  }
  return crc;
}

MeasurementResult receiveMeasurement(int16_t *co2Ppm,
                                     float *temperatureC,
                                     float *humidityPercent,
                                     uint16_t *status) {
  constexpr uint8_t kPayloadLength = 12;
  uint8_t payload[kPayloadLength] = {};
  if (!Stcc4Bus::read(sensorAddress, payload, kPayloadLength)) {
    return MeasurementResult::kReadFailed;
  }

  // Four 16-bit words are each followed by their own CRC byte.
  for (uint8_t offset = 0; offset < kPayloadLength; offset += 3) {
    if (sensirionCrc8(&payload[offset], 2) != payload[offset + 2]) {
      return MeasurementResult::kCrcFailed;
    }
  }

  const int16_t rawCo2 =
      static_cast<int16_t>((static_cast<uint16_t>(payload[0]) << 8) |
                           payload[1]);
  const uint16_t rawTemperature =
      static_cast<uint16_t>((payload[3] << 8) | payload[4]);
  const uint16_t rawHumidity =
      static_cast<uint16_t>((payload[6] << 8) | payload[7]);
  const uint16_t rawStatus =
      static_cast<uint16_t>((payload[9] << 8) | payload[10]);

  *co2Ppm = rawCo2;
  *temperatureC = -45.0f + 175.0f * rawTemperature / 65535.0f;
  *humidityPercent = -6.0f + 125.0f * rawHumidity / 65535.0f;
  *status = rawStatus;
  return MeasurementResult::kOk;
}

bool sensorIsWarmingUp() {
  return (sensorState == SensorState::kActive ||
          sensorState == SensorState::kWaitingForMeasurementRead) &&
         health.warming;
}

int reportedCo2Ppm() {
  // The startup bypass value is a sensor placeholder, not a measurement.
  return awaitingLiveCo2 ? latestRawCo2Ppm : latestRawCo2Ppm + kCo2OffsetPpm;
}

const char *servoModeName() {
  switch (servoMode) {
    case ServoMode::kSweep:
      return "sweep";
    case ServoMode::kHold:
      return "hold";
    case ServoMode::kCo2:
      return "co2";
    case ServoMode::kOff:
      return "off";
  }
  return "off";
}

void emitTelemetry(uint32_t now) {
  // Skip a frame when the USB host stops draining its input.
  if (!Serial || Serial.availableForWrite() < 256) {
    return;
  }

  if (sensorSampleOk) {
    Serial.printf(
        "{\"v\":1,\"ms\":%lu,\"sensor_ok\":true,\"warmup\":%s,"
        "\"co2_ppm\":%d,\"temperature_c\":%.2f,\"humidity_pct\":%.2f,"
        "\"status\":%u,\"servo_deg\":%d,\"servo_mode\":\"%s\","
        "\"error\":null}\n",
        static_cast<unsigned long>(now),
        sensorIsWarmingUp() ? "true" : "false", reportedCo2Ppm(),
        static_cast<double>(latestTemperatureC),
        static_cast<double>(latestHumidityPercent),
        static_cast<unsigned int>(latestSensorStatus), servoDegrees,
        servoModeName());
    return;
  }

  const char *error = lastSensorError == nullptr ? "no_sample" : lastSensorError;
  Serial.printf(
      "{\"v\":1,\"ms\":%lu,\"sensor_ok\":false,\"warmup\":%s,"
      "\"co2_ppm\":null,\"temperature_c\":null,\"humidity_pct\":null,"
      "\"status\":null,\"servo_deg\":%d,\"servo_mode\":\"%s\","
      "\"error\":\"%s\"}\n",
      static_cast<unsigned long>(now),
      sensorIsWarmingUp() && strcmp(error, "no_sample") == 0 ? "true" : "false",
      servoDegrees,
      servoModeName(), error);
}

const char *sensorPhase() {
  switch (sensorState) {
    case SensorState::kSearching: return "search";
    case SensorState::kWaitingAfterReset: return "reset";
    case SensorState::kWaitingAfterWake: return "wake";
    case SensorState::kWaitingAfterStop: return "stop";
    case SensorState::kWaitingAfterConditioning: return "conditioning";
    case SensorState::kActive:
    case SensorState::kWaitingForMeasurementRead:
      if (health.failures) return "retry";
      if (awaitingLiveCo2) return health.warming ? "warmup" : "checking";
      return "live";
  }
  return "unknown";
}

// Opt-in only. Legacy visualizers still receive exactly the v1 stream.
void emitHealth(uint32_t now) {
  Serial.printf(
      "{\"health\":1,\"ms\":%lu,\"phase\":\"%s\",\"reason\":\"%s\","
      "\"level\":%u,\"recoveries\":%lu,\"resets\":%lu,\"live\":%lu,"
      "\"last_live_ms\":%lu,\"watchdog_boot\":%s}\n",
      static_cast<unsigned long>(now), sensorPhase(), lastRecovery,
      static_cast<unsigned>(health.level), static_cast<unsigned long>(recoveryCount),
      static_cast<unsigned long>(resetAttempts), static_cast<unsigned long>(liveSamples),
      static_cast<unsigned long>(lastLiveMs), watchdogBoot ? "true" : "false");
}

void serviceTelemetry(uint32_t now) {
  if (!due(now, nextTelemetryMs)) {
    return;
  }
  nextTelemetryMs = now + kTelemetryIntervalMs;
  emitTelemetry(now);
  if (healthRequested && Serial && Serial.availableForWrite() >= 256) {
    healthRequested = false;
    emitHealth(now);
  }
}

void ensureServoAttached() {
  if (servoAttached) {
    return;
  }
  servo.attach(kServoPin, kServoMinPulseUs, kServoMaxPulseUs);
  servoAttached = true;
  // Reattaching must preserve the last commanded position; Servo.attach()
  // otherwise starts with its library-default center pulse.
  servo.write(servoDegrees);
}

void applyCo2ServoPosition() {
  if (servoMode != ServoMode::kCo2 || !sensorSampleOk || awaitingLiveCo2 ||
      health.suspect) {
    return;
  }

  const int targetDegrees =
      reportedCo2Ppm() >= kCo2ThresholdPpm ? kCo2AtOrAboveThresholdDegrees
                                           : kCo2BelowThresholdDegrees;
  if (servoAttached && servoDegrees == targetDegrees) {
    return;
  }

  servoDegrees = targetDegrees;
  ensureServoAttached();
  servo.write(servoDegrees);
}

bool parseHoldDegrees(const char *command, int *degrees) {
  constexpr char kPrefix[] = "SERVO:HOLD:";
  constexpr size_t kPrefixLength = sizeof(kPrefix) - 1;
  if (strncmp(command, kPrefix, kPrefixLength) != 0) {
    return false;
  }

  const char *digits = command + kPrefixLength;
  const size_t digitCount = strlen(digits);
  if (digitCount < 1 || digitCount > 3 ||
      (digitCount > 1 && digits[0] == '0')) {
    return false;
  }

  int value = 0;
  for (size_t index = 0; index < digitCount; ++index) {
    if (digits[index] < '0' || digits[index] > '9') {
      return false;
    }
    value = value * 10 + (digits[index] - '0');
  }
  if (value < kServoHoldMinDegrees || value > kHoldInputMaxDegrees) {
    return false;
  }

  *degrees = value > kServoMaxDegrees ? kServoMaxDegrees : value;
  return true;
}

void handleCommand(const char *command) {
  if (strcmp(command, "HEALTH?") == 0) {
    healthRequested = true;
    return;
  }
  if (strcmp(command, "SERVO:SWEEP") == 0) {
    ensureServoAttached();
    servoMode = ServoMode::kSweep;
    nextServoCommandMs = millis();
    return;
  }

  if (strcmp(command, "SERVO:CO2") == 0) {
    servoMode = ServoMode::kCo2;
    applyCo2ServoPosition();
    return;
  }

  if (strcmp(command, "SERVO:OFF") == 0) {
    if (servoAttached) {
      servo.detach();
      servoAttached = false;
      pinMode(kServoPin, OUTPUT);
      digitalWrite(kServoPin, LOW);
    }
    servoMode = ServoMode::kOff;
    return;
  }

  int holdDegrees = 0;
  if (parseHoldDegrees(command, &holdDegrees)) {
    ensureServoAttached();
    servoDegrees = holdDegrees;
    servo.write(servoDegrees);
    servoMode = ServoMode::kHold;
  }
  // Any other complete line is rejected with no state change.
}

void serviceSerialCommands() {
  if (!Serial) {
    healthRequested = false;
    commandLength = 0;
    commandOverflow = false;
    return;
  }
  // Bound the work per loop even if a host transmits continuously.
  for (int i = 0; i < 64 && Serial.available() > 0; ++i) {
    const char character = static_cast<char>(Serial.read());
    if (character == '\n') {
      if (!commandOverflow) {
        if (commandLength > 0 && commandBuffer[commandLength - 1] == '\r') {
          --commandLength;
        }
        commandBuffer[commandLength] = '\0';
        handleCommand(commandBuffer);
      }
      commandLength = 0;
      commandOverflow = false;
      continue;
    }

    if (commandOverflow) {
      continue;
    }
    if (character == '\0' || commandLength >= kCommandMaxLength) {
      commandOverflow = true;
      continue;
    }
    commandBuffer[commandLength++] = character;
  }
}

void serviceServo(uint32_t now) {
  if (servoMode != ServoMode::kSweep || !servoAttached ||
      !due(now, nextServoCommandMs)) {
    return;
  }
  nextServoCommandMs = now + kServoEndpointIntervalMs;

  servoDegrees = servoDegrees == kServoMinDegrees ? kServoMaxDegrees
                                                   : kServoMinDegrees;
  servo.write(servoDegrees);
}

void returnToSearch(uint32_t now, const char *error, uint32_t retryMs) {
  Stcc4Bus::release();
  sensorState = SensorState::kSearching;
  sensorAddress = 0;
  sensorSampleOk = false;
  awaitingLiveCo2 = true;
  lastSensorError = error;
  nextSensorActionMs = now + retryMs;
}

void recoverSensor(uint32_t now, const char *error, const char *reason) {
  ++recoveryCount;
  lastRecovery = reason;
  const uint32_t retryMs = health.restartDelay();
  resetPending = kDedicatedSensorBus && health.level >= 3;
  returnToSearch(now, error, retryMs);
}

void failedMeasurement(uint32_t now, const char *error) {
  sensorSampleOk = false;
  lastSensorError = error;
  if (health.failedSample()) {
    recoverSensor(now, error, error);
  } else {
    sensorState = SensorState::kActive;
    nextSensorActionMs = now + kSampleIntervalMs;
  }
}

void serviceSensor(uint32_t now) {
  if (!due(now, nextSensorActionMs)) return;
  switch (sensorState) {
    case SensorState::kWaitingAfterReset:
    case SensorState::kSearching: {
      Stcc4Bus::begin();
      const char *discoveryError = nullptr;
      if (!findExactlyOneSensor(&sensorAddress, &discoveryError)) {
        returnToSearch(now, discoveryError, kSensorRetryIntervalMs);
        break;
      }

      if (resetPending) {
        // STCC4 datasheet 3.4.10. A NACK on the reset byte is expected.
        // Verify by rediscovering the sensor after the reset interval.
        resetPending = false;
        ++resetAttempts;
        (void)sendCommand8(0x00, 0x06);
        Stcc4Bus::release();
        sensorAddress = 0;
        sensorState = SensorState::kWaitingAfterReset;
        nextSensorActionMs = millis() + kResetIntervalMs;
        break;
      }
      // A sleeping STCC4 can NACK the wake byte. Check the next command.
      (void)sendCommand8(sensorAddress, kStcc4WakeCommand);

      lastSensorError = "no_sample";
      sensorState = SensorState::kWaitingAfterWake;
      nextSensorActionMs = millis() + kWakeIntervalMs;
      break;
    }

    case SensorState::kWaitingAfterWake:
      // The sensor can still be measuring after a processor-only reset.
      // If STOP fails, rediscover both addresses instead of trapping the
      // firmware on an unplugged sensor or starting over a running session.
      if (!sendCommand16(sensorAddress, kStcc4StopContinuousCommand)) {
        recoverSensor(now, "read_failed", "stop_failed");
        break;
      }
      sensorState = SensorState::kWaitingAfterStop;
      nextSensorActionMs = millis() + kStopIntervalMs;
      break;

    case SensorState::kWaitingAfterStop:
      if (health.level == 2 || health.level >= 4) {
        if (!sendCommand16(sensorAddress, kStcc4ConditionCommand)) {
          recoverSensor(now, "start_failed", "condition_failed");
          break;
        }
        sensorState = SensorState::kWaitingAfterConditioning;
        nextSensorActionMs = millis() + kConditionIntervalMs;
        break;
      }
      [[fallthrough]];
    case SensorState::kWaitingAfterConditioning:
      if (!sendCommand16(sensorAddress, kStcc4StartContinuousCommand)) {
        recoverSensor(now, "start_failed", "start_failed");
        break;
      }

      sensorState = SensorState::kActive;
      health.start(millis());
      awaitingLiveCo2 = true;
      nextSensorActionMs = millis() + kSampleIntervalMs;
      sensorSampleOk = false;
      lastSensorError = "no_sample";
      break;

    case SensorState::kActive:
      if (!sendCommand16(sensorAddress, kStcc4ReadMeasurementCommand)) {
        failedMeasurement(now, "read_failed");
        break;
      }
      measurementReadRetries = 0;
      sensorState = SensorState::kWaitingForMeasurementRead;
      nextSensorActionMs = millis() + kMeasurementReadyIntervalMs;
      break;

    case SensorState::kWaitingForMeasurementRead: {
      int16_t co2Ppm = 0;
      float temperatureC = 0.0f;
      float humidityPercent = 0.0f;
      uint16_t status = 0;
      const MeasurementResult result =
          receiveMeasurement(&co2Ppm, &temperatureC, &humidityPercent, &status);

      if (result == MeasurementResult::kCrcFailed) {
        failedMeasurement(now, "crc_failed");
        break;
      }
      if (result == MeasurementResult::kReadFailed) {
        // A not-ready STCC4 NACKs the read. Retry the read transaction once,
        // after 150 ms, without sending 0xEC05 a second time.
        if (measurementReadRetries == 0) {
          measurementReadRetries = 1;
          nextSensorActionMs = now + kMeasurementNackRetryMs;
        } else {
          failedMeasurement(now, "read_failed");
        }
        break;
      }

      // STCC4 datasheet Table 1 specifies the output range separately
      // from the narrower range over which accuracy is specified.
      if (co2Ppm < 380 || co2Ppm > 32000) {
        failedMeasurement(now, "read_failed");
        break;
      }

      // Compare all four words. Temperature and RH use deterministic
      // conversions with enough precision to distinguish adjacent raw values.
      const bool identical = co2Ppm == latestRawCo2Ppm &&
                             temperatureC == latestTemperatureC &&
                             humidityPercent == latestHumidityPercent &&
                             status == latestSensorStatus;
      const auto resultHealth = health.observe(now, co2Ppm, status, identical,
                                               temperatureC, humidityPercent);
      awaitingLiveCo2 = resultHealth != SensorHealth::Result::kLive;
      if (resultHealth == SensorHealth::Result::kStalled) {
        recoverSensor(now, "no_sample", health.stallReason);
        break;
      }

      latestRawCo2Ppm = co2Ppm;
      latestTemperatureC = temperatureC;
      latestHumidityPercent = humidityPercent;
      latestSensorStatus = status;
      sensorSampleOk = resultHealth != SensorHealth::Result::kSuspect;
      lastSensorError = sensorSampleOk ? nullptr : "no_sample";
      if (!awaitingLiveCo2) {
        ++liveSamples;
        lastLiveMs = now;
      }
      applyCo2ServoPosition();
      sensorState = SensorState::kActive;
      nextSensorActionMs = now + kSampleIntervalMs;
      break;
    }
  }
}

}  // namespace

void setup() {
  Serial.begin(115200);

  Stcc4Bus::release();

  // Signal only. The SG90 must use a separate regulated 4.8-5 V supply,
  // with its ground tied to the Teensy ground. Never power it from 3.3 V.
  // Keep the servo quiet until a CRC-checked CO2 sample clears startup bypass.
  pinMode(kServoPin, OUTPUT);
  digitalWrite(kServoPin, LOW);

  const uint32_t now = millis();
  nextServoCommandMs = now + kServoEndpointIntervalMs;
  nextSensorActionMs = now;
  nextTelemetryMs = now;
  LoopWatchdog::begin();
  watchdogBoot = (WDOG1_WRSR & WDOG_WRSR_TOUT) != 0;
}

void loop() {
  const uint32_t now = millis();
  serviceSerialCommands();
  serviceServo(now);
  serviceSensor(now);
  serviceTelemetry(now);
  LoopWatchdog::service(millis());
}
