// =============================================================================
// power_stage.h — transformer power stage: relay mask from the control stage.
//
// Wiring is a changeover chain (Wechsler-Kette): K1 = master on the primary,
// K2..K6 = chain. The fan U1 is the common of K2 and always follows exactly
// one path through the chain, no matter which coils are energized:
//
//   U1 ← K2 COM
//   K2 NC → tap 4 (66 V)     K2 NO → K3 COM
//   K3 NC → tap 3 (105 V)    K3 NO → K4 COM
//   K4 NC → tap 2 (163 V)    K4 NO → K5 COM
//   K5 NC → tap 1 (198 V)    K5 NO → K6 COM
//   K6 NC → L_sw (230 V)     K6 NO → open
//
// Two taps can therefore never be connected at the same time — a shorted
// winding section is excluded by the wiring, not by software. The selection
// is unary: n energized chain relays select the n-th voltage
// (0 = 66 V, 1 = 105 V, 2 = 163 V, 3 = 198 V, 4 = 230 V, 5 = open).
//
// power_stage() is a pure function: control stage in, relay mask out. No
// timers, no state — the changeover contacts do the break-before-make.
// =============================================================================

#pragma once

#include <cstdint>

#include "bathvent.h"

// One bit per relay; the index is the bit position in PowerOutputs::relay.
enum class Relay : uint8_t {
  kMaster = 0,  // K1
  kStep1 = 1,   // K2
  kStep2 = 2,   // K3
  kStep3 = 3,   // K4
  kStep4 = 4,   // K5
  kStep5 = 5,   // K6
  kCount = 6
};

struct PowerConfig {
  // Vorläufiges Test-Mapping: LOW/MID/FULL auf die ersten drei Positionen
  // (K1 / K2 / K3) = 66 / 105 / 163 V. Endgültige Zuordnung nach den Tests
  // (0..4 = 66/105/163/198/230 V).
  uint8_t low_steps = 0;   // 0 = tap 4 (66 V)
  uint8_t mid_steps = 1;   // 1 = tap 3 (105 V)
  uint8_t full_steps = 2;  // 2 = tap 2 (163 V)
};

struct PowerOutputs {
  bool relay[static_cast<uint8_t>(Relay::kCount)] = {};
};

// Map the control stage to the relay mask (master + unary chain prefix).
PowerOutputs power_stage(Stage stage, const PowerConfig &cfg);
