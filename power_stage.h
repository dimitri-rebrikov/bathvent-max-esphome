// =============================================================================
// power_stage.h — relay sequencing for the transformer power stage.
//
// Six HF41F relays behind a ULN2803A:
//   K1 master  : L -> fuse -> K1 -> L_sw (trafo winding top, 230 V = L_sw)
//   K2..K5 taps: transformer taps 1..4 -> fan U1
//   K6 full    : L_sw (230 V, trafo bypassed) -> fan U1
//
// Two rules the hardware cannot forgive:
//   1. Never two tap relays at once — they would short a section of the
//      transformer winding (blown fuse, welded contacts).
//   2. The master must be closed before any tap/full relay and must open only
//      after all tap relays are open.
//
// power_tick() is called once per second from the same interval lambda as
// bathvent_tick() (packages/bathvent_logic.yaml). It enforces both rules with
// a break-before-make delay (break_ms) and a settle delay after the master
// closes (settle_ms). Driven by millis() timestamps, so the host test can use
// a synthetic clock.
//
// Note: the interval ticks once per second, so the effective delays are the
// next tick after break_ms / settle_ms (i.e. 1 s with the default settings).
// =============================================================================

#pragma once

#include <cstdint>

#include "bathvent.h"

// One bit per relay; the index is the bit position in PowerOutputs::relay.
enum class Relay : uint8_t {
  kMaster = 0,
  kTap1 = 1,
  kTap2 = 2,
  kTap3 = 3,
  kTap4 = 4,
  kFull = 5,
  kCount = 6
};

struct PowerConfig {
  uint8_t low_tap = 1;       // 1..4: tap relay used for Stage::kLow
  uint8_t mid_tap = 2;       // 1..4: tap relay used for Stage::kMid
  uint32_t break_ms = 500;   // all taps off -> next tap on
  uint32_t settle_ms = 200;  // master on -> tap on
};

struct PowerOutputs {
  bool relay[static_cast<uint8_t>(Relay::kCount)] = {};
};

// Advance the relay sequence towards the desired stage.
PowerOutputs power_tick(Stage desired, uint32_t now_ms, const PowerConfig &cfg);

// Drop the internal state (host tests / explicit reset) — all relays off.
void power_reset();
