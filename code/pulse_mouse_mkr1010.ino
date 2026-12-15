// Pulse sensor -> Arduino MKR WiFi 1010 -> USB serial. No library needed.
// v2: stricter beat detection to reject noise and double-counted beats.
//
// Wiring: sensor S -> A0, sensor + -> VCC (3.3V), sensor - -> GND
// Output: "BPM:72" only once several consistent beats have been seen.
//
// DEBUG_MODE 1 = print raw signal (use Serial Plotter)
// DEBUG_MODE 2 = print signal, smoothed signal and amplitude (use Serial Plotter)

const int DEBUG_MODE = 0;

const int PULSE_PIN = A0;
const unsigned long SAMPLE_US = 5000;       // 200 samples per second
const unsigned long MIN_BEAT_GAP_MS = 350;  // ignore beats closer than this (max ~170 BPM)
const unsigned long MAX_BEAT_GAP_MS = 1500; // slower than this (< 40 BPM) restarts
const float MIN_AMPLITUDE = 35.0;           // smoothed wave must swing at least this much
const float SMOOTHING = 0.15f;              // lower = smoother (removes small second bump)
const float GAP_TOLERANCE = 0.25f;          // beats must be within 25% of each other
const int GAPS_NEEDED = 3;                  // consistent gaps before a BPM is shown

float smooth = 0;
float peak = 0, trough = 0;
bool above = false;
unsigned long lastSample = 0, lastBeat = 0, ledOffAt = 0;

const int RING = 4;
unsigned long gaps[RING];
int gapCount = 0, gapIndex = 0;

void clearGaps() {
  gapCount = 0;
  gapIndex = 0;
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);
  analogReadResolution(10);
  smooth = analogRead(PULSE_PIN);
  peak = smooth;
  trough = smooth;
}

void loop() {
  unsigned long nowUs = micros();
  if (nowUs - lastSample < SAMPLE_US) return;
  lastSample = nowUs;
  unsigned long now = millis();

  int raw = analogRead(PULSE_PIN);
  smooth += SMOOTHING * (raw - smooth);

  if (smooth > peak) peak = smooth; else peak -= (peak - smooth) * 0.003f;
  if (smooth < trough) trough = smooth; else trough += (smooth - trough) * 0.003f;

  float amp = peak - trough;
  float high = trough + amp * 0.6f;
  float low  = trough + amp * 0.4f;

  if (DEBUG_MODE == 1) { Serial.println(raw); return; }
  if (DEBUG_MODE == 2) {
    Serial.print(raw); Serial.print(',');
    Serial.print(smooth); Serial.print(',');
    Serial.println(amp);
    return;
  }

  // Weak signal = no finger (or noise): throw away everything
  if (amp < MIN_AMPLITUDE) {
    clearGaps();
    lastBeat = 0;
    above = false;
  } else if (!above && smooth > high) {
    above = true;
    if (now - lastBeat > MIN_BEAT_GAP_MS) {
      if (lastBeat != 0 && now - lastBeat <= MAX_BEAT_GAP_MS) {
        unsigned long gap = now - lastBeat;

        // Compare with the average of recent gaps; inconsistent = noise, start over
        if (gapCount > 0) {
          unsigned long s = 0;
          for (int i = 0; i < gapCount; i++) s += gaps[i];
          float avg = (float)s / gapCount;
          if (fabs((float)gap - avg) > GAP_TOLERANCE * avg) clearGaps();
        }

        gaps[gapIndex] = gap;
        gapIndex = (gapIndex + 1) % RING;
        if (gapCount < RING) gapCount++;

        if (gapCount >= GAPS_NEEDED) {
          unsigned long sum = 0;
          for (int i = 0; i < gapCount; i++) sum += gaps[i];
          int bpm = (int)(60000UL * gapCount / sum);
          if (bpm >= 40 && bpm <= 200) {
            Serial.print("BPM:");
            Serial.println(bpm);
          }
        }
      } else {
        clearGaps();
      }
      lastBeat = now;
      digitalWrite(LED_BUILTIN, HIGH);
      ledOffAt = now + 80;
    }
  } else if (above && smooth < low) {
    above = false;
  }

  if (ledOffAt && now > ledOffAt) {
    digitalWrite(LED_BUILTIN, LOW);
    ledOffAt = 0;
  }
}
