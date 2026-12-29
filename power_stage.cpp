// =============================================================================
// power_stage.cpp — relay sequencing for the transformer power stage.
// =============================================================================

#include "power_stage.h"

namespace {

// Internal target codes: 0 = none, 1..4 = tap 1..4, 5 = full (230 V direct).
constexpr uint8_t kNone = 0;
constexpr uint8_t kFull = 5;

struct PowerState {
  bool master_on = false;
  uint32_t master_at = 0;      // when the master closed
  uint8_t active = kNone;      // relay currently closed (0, 1..4, 5)
  bool tap_off_valid = false;  // a tap was opened; break_ms applies from here
  uint32_t tap_off_at = 0;
};

PowerState g_power;

// Wrap-safe elapsed milliseconds (uint32 subtraction is correct across the
// ~49.7 day millis() overflow).
inline uint32_t elapsed(uint32_t now, uint32_t then) { return now - then; }

inline uint8_t clamp_tap(uint8_t tap) {
  return tap < 1 ? 1 : (tap > 4 ? 4 : tap);
}

uint8_t target_for(Stage stage, const PowerConfig &cfg) {
  switch (stage) {
    case Stage::kLow:
      return clamp_tap(cfg.low_tap);
    case Stage::kMid:
      return clamp_tap(cfg.mid_tap);
    case Stage::kFull:
      return kFull;
    default:
      return kNone;
  }
}

}  // namespace

void power_reset() { g_power = PowerState(); }

PowerOutputs power_tick(Stage desired, uint32_t now_ms, const PowerConfig &cfg) {
  const uint8_t target = target_for(desired, cfg);

  if (target == kNone) {
    // Stop: open the tap first, the master only after the break time.
    if (g_power.active != kNone) {
      g_power.active = kNone;
      g_power.tap_off_valid = true;
      g_power.tap_off_at = now_ms;
    } else if (g_power.master_on &&
               (!g_power.tap_off_valid ||
                elapsed(now_ms, g_power.tap_off_at) >= cfg.break_ms)) {
      g_power.master_on = false;
    }
  } else if (!g_power.master_on) {
    // Start: master first, the tap follows after settle_ms.
    g_power.master_on = true;
    g_power.master_at = now_ms;
  } else if (g_power.active == target) {
    // Steady state — nothing to do.
  } else if (g_power.active != kNone) {
    // Changing tap: open the old one first, close the new one after break_ms.
    g_power.active = kNone;
    g_power.tap_off_valid = true;
    g_power.tap_off_at = now_ms;
  } else if (elapsed(now_ms, g_power.master_at) >= cfg.settle_ms &&
             (!g_power.tap_off_valid ||
              elapsed(now_ms, g_power.tap_off_at) >= cfg.break_ms)) {
    g_power.active = target;
    g_power.tap_off_valid = false;
  }

  PowerOutputs out;
  out.relay[static_cast<uint8_t>(Relay::kMaster)] = g_power.master_on;
  if (g_power.active == kFull) {
    out.relay[static_cast<uint8_t>(Relay::kFull)] = true;
  } else if (g_power.active >= 1 && g_power.active <= 4) {
    // Relay::kTap1..kTap4 have the indices 1..4.
    out.relay[g_power.active] = true;
  }
  return out;
}
