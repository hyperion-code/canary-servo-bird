#pragma once

#include <Arduino.h>

// Single-controller, bit-banged I2C for the Teensy 4.0. The wires moved
// three positions along the same header from SDA 18 and SCL 19.
namespace Stcc4Bus {

constexpr uint8_t kSda = 21;
constexpr uint8_t kScl = 22;
constexpr uint32_t kHalfPeriodUs = 5;
constexpr uint32_t kStretchTimeoutUs = 2000;

// Avoid feeding an unpowered carrier through the Teensy's pull-ups during
// disconnects. The SEN0678 has external pull-ups when powered.
inline void release() {
  pinMode(kSda, INPUT);
  pinMode(kScl, INPUT);
}

inline void begin() {
  // Leave the output latches low. Release each line by switching to input
  // with a weak pull-up, so the sensor can always pull it low.
  pinMode(kSda, INPUT_PULLUP);
  pinMode(kScl, INPUT_PULLUP);
  digitalWriteFast(kSda, LOW);
  digitalWriteFast(kScl, LOW);
}

inline bool raiseClock() {
  pinMode(kScl, INPUT_PULLUP);
  const uint32_t start = micros();
  while (!digitalReadFast(kScl)) {
    if (micros() - start >= kStretchTimeoutUs) {
      return false;
    }
  }
  delayMicroseconds(kHalfPeriodUs);
  return true;
}

inline bool stop() {
  pinMode(kScl, OUTPUT_OPENDRAIN);
  pinMode(kSda, OUTPUT_OPENDRAIN);
  delayMicroseconds(kHalfPeriodUs);
  const bool clockHigh = raiseClock();
  pinMode(kSda, INPUT_PULLUP);
  delayMicroseconds(kHalfPeriodUs);
  return clockHigh && digitalReadFast(kSda);
}

inline bool start() {
  pinMode(kSda, INPUT_PULLUP);
  if (!raiseClock()) {
    return false;
  }
  if (!digitalReadFast(kSda)) {
    // A reset mid-read can leave the sensor waiting for the remaining clocks.
    for (int i = 0; i < 9 && !digitalReadFast(kSda); ++i) {
      pinMode(kScl, OUTPUT_OPENDRAIN);
      delayMicroseconds(kHalfPeriodUs);
      if (!raiseClock()) {
        return false;
      }
    }
    if (!stop()) {
      return false;
    }
  }
  pinMode(kSda, OUTPUT_OPENDRAIN);
  delayMicroseconds(kHalfPeriodUs);
  pinMode(kScl, OUTPUT_OPENDRAIN);
  return true;
}

// Release SDA for a one, for the sensor's ACK, and for every incoming bit.
inline bool clockBit(bool release, bool &level) {
  pinMode(kSda, release ? INPUT_PULLUP : OUTPUT_OPENDRAIN);
  delayMicroseconds(kHalfPeriodUs);
  if (!raiseClock()) {
    return false;
  }
  level = digitalReadFast(kSda);
  pinMode(kScl, OUTPUT_OPENDRAIN);
  return true;
}

inline bool writeByte(uint8_t value) {
  bool level;
  for (uint8_t mask = 0x80; mask; mask >>= 1) {
    if (!clockBit(value & mask, level)) {
      return false;
    }
  }
  return clockBit(true, level) && !level;
}

inline bool readByte(uint8_t &value, bool last) {
  bool level;
  value = 0;
  for (int i = 0; i < 8; ++i) {
    if (!clockBit(true, level)) {
      return false;
    }
    value = (value << 1) | static_cast<uint8_t>(level);
  }
  return clockBit(last, level);  // ACK each byte except the final one.
}

inline bool write(uint8_t address, const uint8_t *data, size_t length) {
  if (!start()) {
    return false;
  }
  bool ok = writeByte(address << 1);
  for (size_t i = 0; ok && i < length; ++i) {
    ok = writeByte(data[i]);
  }
  return stop() && ok;
}

inline bool read(uint8_t address, uint8_t *data, size_t length) {
  if (!start()) {
    return false;
  }
  bool ok = writeByte((address << 1) | 1);
  for (size_t i = 0; ok && i < length; ++i) {
    ok = readByte(data[i], i + 1 == length);
  }
  return stop() && ok;
}

}  // namespace Stcc4Bus
