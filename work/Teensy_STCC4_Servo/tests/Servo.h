#pragma once

struct Servo {
  int angle = -1;
  bool active = false;
  void attach(int pin, int low, int high) {
    assert(pin == 23 && low == 600 && high == 2400);
    active = true;
  }
  void write(int n) { assert(active && n >= 0 && n <= 170); angle = n; }
  void detach() { active = false; }
};
