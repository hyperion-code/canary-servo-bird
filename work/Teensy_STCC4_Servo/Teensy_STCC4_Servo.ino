#include <Arduino.h>
#include <Servo.h>
#include <string.h>
#include "Stcc4Bus.h"

// DFRobot Gravity STCC4 (SEN0678) uses the Sensirion STCC4 protocol.
// This sketch implements the small protocol surface directly so every
// measurement word can be CRC checked before it reaches the visualizer.

namespace {

constexpr uint8_t kServoPin = 23;
constexpr int kServoMinDegrees = 8;
constexpr int kServoMaxDegrees = 179;
constexpr int kServoHoldMinDegrees = 0;
constexpr int kServoHoldMaxDegrees = 180;
constexpr int16_t kCo2ThresholdPpm = 1000;
constexpr int kCo2BelowThresholdDegrees = 0;
constexpr int kCo2AtOrAboveThresholdDegrees = 179;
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
constexpr uint32_t kWakeIntervalMs = 10;
constexpr uint32_t kMeasurementReadyIntervalMs = 2;
constexpr uint32_t kMeasurementNackRetryMs = 150;
constexpr uint32_t kStopIntervalMs = 1300;
constexpr uint32_t kConditionIntervalMs = 22500;
constexpr uint32_t kSampleIntervalMs = 2000;
constexpr uint32_t kSensorRetryIntervalMs = 5000;
constexpr uint32_t kWarmupIntervalMs = 20000;
constexpr uint32_t kStartupRecoveryMs = 30000;
constexpr int16_t kStartupBypassPpm = 390;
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
  kWaitingAfterWake,
  kWaitingAfterConditioning,
  kActive,
  kWaitingForMeasurementRead,
  kStoppingForRecovery,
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
uint32_t sensorStartedMs = 0;
const char *lastSensorError = "not_found";
bool sensorSampleOk = false;
bool awaitingLiveCo2 = true;
bool conditionAfterStop = false;
bool conditioningAttempted = false;
int16_t latestCo2Ppm = 0;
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

bool sensorIsWarmingUp(uint32_t now) {
  return (sensorState == SensorState::kActive ||
          sensorState == SensorState::kWaitingForMeasurementRead) &&
         static_cast<uint32_t>(now - sensorStartedMs) < kWarmupIntervalMs;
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
  if (!Serial) {
    return;
  }

  if (sensorSampleOk) {
    Serial.printf(
        "{\"v\":1,\"ms\":%lu,\"sensor_ok\":true,\"warmup\":%s,"
        "\"co2_ppm\":%d,\"temperature_c\":%.2f,\"humidity_pct\":%.2f,"
        "\"status\":%u,\"servo_deg\":%d,\"servo_mode\":\"%s\","
        "\"error\":null}\n",
        static_cast<unsigned long>(now),
        sensorIsWarmingUp(now) ? "true" : "false", latestCo2Ppm,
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
      sensorIsWarmingUp(now) ? "true" : "false", servoDegrees,
      servoModeName(), error);
}

void serviceTelemetry(uint32_t now) {
  if (!due(now, nextTelemetryMs)) {
    return;
  }
  nextTelemetryMs = now + kTelemetryIntervalMs;
  emitTelemetry(now);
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
  if (servoMode != ServoMode::kCo2 || !sensorSampleOk || awaitingLiveCo2) {
    return;
  }

  const int targetDegrees =
      latestCo2Ppm >= kCo2ThresholdPpm ? kCo2AtOrAboveThresholdDegrees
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
  if (value < kServoHoldMinDegrees || value > kServoHoldMaxDegrees) {
    return false;
  }

  *degrees = value;
  return true;
}

void handleCommand(const char *command) {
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
  while (Serial.available() > 0) {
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
    if (commandLength >= kCommandMaxLength) {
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

void returnToSearch(uint32_t now, const char *error) {
  sensorState = SensorState::kSearching;
  sensorAddress = 0;
  sensorSampleOk = false;
  lastSensorError = error;
  nextSensorActionMs = now + kSensorRetryIntervalMs;
}

void beginSensorRecovery(uint32_t now, const char *error) {
  sensorSampleOk = false;
  lastSensorError = error;
  sensorState = SensorState::kStoppingForRecovery;
  nextSensorActionMs = now;
}

void serviceSensor(uint32_t now) {
  switch (sensorState) {
    case SensorState::kSearching: {
      if (!due(now, nextSensorActionMs)) {
        break;
      }

      const char *discoveryError = nullptr;
      if (!findExactlyOneSensor(&sensorAddress, &discoveryError)) {
        sensorSampleOk = false;
        lastSensorError = discoveryError;
        nextSensorActionMs = now + kSensorRetryIntervalMs;
        break;
      }

      // A sleeping STCC4 can NACK the wake byte. Check the next command.
      (void)sendCommand8(sensorAddress, kStcc4WakeCommand);

      sensorState = SensorState::kWaitingAfterWake;
      nextSensorActionMs = now + kWakeIntervalMs;
      break;
    }

    case SensorState::kWaitingAfterWake:
    case SensorState::kWaitingAfterConditioning:
      if (!due(now, nextSensorActionMs)) {
        break;
      }
      if (!sendCommand16(sensorAddress, kStcc4StartContinuousCommand)) {
        returnToSearch(now, "start_failed");
        break;
      }

      sensorState = SensorState::kActive;
      sensorStartedMs = millis();
      awaitingLiveCo2 = true;
      nextSensorActionMs = now + kSampleIntervalMs;
      sensorSampleOk = false;
      lastSensorError = "no_sample";
      break;

    case SensorState::kActive:
      if (!due(now, nextSensorActionMs)) {
        break;
      }
      if (!sendCommand16(sensorAddress, kStcc4ReadMeasurementCommand)) {
        beginSensorRecovery(now, "read_failed");
        break;
      }
      measurementReadRetries = 0;
      sensorState = SensorState::kWaitingForMeasurementRead;
      nextSensorActionMs = millis() + kMeasurementReadyIntervalMs;
      break;

    case SensorState::kWaitingForMeasurementRead: {
      if (!due(now, nextSensorActionMs)) {
        break;
      }

      int16_t co2Ppm = 0;
      float temperatureC = 0.0f;
      float humidityPercent = 0.0f;
      uint16_t status = 0;
      const MeasurementResult result =
          receiveMeasurement(&co2Ppm, &temperatureC, &humidityPercent, &status);

      if (result == MeasurementResult::kCrcFailed) {
        sensorSampleOk = false;
        lastSensorError = "crc_failed";
        sensorState = SensorState::kActive;
        nextSensorActionMs = now + kSampleIntervalMs;
        break;
      }
      if (result == MeasurementResult::kReadFailed) {
        // A not-ready STCC4 NACKs the read. Retry the read transaction once,
        // after 150 ms, without sending 0xEC05 a second time.
        if (measurementReadRetries == 0) {
          measurementReadRetries = 1;
          nextSensorActionMs = now + kMeasurementNackRetryMs;
        } else {
          beginSensorRecovery(now, "read_failed");
        }
        break;
      }

      if (awaitingLiveCo2) {
        const uint32_t elapsed = now - sensorStartedMs;
        // The sensor can report exactly 390 ppm during its initial bypass.
        // 390 with 0x0100 persisted for minutes on the bench. Treat this
        // combination only at startup, not as a general status-bit meaning.
        if (co2Ppm == kStartupBypassPpm && status == 0x0100 &&
            elapsed >= kWarmupIntervalMs) {
          sensorSampleOk = false;
          lastSensorError = "no_sample";
          sensorState = SensorState::kActive;
          nextSensorActionMs = now + kSampleIntervalMs;
          if (elapsed >= kStartupRecoveryMs && !conditioningAttempted) {
            conditionAfterStop = true;
            beginSensorRecovery(now, "no_sample");
          }
          break;
        }
        awaitingLiveCo2 = co2Ppm == kStartupBypassPpm &&
                          elapsed < kWarmupIntervalMs;
      }

      latestCo2Ppm = co2Ppm;
      latestTemperatureC = temperatureC;
      latestHumidityPercent = humidityPercent;
      latestSensorStatus = status;
      sensorSampleOk = true;
      lastSensorError = nullptr;
      applyCo2ServoPosition();
      sensorState = SensorState::kActive;
      nextSensorActionMs = now + kSampleIntervalMs;
      break;
    }

    case SensorState::kStoppingForRecovery:
      if (!due(now, nextSensorActionMs)) {
        break;
      }
      if (sendCommand16(sensorAddress, kStcc4StopContinuousCommand)) {
        sensorState = SensorState::kWaitingAfterStop;
        nextSensorActionMs = now + kStopIntervalMs;
      } else {
        // Stay in this state until STOP is acknowledged. This avoids sending
        // START when the sensor might still be measuring.
        nextSensorActionMs = now + kSensorRetryIntervalMs;
      }
      break;

    case SensorState::kWaitingAfterStop:
      if (!due(now, nextSensorActionMs)) {
        break;
      }
      if (conditionAfterStop) {
        conditionAfterStop = false;
        // One attempt per boot. Repeated restarts reset the bypass timer.
        conditioningAttempted = true;
        if (!sendCommand16(sensorAddress, kStcc4ConditionCommand)) {
          returnToSearch(now, "start_failed");
          break;
        }
        sensorState = SensorState::kWaitingAfterConditioning;
        nextSensorActionMs = millis() + kConditionIntervalMs;
        break;
      }
      sensorState = SensorState::kSearching;
      sensorAddress = 0;
      nextSensorActionMs = now;
      break;
  }
}

}  // namespace

void setup() {
  Serial.begin(115200);

  Stcc4Bus::begin();

  // Signal only. The SG90 must use a separate regulated 4.8-5 V supply,
  // with its ground tied to the Teensy ground. Never power it from 3.3 V.
  // Keep the servo quiet until a CRC-checked CO2 sample clears startup bypass.
  pinMode(kServoPin, OUTPUT);
  digitalWrite(kServoPin, LOW);

  const uint32_t now = millis();
  nextServoCommandMs = now + kServoEndpointIntervalMs;
  nextSensorActionMs = now;
  nextTelemetryMs = now;
}

void loop() {
  const uint32_t now = millis();
  serviceSerialCommands();
  serviceServo(now);
  serviceSensor(now);
  serviceTelemetry(now);
}
