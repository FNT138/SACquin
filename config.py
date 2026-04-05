# ── WiFi ────────────────────────────────────────────────
WIFI_SSID     = "miwifi"
WIFI_PASSWORD = "mipass"

# ── Sensor pins (input-only safe GPIOs) ─────────────────
LEFT_SENSOR   = 12
CENTER_SENSOR = 14
RIGHT_SENSOR  = 27

# Sensor polarity: True = LOW means line detected (typical)
LINE_ACTIVE_LOW = True

# ── Motor direction pins ─────────────────────────────────
LEFT_FWD  = 18
LEFT_BWD  = 19
RIGHT_FWD = 32 
RIGHT_BWD = 33 
# ── PWM enable pins (ENA / ENB on L298N) ────────────────
PWM_LEFT  = 5
PWM_RIGHT = 26

PWM_FREQ  = 1000        # Hz

# ── Speed constants (0–1023) ─────────────────────────────
SPEED_FULL  = 600
SPEED_TURN  = 420
SPEED_SEARCH= 350

# ── Loop timing ──────────────────────────────────────────
LOOP_MS = 10            # target loop period in ms
