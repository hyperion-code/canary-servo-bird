#pragma once

#include <stdint.h>

// Timeouts use unsigned elapsed time, including across millis() rollover.
struct SensorHealth {
  enum class Result { kLive, kBypass, kSuspect, kStalled };
  static constexpr uint32_t kWarmupMs = 20000;
  static constexpr uint32_t kStartupLimitMs = 28000;
  static constexpr uint32_t kSuspectMs = 12000;
  static constexpr uint32_t kFrozenFrameMs = 45000;
  static constexpr uint32_t kFlatMs = 45000;
  static constexpr uint32_t kResponseMs = 15000;
  static constexpr uint32_t kStableMs = 60000;
  static constexpr uint32_t kMaxBackoffMs = 30000;

  bool warming = false;
  bool haveFrame = false;
  bool haveLive = false;
  bool suspect = false;
  bool waitingForChange = false;
  bool stable = false;
  uint8_t failures = 0;
  uint16_t recentErrors = 0;
  uint32_t started = 0;
  uint32_t lastChange = 0;
  uint32_t suspectSince = 0;
  uint32_t stableSince = 0;
  uint32_t flatSince = 0;
  uint32_t disturbanceMs = 0;
  int16_t flatPpm = 0;
  float flatTemp = 0;
  float flatRh = 0;
  uint8_t level = 0;
  uint32_t backoffMs = 0;
  const char *stallReason = "none";

  void start(uint32_t now) {
    started = now;
    warming = true;
    haveFrame = haveLive = suspect = stable = false;
    waitingForChange = false;
    failures = 0;
    recentErrors = 0;
    // Escalation survives rediscovery until a full minute of healthy readings.
  }

  // Count measurement cycles, not bus attempts or the 5 Hz USB reports.
  bool failedSample() {
    stable = false;
    recentErrors = ((recentErrors << 1) | 1u) & 0x3FFu;
    int count = 0;
    for (auto bits = recentErrors; bits; bits >>= 1) count += bits & 1u;
    return ++failures >= 3 || count >= 6;
  }

  uint32_t restartDelay() {
    stable = false;
    if (level < 4) ++level;
    const uint32_t delayMs = backoffMs;
    if (level >= 2) {
      backoffMs = backoffMs ? backoffMs * 2 : 5000;
      if (backoffMs > kMaxBackoffMs) backoffMs = kMaxBackoffMs;
    }
    return delayMs;
  }

  Result stalled(const char *reason) {
    stallReason = reason;
    return Result::kStalled;
  }

  Result observe(uint32_t now, int16_t ppm, uint16_t status, bool identical,
                 float temp, float rh) {
    failures = 0;
    recentErrors = (recentErrors << 1) & 0x3FFu;
    if (warming && now - started >= kWarmupMs) warming = false;
    if (!haveFrame || !identical) lastChange = now;
    if (now - lastChange >= kFrozenFrameMs) return stalled("frozen_frame");

    // Remember a brief excursion even when humidity returns to baseline.
    // Allow for sensor lag. Any CO2 change cancels this test.
    if (!haveFrame || ppm != flatPpm) {
      waitingForChange = false;
      flatSince = now;
      flatPpm = ppm;
      flatTemp = temp;
      flatRh = rh;
    } else if (ppm > 380) {
      const float dt = temp - flatTemp, dh = rh - flatRh;
      if (!waitingForChange && (dt >= 2 || dt <= -2 || dh >= 8 || dh <= -8)) {
        waitingForChange = true;
        disturbanceMs = now;
      }
      if (waitingForChange && now - flatSince >= kFlatMs &&
          now - disturbanceMs >= kResponseMs)
        return stalled("flat_co2");
    }
    haveFrame = true;

    // Bypass can persist with either status word. Never promote the startup
    // placeholder to a live sample just because twenty seconds have elapsed.
    if (!haveLive && ppm == 390) {
      if (now - started >= kStartupLimitMs) return stalled("startup_390");
      return warming ? Result::kBypass : Result::kSuspect;
    }
    // Keep an isolated 390 after live data visible without moving the
    // servo. Changing status alone cannot clear a continuous 390 plateau.
    if (ppm == 390 && (status == 0x0100 || suspect)) {
      stable = false;
      if (!suspect) {
        suspectSince = now;
        suspect = true;
        return Result::kLive;
      }
      if (now - suspectSince >= kSuspectMs) return stalled("stuck_390");
      return Result::kSuspect;
    }
    suspect = false;
    haveLive = true;
    if (waitingForChange) {
      stable = false;
      return Result::kLive;
    }
    if (!stable) stableSince = now;
    stable = true;
    if (level && now - stableSince >= kStableMs) {
      level = 0;
      backoffMs = 0;
    }
    return Result::kLive;
  }
};
