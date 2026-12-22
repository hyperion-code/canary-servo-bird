#pragma once

#include <stdint.h>

// All timers expire or re-arm within minutes. Never compare a live sensor
// to its boot timestamp again once warmup has ended (millis wraps in 49.7 d).
struct SensorHealth {
  enum class Result { kLive, kBypass, kSuspect, kStalled };
  static constexpr uint32_t kWarmupMs = 20000;
  static constexpr uint32_t kSuspectMs = 30000;
  static constexpr uint32_t kFrozenFrameMs = 300000;
  static constexpr uint32_t kStableMs = 60000;
  static constexpr uint32_t kMaxBackoffMs = 300000;
  static constexpr uint8_t kFailureLimit = 3;

  bool warming = false;
  bool haveFrame = false;
  bool suspect = false;
  bool stable = false;
  uint8_t failures = 0;
  uint32_t started = 0;
  uint32_t lastChange = 0;
  uint32_t suspectSince = 0;
  uint32_t stableSince = 0;
  uint32_t backoffMs = 0;

  void start(uint32_t now) {
    started = now;
    warming = true;
    haveFrame = suspect = stable = false;
    failures = 0;
  }

  // Count failed measurement cycles, not individual bus attempts.
  bool failedSample() {
    stable = false;
    return ++failures >= kFailureLimit;
  }

  uint32_t restartDelay() {
    const uint32_t delayMs = backoffMs;
    backoffMs = backoffMs == 0 ? 5000 : backoffMs * 2;
    if (backoffMs > kMaxBackoffMs) backoffMs = kMaxBackoffMs;
    return delayMs;
  }

  Result observe(uint32_t now, int16_t ppm, uint16_t status, bool identical) {
    failures = 0;
    if (warming && now - started >= kWarmupMs) warming = false;
    if (!haveFrame || !identical) lastChange = now;
    if (now - lastChange >= kFrozenFrameMs) return Result::kStalled;

    // On this board 390 ppm + 0x0100 persisted while T/RH still changed.
    // Neither that status alone nor a flat CO2 trend proves a fault.
    const bool signature = ppm == 390 && status == 0x0100;
    if (signature && !suspect) suspectSince = haveFrame ? now : started;
    haveFrame = true;
    suspect = signature;
    if (suspect || (warming && ppm == 390)) {
      stable = false;
      if (suspect && now - suspectSince >= kSuspectMs) return Result::kStalled;
      return warming ? Result::kBypass : Result::kSuspect;
    }

    if (!stable) stableSince = now;
    stable = true;
    if (backoffMs && now - stableSince >= kStableMs) backoffMs = 0;
    return Result::kLive;
  }
};
