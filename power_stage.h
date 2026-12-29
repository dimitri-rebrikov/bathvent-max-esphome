// =============================================================================
// power_stage.h — transformer power stage: relay mask from the control stage.
//
// Wiring is a priority chain (Wechsler-Kette): K1 = master on the primary,
// K2..K6 = chain. Each relay interrupts the chain (NC opens) and puts its own
// tap on the fan (NO closes). Fan U1 is the common of K2:
//
//   U1 ← K2 COM
//   K2 NO → tap 3 (105 V)    K2 NC → K3 COM
//   K3 NO → tap 2 (163 V)    K3 NC → K4 COM
//   K4 NO → tap 1 (198 V)    K4 NC → K5 COM
//   K5 NO → L_sw (230 V)     K5 NC → K6 COM
//   K6 NO → free             K6 NC → tap 4 (66 V)
//
// The fan always follows exactly one path, no matter which coils are
// energized: the first energized relay along the chain wins. Two taps can
// therefore never be connected at the same time — a shorted winding section
// is excluded by the wiring, not by software. One relay selects its tap:
//
//   0 = no chain relay (K6 NC) → 66 V
//   1 = K2 → 105 V
//   2 = K3 → 163 V
//   3 = K4 → 198 V
//   4 = K5 → 230 V (L_sw)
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
  kChain1 = 1,  // K2 → 105 V
  kChain2 = 2,  // K3 → 163 V
  kChain3 = 3,  // K4 → 198 V
  kChain4 = 4,  // K5 → 230 V
  kChain5 = 5,  // K6 → nur NC (66 V), wird nie angezogen
  kCount = 6
};

struct PowerConfig {
  // Vorläufiges Test-Mapping: LOW = nur Master (66 V), MID = K2 (105 V),
  // FULL = K3 (163 V). Frei wählbar 0..4 (66/105/163/198/230 V).
  uint8_t low_relay = 0;   // 0 = kein Kettenrelais (66 V)
  uint8_t mid_relay = 1;   // 1 = K2 (105 V)
  uint8_t full_relay = 2;  // 2 = K3 (163 V)
};

struct PowerOutputs {
  bool relay[static_cast<uint8_t>(Relay::kCount)] = {};
};

// Map the control stage to the relay mask (master + one chain relay).
PowerOutputs power_stage(Stage stage, const PowerConfig &cfg);
