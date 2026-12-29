// =============================================================================
// power_stage_test.cpp — host tests for the relay mask.
//
// The winding short is excluded by the changeover chain wiring; the software
// only has to produce a valid unary prefix: master on for every stage != off,
// and chain relays closed as a contiguous run starting at K2 (no gaps, never
// more than 4 = 230 V, so the "open" position K6 NO is never selected).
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
constexpr uint8_t kStep1 = static_cast<uint8_t>(Relay::kStep1);
constexpr uint8_t kStep5 = static_cast<uint8_t>(Relay::kStep5);

int step_count(const PowerOutputs &o) {
  int n = 0;
  for (uint8_t i = kStep1; i <= kStep5; ++i) {
    if (o.relay[i]) {
      ++n;
    }
  }
  return n;
}

// Chain relays must form a prefix K2..K_{2+count-1}: no gap, nothing after.
bool is_prefix(const PowerOutputs &o) {
  bool gap = false;
  for (uint8_t i = kStep1; i <= kStep5; ++i) {
    if (o.relay[i] && gap) {
      return false;
    }
    if (!o.relay[i]) {
      gap = true;
    }
  }
  return true;
}

void test_off() {
  PowerConfig cfg;
  const PowerOutputs o = power_stage(Stage::kOff, cfg);
  CHECK(!o.relay[kMaster]);
  CHECK(step_count(o) == 0);
}

void test_defaults() {
  PowerConfig cfg;  // Test-Mapping: low=0 (66 V), mid=1 (105 V), full=2 (163 V)

  PowerOutputs o = power_stage(Stage::kLow, cfg);
  CHECK(o.relay[kMaster]);
  CHECK(step_count(o) == 0);  // all-off chain = 66 V

  o = power_stage(Stage::kMid, cfg);
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kStep1]);
  CHECK(step_count(o) == 1);

  o = power_stage(Stage::kFull, cfg);
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kStep1]);
  CHECK(o.relay[kStep1 + 1]);
  CHECK(!o.relay[kStep1 + 2]);
  CHECK(step_count(o) == 2);
}

void test_prefix_invariant_all_steps() {
  // For every stage and every configured step count: master on, chain is a
  // contiguous prefix, count == min(steps, 4).
  for (uint8_t steps = 0; steps <= 6; ++steps) {
    PowerConfig cfg;
    cfg.low_steps = steps;
    cfg.mid_steps = steps;
    cfg.full_steps = steps;
    const Stage stages[] = {Stage::kLow, Stage::kMid, Stage::kFull};
    for (Stage s : stages) {
      const PowerOutputs o = power_stage(s, cfg);
      const uint8_t expected = steps > 4 ? 4 : steps;
      ++g_checks;
      if (!o.relay[kMaster] || !is_prefix(o) || step_count(o) != expected) {
        ++g_failures;
        std::printf("  FAIL: stage=%u steps=%u -> count=%d prefix=%d\n",
                    static_cast<unsigned>(s), steps, step_count(o),
                    is_prefix(o) ? 1 : 0);
      }
    }
  }
}

void test_custom_mapping() {
  PowerConfig cfg;
  cfg.low_steps = 1;  // 105 V
  cfg.mid_steps = 3;  // 198 V
  cfg.full_steps = 4;
  PowerOutputs o = power_stage(Stage::kLow, cfg);
  CHECK(step_count(o) == 1);
  o = power_stage(Stage::kMid, cfg);
  CHECK(step_count(o) == 3);
}

void test_clamp() {
  PowerConfig cfg;
  cfg.low_steps = 9;   // clamped to 4 = 230 V, never the open position
  cfg.mid_steps = 255;
  PowerOutputs o = power_stage(Stage::kLow, cfg);
  CHECK(step_count(o) == 4);
  CHECK(!o.relay[kStep5]);
  o = power_stage(Stage::kMid, cfg);
  CHECK(step_count(o) == 4);
}

}  // namespace

int main() {
  test_off();
  test_defaults();
  test_prefix_invariant_all_steps();
  test_custom_mapping();
  test_clamp();

  std::printf("%d checks, %d failures\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
