// =============================================================================
// power_stage_test.cpp — host tests for the relay mask.
//
// The winding short is excluded by the priority chain wiring; the software
// only has to pick the right relay: master on for every stage != off, at most
// one chain relay (K2..K5) closed, K6 (only used for its NC = 66 V) never
// energized.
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
constexpr uint8_t kChain1 = static_cast<uint8_t>(Relay::kChain1);
constexpr uint8_t kChain4 = static_cast<uint8_t>(Relay::kChain4);
constexpr uint8_t kChain5 = static_cast<uint8_t>(Relay::kChain5);

int chain_count(const PowerOutputs &o) {
  int n = 0;
  for (uint8_t i = kChain1; i <= kChain5; ++i) {
    if (o.relay[i]) {
      ++n;
    }
  }
  return n;
}

void test_off() {
  PowerConfig cfg;
  const PowerOutputs o = power_stage(Stage::kOff, cfg);
  CHECK(!o.relay[kMaster]);
  CHECK(chain_count(o) == 0);
}

void test_defaults() {
  PowerConfig cfg;  // low=0 (66 V), mid=1 (K2, 105 V), full=2 (K3, 163 V)

  PowerOutputs o = power_stage(Stage::kLow, cfg);
  CHECK(o.relay[kMaster]);
  CHECK(chain_count(o) == 0);  // no chain relay = K6 NC = 66 V

  o = power_stage(Stage::kMid, cfg);
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kChain1]);  // K2
  CHECK(chain_count(o) == 1);

  o = power_stage(Stage::kFull, cfg);
  CHECK(o.relay[kMaster]);
  CHECK(o.relay[kChain1 + 1]);  // K3
  CHECK(!o.relay[kChain1]);     // K2 stays off
  CHECK(chain_count(o) == 1);
}

void test_one_hot_invariant() {
  // Every configurable value for every stage: master on, exactly one chain
  // relay (or none for 0), K6 never energized, values > 4 clamped to K5.
  for (uint8_t sel = 0; sel <= 6; ++sel) {
    PowerConfig cfg;
    cfg.low_relay = sel;
    cfg.mid_relay = sel;
    cfg.full_relay = sel;
    const Stage stages[] = {Stage::kLow, Stage::kMid, Stage::kFull};
    for (Stage s : stages) {
      const PowerOutputs o = power_stage(s, cfg);
      const uint8_t want_sel = sel > 4 ? 4 : sel;
      ++g_checks;
      if (!o.relay[kMaster] || o.relay[kChain5] ||
          chain_count(o) != (want_sel == 0 ? 0 : 1)) {
        ++g_failures;
        std::printf("  FAIL: stage=%u sel=%u count=%d\n",
                    static_cast<unsigned>(s), sel, chain_count(o));
      }
      if (want_sel >= 1 && !o.relay[kChain1 + (want_sel - 1)]) {
        ++g_failures;
        std::printf("  FAIL: stage=%u sel=%u wrong relay\n",
                    static_cast<unsigned>(s), sel);
      }
    }
  }
}

void test_custom_mapping() {
  PowerConfig cfg;
  cfg.low_relay = 1;   // K2 = 105 V
  cfg.mid_relay = 3;   // K4 = 198 V
  cfg.full_relay = 4;  // K5 = 230 V
  PowerOutputs o = power_stage(Stage::kLow, cfg);
  CHECK(o.relay[kChain1]);
  o = power_stage(Stage::kMid, cfg);
  CHECK(o.relay[kChain1 + 2]);  // K4
  o = power_stage(Stage::kFull, cfg);
  CHECK(o.relay[kChain4]);      // K5
}

}  // namespace

int main() {
  test_off();
  test_defaults();
  test_one_hot_invariant();
  test_custom_mapping();

  std::printf("%d checks, %d failures\n", g_checks, g_failures);
  return g_failures == 0 ? 0 : 1;
}
