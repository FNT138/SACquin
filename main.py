import time
import config
from motores       import Motors
from sensores      import Sensors
from seguimiento_lineas import decide
from servidor_web   import WebServer
time.sleep(5)
# ── Shared state ─────────────────────────────────────────
state = {
    "mode":    "auto",    # 'auto' | 'manual'
    "command": "stop",    # last manual command
}

# ── Hardware init ─────────────────────────────────────────
motors  = Motors()
sensors = Sensors()
server  = WebServer(state)
server.start()

print("LineBot Listo. Modo:", state["mode"])

# ── Motor dispatcher ──────────────────────────────────────
_dispatch = {
    "forward":  motors.forward,
    "backward": motors.backward,
    "left":     motors.turn_left,
    "right":    motors.turn_right,
    "stop":     motors.stop,
    "search":   motors.search,
}

# ── Main loop ─────────────────────────────────────────────
_prev_cmd   = None
_loop_us    = config.LOOP_MS * 1000

print("Polaridad activa baja:", config.LINE_ACTIVE_LOW)
print("Coloca sensores sobre BLANCO:")
time.sleep(5)
print("BLANCO - RAW:", sensors.read_raw(), "| Procesado:", sensors.read())

print("Coloca sensores sobre NEGRO:")
time.sleep(5)
print("NEGRO  - RAW:", sensors.read_raw(), "| Procesado:", sensors.read())

while True:
    t0 = time.ticks_us()

    # 1. Service web requests (non-blocking)
    server.poll()
    L, C, R = False, False, False
    # 2. Decide command
    if state["mode"] == "auto":
        L, C, R  = sensors.read()       
        cmd  = decide((L, C, R))
    else:
        cmd = state["command"]

    # 3. Execute only on change (avoids redundant PWM writes)
    if cmd != _prev_cmd:
        fn = _dispatch.get(cmd, motors.stop)
        fn()
        _prev_cmd = cmd
        print("Modo:{} CMD:{} | L:{} C:{} R:{}".format(state["mode"], cmd, int(L), int(C), int(R)))

    # 4. Pace the loop to LOOP_MS
    elapsed = time.ticks_diff(time.ticks_us(), t0)
    sleep_us = _loop_us - elapsed
    if sleep_us > 0:
        time.sleep_us(sleep_us)

"""
Sensor State (L, C, R)     →   Action
──────────────────────────────────────────
(*, 1, *)  C=True          →   FORWARD       ← center wins, highest priority
(1, 0, 0)  L only          →   TURN LEFT     ← drifted right, correct
(0, 0, 1)  R only          →   TURN RIGHT    ← drifted left, correct
(1, 0, 1)  L+R, no center  →   FORWARD       ← wide line / junction
(0, 0, 0)  none            →   SEARCH        ← pivot in last known direction
"""