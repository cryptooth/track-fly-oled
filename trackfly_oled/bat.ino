// Battery level from a 100k/100k divider (battery + -> 100k -> ADC pin -> 100k -> GND; GPIO1
// hand-wired, GPIO0 on the single-sided board),
// read every 2 s. Without a divider (USB only) the pin reads near 0 V and nothing is
// shown; a reading counts only once three in a row agree, so a floating pin stays hidden.

static uint8_t BAT_PIN = 1;

static float batVolts = 0;      // smoothed battery voltage
static int batPercent = -1;     // 0..100, -1 = no battery seen
static int batAgree = 0;

extern Settings cfg;

void batBegin() {
  if (cfg.board == 1) BAT_PIN = 0;
  analogReadResolution(12);
  analogSetPinAttenuation(BAT_PIN, ADC_11db);   // up to ~2.5 V on the pin = 5 V at the battery
}

// Resting Li-ion voltage -> charge, a little conservative (the screen and WiFi load it).
static int batPctFrom(float v) {
  static const float V[] = {3.30, 3.45, 3.55, 3.62, 3.67, 3.72, 3.78, 3.85, 3.95, 4.05, 4.15};
  static const int   C[] = {   0,    3,    8,   16,   26,   38,   50,   63,   78,   90,  100};
  if (v <= V[0]) return 0;
  for (int i = 1; i < 11; i++)
    if (v < V[i]) return C[i - 1] + (int)((v - V[i - 1]) / (V[i] - V[i - 1]) * (C[i] - C[i - 1]) + 0.5f);
  return 100;
}

void batLoop() {
  static uint32_t at = 0;
  static float lastV = 0;
  if (at && millis() - at < 2000) return;
  at = millis();
  uint32_t mv = 0;
  for (int i = 0; i < 16; i++) mv += analogReadMilliVolts(BAT_PIN);
  float v = mv / 16.0f * 2.0f / 1000.0f;            // the divider halves the battery voltage
  bool sane = v > 2.9f && v < 4.6f && fabsf(v - lastV) < 0.15f;
  lastV = v;
  batAgree = sane ? min(batAgree + 1, 3) : 0;
  if (batAgree < 3) { batPercent = -1; batVolts = sane ? v : 0; return; }
  batVolts = batVolts > 2.9f ? batVolts * 0.8f + v * 0.2f : v;
  batPercent = batPctFrom(batVolts);
}

int batPct() { return batPercent; }
float batV() { return batVolts; }
