// =============================================================================
// power_stage_test.cpp — host tests for the relay sequencing.
//
// Drives power_tick() with a synthetic millis() clock and checks the two
// hardware rules on every tick:
//   1. at most one of K2..K6 (tap/full) is closed,
//   2. no tap/full relay is closed while the master is open.
//
// Build & run (from the repo root):
//   g++ -std=c++17 -Wall -Wextra -DBATHVENT_HOST_TEST -I. -o
//       tests/power_stage_test tests/power_stage_test.cpp power_stage.cpp
//   ./tests/power_stage_test
// =============================================================================

#include "power_stage.h"

#include <cstdio>

namespace {

int g_checks = 0;
int g_failures = 0;

void check(bool ok, const char *what, int line) {
  ++g_checks;
  if (!ok) {
    ++g_failures;
    std::printf("  FAIL (line %d): %s\n", line, what);
  }
}

#define CHECK(cond) check((cond), #cond, __LINE__)

constexpr uint8_t kMaster = static_cast<uint8_t>(Relay::kMaster);
constexpr uint8_t kTap1 = static_cast<uint8_t>(Relay::kTap1);
constexpr uint8_t kTap2 = static_cast<uint8_t>(Relay::kTap2);
constexpr uint8_t kFull = static_cast<uint8_t>(Relay::kFull);

int closed_taps(const PowerOutputs &o) {
  int n = 0;
  for (uint8_t i = kTap1; i <= kFull; ++i) {
    if (o.relay[i]) {
      ++n;
    }
  }
  return n;
}

// Check the invariants AND return the outputs for further assertions.
PowerOutputs tick(Stage desired, uint32_t now, const PowerConfig &cfg,
                  const char *ctx) {
  const PowerOutputs o = power_tick(desired, now, cfg);
  ++g_checks;
  if (closed_taps(o) > 1) {
    ++g_failures;
    std::printf("  FAIL: more than one tap closed at %s (t=%u)\n", ctx, now);
  }
  ++g_checks;
  if (!o.relay[kMaster] && closed_taps(o) > 0) {
    ++g_failures;
    std::printf("  FAIL: tap closed while master open at %s (t=%u)\n", ctx,
                now);
  }
  return o;
}

void test_boot_off() {
  power_reset();
  PowerConfig cfg;
  const PowerOutputs o = tick(Stage::kOff, 0, cfg, "boot");
  CHECK(!o.relay[kMaster]);
  CHECK(closed_taps(o) == 0);
}

void test_start_sequence() {
  power_reset();
  PowerConfig cfg;  // low_tap=1, mid_tap=2, break=500, settle=200

  // t=0: master closes, no tap yet.
  PowerOutputs o = tick(Stage::kLow, 0, cfg, "start");
  CHECK(o.relay[kMaster]);
  CHECK(closed_taps(o) == 0);

  // t=1000: tap 1 closes (settle elapsed).
  o = tick(Stage::kLow, 1000, cfg, "start+settle");
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kTap1]);
  CHECK(!o.relay[kTap2]);

  // steady state keeps the same combination.
  o = tick(Stage::kLow, 2000, cfg, "steady");
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kTap1]);
}

void test_change_is_break_before_make() {
  power_reset();
  PowerConfig cfg;
  tick(Stage::kLow, 0, cfg, "change/start");
  tick(Stage::kLow, 1000, cfg, "change/low");

  // Switching LOW -> MID at t=2000 opens tap 1, does NOT close tap 2.
  PowerOutputs o = tick(Stage::kMid, 2000, cfg, "change/off");
  CHECK(o.relay[kMaster]);
  CHECK(closed_taps(o) == 0);

  // 300 ms later is still inside break_ms (500): still no tap.
  o = tick(Stage::kMid, 2300, cfg, "change/break");
  CHECK(closed_taps(o) == 0);

  // After break_ms tap 2 closes, master stays on the whole time.
  o = tick(Stage::kMid, 2500, cfg, "change/on");
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kTap2]);
  CHECK(!o.relay[kTap1]);
}

void test_full_bypasses_transformer() {
  power_reset();
  PowerConfig cfg;
  tick(Stage::kFull, 0, cfg, "full/start");
  PowerOutputs o = tick(Stage::kFull, 1000, cfg, "full/on");
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kFull]);
  CHECK(closed_taps(o) == 1);
}

void test_stop_sequence() {
  power_reset();
  PowerConfig cfg;
  tick(Stage::kMid, 0, cfg, "stop/start");
  tick(Stage::kMid, 1000, cfg, "stop/mid");

  // Off: tap opens first, master stays closed during the break.
  PowerOutputs o = tick(Stage::kOff, 2000, cfg, "stop/open-tap");
  CHECK(o.relay[kMaster]);
  CHECK(closed_taps(o) == 0);

  // Inside break_ms the master must still be closed.
  o = tick(Stage::kOff, 2200, cfg, "stop/break");
  CHECK(o.relay[kMaster]);

  // After break_ms the master opens.
  o = tick(Stage::kOff, 2500, cfg, "stop/master-off");
  CHECK(!o.relay[kMaster]);
  CHECK(closed_taps(o) == 0);
}

void test_tap_mapping_and_clamp() {
  power_reset();
  PowerConfig cfg;
  cfg.low_tap = 3;
  cfg.mid_tap = 4;
  tick(Stage::kLow, 0, cfg, "map/start");
  PowerOutputs o = tick(Stage::kLow, 1000, cfg, "map/low");
  CHECK(o.relay[static_cast<uint8_t>(Relay::kTap3)]);

  // Out-of-range tap numbers are clamped to 1..4.
  power_reset();
  cfg.low_tap = 0;
  cfg.mid_tap = 9;
  tick(Stage::kLow, 0, cfg, "clamp/start");
  o = tick(Stage::kLow, 1000, cfg, "clamp/low");
  CHECK(o.relay[kTap1]);
  power_reset();
  tick(Stage::kMid, 0, cfg, "clamp/start2");
  o = tick(Stage::kMid, 1000, cfg, "clamp/mid");
  CHECK(o.relay[static_cast<uint8_t>(Relay::kTap4)]);
}

void test_millis_overflow() {
  power_reset();
  PowerConfig cfg;
  const uint32_t base = 0xFFFFFF00u;  // wraps 256 ms later
  tick(Stage::kLow, base, cfg, "wrap/start");
  // t = base + 300 (wrap over 0) -> settle elapsed -> tap 1 closes.
  PowerOutputs o = tick(Stage::kLow, base + 300u, cfg, "wrap/settle");
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kTap1]);
}

}  // namespace

int main() {
  test_boot_off();
  test_start_sequence();
  test_change_is_break_before_make();
  test_full_bypasses_transformer();
  test_stop_sequence();
  test_tap_mapping_and_clamp();
  test_millis_overflow();

  std::printf("%d checks, %d failures\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
