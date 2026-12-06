// Battery level from a 100k/100k divider (battery + -> 100k -> ADC pin -> 100k -> GND; GPIO1
// hand-wired, GPIO0 on the single-sided board),
// read every 2 s. Without a divider (USB only) the pin reads near 0 V and nothing is
// shown; a reading counts only once three in a row agree, so a floating pin stays hidden.

static uint8_t BAT_PIN = 1;

static float batVolts = 0;      // smoothed battery voltage
static int batPercent = -1;     // 0..100, -1 = no battery seen
static int batAgree = 0;

extern Settings cfg;

// Charger sensing (optional, single-sided board): the charge USB-C's 5 V through a
// 100k / 200k divider to GPIO10 reads HIGH while a charger is plugged in.
static const uint8_t CHG_PIN = 10;
static bool sensed = false;

static bool senseOn() { return cfg.chgSense && cfg.board == 1; }

void batBegin() {
  if (cfg.board == 1) BAT_PIN = 0;
  if (senseOn()) { pinMode(CHG_PIN, INPUT); sensed = digitalRead(CHG_PIN); }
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

// Charging, guessed (the shield has no charge pin). Plugging the charger in lifts the
// cell's voltage by about 0.1 V and it stays up; unplugging drops it the same way. A
// single reading can jump too (WiFi bursts load the cell), so it takes a shift that
// lasts: the median of the newest 4 readings (8 s) against the median of 4 readings
// taken 14-20 s ago. Near 4.2 V it is on the charger.
static bool batChg = false;
static float recent[10];            // the last 20 s of readings, oldest first
static int recentN = 0;
static float lastRaw = 0;

static float median4(const float *p) {
  float a[4]; memcpy(a, p, sizeof a);
  for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) if (a[j] < a[i]) { float t = a[i]; a[i] = a[j]; a[j] = t; }
  return (a[1] + a[2]) / 2;
}

static void chargeGuess(float v) {
  lastRaw = v;
  if (recentN == 10) { memmove(recent, recent + 1, 9 * sizeof(float)); recentN = 9; }
  recent[recentN++] = v;
  if (recentN == 10) {
    float before = median4(recent), now = median4(recent + 6), d = now - before;
    if (d > 0.07f && !batChg) {
      batChg = true; recentN = 0;
      Serial.printf("bat: charger in (%.3f -> %.3f V)\n", before, now);
    } else if (d < -0.07f && batChg) {
      batChg = false; recentN = 0;
      Serial.printf("bat: charger out (%.3f -> %.3f V)\n", before, now);
    }
  }
  // Slow chargers barely lift the voltage at once: then the climb over 5 minutes tells
  // (on the cell alone it only ever sinks), and a sinking voltage ends it.
  static float trend[6];             // batVolts once a minute, oldest first
  static int trendN = 0;
  static uint32_t at = 0;
  if (batPercent >= 0 && (!at || millis() - at >= 60000)) {
    at = millis();
    if (trendN == 6) { memmove(trend, trend + 1, 5 * sizeof(float)); trendN = 5; }
    trend[trendN++] = batVolts;
    if (trendN == 6) {
      float d = trend[5] - trend[0];
      if (d > 0.015f && !batChg) { batChg = true; Serial.printf("bat: climbing %.3f V in 5 min, charging\n", d); }
      else if (d < -0.008f && batChg) { batChg = false; Serial.printf("bat: sinking %.3f V in 5 min, not charging\n", d); }
    }
  }
  if (batVolts >= 4.19f) batChg = true;
}

float batRaw() { return lastRaw; }

static void senseLoop() {
  static uint32_t changedAt = 0;
  static bool raw = false;
  if (!senseOn()) return;
  bool r = digitalRead(CHG_PIN);
  if (r != raw) { raw = r; changedAt = millis(); }
  if (r != sensed && millis() - changedAt > 150) {
    sensed = r;
    Serial.printf("bat: charger %s (GPIO10)\n", r ? "in" : "out");
  }
}

void batLoop() {
  senseLoop();
  static uint32_t at = 0;
  static float lastV = 0;
  if (at && millis() - at < 2000) return;
  at = millis();
  uint32_t mv = 0;
  for (int i = 0; i < 16; i++) mv += analogReadMilliVolts(BAT_PIN);
  float v = mv / 16.0f * 2.0f / 1000.0f;            // the divider halves the battery voltage
  bool sane = v > 2.9f && v < 4.6f && fabsf(v - lastV) < 0.15f;
  lastV = v;
  if (v > 2.9f && v < 4.6f) chargeGuess(v);         // also across a jump: that is the plug
  else recentN = 0;
  batAgree = sane ? min(batAgree + 1, 3) : 0;
  if (batAgree < 3) { batPercent = -1; batVolts = sane ? v : 0; return; }
  // after a jump start from the new level instead of gliding there
  batVolts = batVolts > 2.9f && batPercent >= 0 ? batVolts * 0.8f + v * 0.2f : v;
  batPercent = batPctFrom(batVolts);
}

int batPct() { return batPercent; }
float batV() { return batVolts; }
bool batCharging() { return senseOn() ? sensed : batPercent >= 0 && batChg; }
bool batOnBattery() { return batPercent >= 0 && !batCharging(); }
