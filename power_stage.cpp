// =============================================================================
// power_stage.cpp — relay mask for the priority chain.
// =============================================================================

#include "power_stage.h"

namespace {

// Only K2..K5 are selectable (1..4); 0 = no chain relay (K6 NC, 66 V).
inline uint8_t clamp_relay(uint8_t n) { return n > 4 ? 4 : n; }

uint8_t relay_for(Stage stage, const PowerConfig &cfg) {
  switch (stage) {
    case Stage::kLow:
      return clamp_relay(cfg.low_relay);
    case Stage::kMid:
      return clamp_relay(cfg.mid_relay);
    case Stage::kFull:
      return clamp_relay(cfg.full_relay);
    default:
      return 0;
  }
}

}  // namespace

PowerOutputs power_stage(Stage stage, const PowerConfig &cfg) {
  PowerOutputs out;
  if (stage == Stage::kOff) {
    return out;  // master open, all chain relays off
  }
  out.relay[static_cast<uint8_t>(Relay::kMaster)] = true;
  const uint8_t r = relay_for(stage, cfg);
  if (r >= 1) {
    // 1..4 → K2..K5 == Relay::kChain1..kChain4
    out.relay[static_cast<uint8_t>(Relay::kChain1) + (r - 1)] = true;
  }
  return out;
}
