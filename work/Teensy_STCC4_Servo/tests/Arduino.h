#pragma once

// Host-only pin and clock model. Each queued transfer describes SDA as
// driven by the controller and sampled from the sensor at SCL rising edges.
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <bitset>
#include <deque>
#include <string>

constexpr int INPUT = 0, OUTPUT = 1, INPUT_PULLUP = 2, OUTPUT_OPENDRAIN = 4, LOW = 0;
constexpr int WDOG_WCR_SRS = 16, WDOG_WCR_WDA = 32, WDOG_WCR_WDBG = 2, WDOG_WCR_WDE = 4;
constexpr uint16_t WDOG_WCR_WT(int n) { return uint16_t(n << 8); }
constexpr int CCM_CCGR3_WDOG1(int n) { return n << 16; }
int CCM_CCGR3, WDOG1_WMCR, WDOG1_WCR, WDOG1_WSR;
constexpr int WDOG_WRSR_TOUT = 2;
int WDOG1_WRSR = 0;
void noInterrupts() {}
void interrupts() {}

uint32_t tick, us;
uint32_t millis() { return tick; }
uint32_t micros() { return us++; }
void delayMicroseconds(uint32_t n) { us += n; }

struct Monitor {
  bool connected = false;
  int space = 0;
  std::string input, output;
  void begin(unsigned long) {}
  operator bool() { return connected; }
  int available() { return int(input.size()); }
  int availableForWrite() { return space; }
  int read() {
    int c = input.front();
    input.erase(0, 1);
    return c;
  }
  template<typename... Args> void printf(const char *fmt, Args... args) {
    char buf[256];
    int n = snprintf(buf, sizeof(buf), fmt, args...);
    assert(n > 0 && n <= space && n < int(sizeof(buf)));
    output += buf;
  }
} Serial;

struct Transfer { std::string drive, reply; };
std::deque<Transfer> transfers;
bool sda = true, scl = true, started = false, releasedBySensor = true;
constexpr int expectedScl = 0, expectedSda = 1;
bool clockStuck = false;
int stuckDataPulses = 0;
size_t edge = 0;

std::string bits(int v) { return std::bitset<8>(v).to_string(); }
void expect(std::string drive, std::string reply) {
  assert(drive.size() == reply.size());
  transfers.push_back({drive + "0", reply + "1"});  // SCL rises for STOP
}
void expectWrite(int address, std::initializer_list<int> data, bool ack = true) {
  std::string drive = bits(address << 1) + "1";
  std::string reply = "111111110";
  for (auto byte : data) {
    drive += bits(byte) + "1";
    reply += "111111110";
  }
  if (!ack) reply.back() = '1';
  expect(drive, reply);
}
void pinMode(int pin, int mode) {
  if (pin == 23) { assert(mode == OUTPUT); return; }
  assert(pin == expectedScl || pin == expectedSda);
  assert(mode == INPUT || mode == INPUT_PULLUP || mode == OUTPUT_OPENDRAIN);
  bool released = mode != OUTPUT_OPENDRAIN;
  if (pin == expectedSda) {
    if (scl && sda && !released) {
      assert(!started && !transfers.empty());
      started = true;
    }
    if (scl && !sda && released && started) {
      assert(edge == transfers.front().drive.size());
      transfers.pop_front();
      started = false;
      edge = 0;
    }
    sda = released;
  } else {
    if (!scl && released && stuckDataPulses) --stuckDataPulses;
    if (!scl && released && started) {
      const auto &t = transfers.front();
      assert(edge < t.drive.size() && t.drive[edge] == (sda ? '1' : '0'));
      releasedBySensor = t.reply[edge++] == '1';
    }
    scl = released;
  }
}
void digitalWrite(int pin, int value) { assert(pin == 23 && value == LOW); }
void digitalWriteFast(int pin, int value) {
  assert((pin == expectedScl || pin == expectedSda) && value == LOW);
}
bool digitalReadFast(int pin) {
  assert(pin == expectedScl || pin == expectedSda);
  return pin == expectedScl ? scl && !clockStuck
                            : sda && !stuckDataPulses && (!started || releasedBySensor);
}
