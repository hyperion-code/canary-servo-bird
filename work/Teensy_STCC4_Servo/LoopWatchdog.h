#pragma once

#include <Arduino.h>

// Teensy 4.0, i.MX RT1060 reference manual chapter 57. WDOG1 resets
// the processor independently of USB, SysTick, and the servo interrupt.
namespace LoopWatchdog {

constexpr uint32_t kRefreshMs = 250;
constexpr uint16_t kTimeoutSeconds = 8;
inline uint32_t lastRefreshMs = 0;

// Called only from setup and loop, where interrupts are normally enabled.
inline void refresh() {
  noInterrupts();
  WDOG1_WSR = 0x5555;
  WDOG1_WSR = 0xAAAA;
  interrupts();
}

inline void begin() {
  CCM_CCGR3 |= CCM_CCGR3_WDOG1(3);
  WDOG1_WMCR = 0;
  // WT counts half-seconds minus one. Set it before enabling the counter.
  constexpr uint16_t control = WDOG_WCR_WT(2 * kTimeoutSeconds - 1) |
                               WDOG_WCR_SRS | WDOG_WCR_WDA | WDOG_WCR_WDBG;
  WDOG1_WCR = control;
  WDOG1_WCR = control | WDOG_WCR_WDE;
  refresh();
  lastRefreshMs = millis();
}

inline void service(uint32_t now) {
  // Require both a complete loop and a progressing timebase. Sensor faults
  // are recoverable in software and should never trigger a board reset.
  if (now - lastRefreshMs >= kRefreshMs) {
    refresh();
    lastRefreshMs = now;
  }
}

}  // namespace LoopWatchdog
