#pragma once

struct Servo {
  int angle = -1;
  bool active = false;
  void attach(int pin, int low, int high) {
    assert(pin == 23 && low == 600 && high == 2400);
    active = true;
  }
  void write(int n) { assert(active); angle = n; }
  void detach() { active = false; }
};
