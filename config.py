# ── WiFi ────────────────────────────────────────────────
WIFI_SSID     = "Invitados - Guests"
WIFI_PASSWORD = "tecnologiaparaelmundo"

DEBUG = False

# ── Sensor pins (input-only safe GPIOs) ─────────────────
LEFT_SENSOR   = 12
CENTER_SENSOR = 14
RIGHT_SENSOR  = 27

# Sensor polarity: True = LOW means line detected (typical)
LINE_ACTIVE_LOW = True

# ── Motor direction pins ─────────────────────────────────
LEFT_FWD  = 32
LEFT_BWD  = 33
RIGHT_FWD = 18
RIGHT_BWD = 19
# ── PWM enable pins (ENA / ENB on L298N) ────────────────
PWM_LEFT  = 26
PWM_RIGHT = 5

PWM_FREQ  = 1000        # Hz

# ── Speed constants (0–1023) ─────────────────────────────
SPEED_FULL  = 700
SPEED_TURN  = 600
SPEED_SEARCH= 500

# ── Loop timing ──────────────────────────────────────────
LOOP_MS = 10            # target loop period in ms
