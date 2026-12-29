// =============================================================================
// power_stage.cpp — relay mask for the changeover chain.
// =============================================================================

#include "power_stage.h"

namespace {

// 5 = "open" (K6 NO) is not a selectable stage; the clamp keeps the mask at
// the 230 V position.
inline uint8_t clamp_steps(uint8_t n) { return n > 4 ? 4 : n; }

uint8_t steps_for(Stage stage, const PowerConfig &cfg) {
  switch (stage) {
    case Stage::kLow:
      return clamp_steps(cfg.low_steps);
    case Stage::kMid:
      return clamp_steps(cfg.mid_steps);
    case Stage::kFull:
      return clamp_steps(cfg.full_steps);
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
  const uint8_t steps = steps_for(stage, cfg);
  for (uint8_t i = 0; i < steps; i++) {
    out.relay[static_cast<uint8_t>(Relay::kStep1) + i] = true;
  }
  return out;
}
