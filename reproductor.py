import time
from grabador import Grabador

IDLE    = "idle"
RUNNING = "running"
ARRIVED = "arrived"

_TURN_MS               = 350
_INTERSECT_CONFIRM_MS  = 200
_INTERSECT_COOLDOWN_MS = 800


class Reproductor:
    def __init__(self, motors):
        self._motors       = motors
        self._state        = IDLE
        self._sequence     = []
        self._position     = None
        self._is_turning   = False
        self._turn_cmd     = "stop"
        self._t_turn       = 0
        self._t_intersect  = 0
        self._t_last_int   = 0
        self._last_turn    = "left"

    @property
    def state(self):
        return self._state

    @property
    def position(self):
        return self._position

    def start(self, sequence, destination):
        if not sequence:
            self._state = ARRIVED
            return False
        self._sequence    = list(sequence)
        self._position    = destination
        self._state       = RUNNING
        self._is_turning  = False
        self._t_intersect = 0
        self._t_last_int  = 0
        self._last_turn    = "left"
        print("PLAY:", destination, "| pasos:", self._sequence)
        return True

    def cancel(self):
        self._state    = IDLE
        self._sequence = []
        self._motors.stop()

    def poll(self, L, C, R):
        if self._state in (IDLE, ARRIVED):
            return "stop"

        now = time.ticks_ms()

        # ── Ejecutando giro ───────────────────────────────
        if self._is_turning:
            if time.ticks_diff(now, self._t_turn) >= _TURN_MS:
                self._is_turning  = False
                self._t_last_int  = now
                self._t_intersect = 0
            else:
                return self._turn_cmd

        # ── Sin más comandos → llegó ──────────────────────
        if not self._sequence:
            print("PLAY: llegó a", self._position)
            self._state = ARRIVED
            self._motors.stop()
            return "stop"

        next_cmd    = self._sequence[0]
        cooldown_ok = time.ticks_diff(now, self._t_last_int) >= _INTERSECT_COOLDOWN_MS

        # ── Giro: esperar intersección para ejecutar ──────
        if next_cmd in ("left", "right", "backward"):
            if Grabador.is_intersection(L, C, R) and cooldown_ok:
                if self._t_intersect == 0:
                    self._t_intersect = now
                elif time.ticks_diff(now, self._t_intersect) >= _INTERSECT_CONFIRM_MS:
                    self._sequence.pop(0)
                    self._turn_cmd    = next_cmd
                    self._is_turning  = True
                    self._t_turn      = now
                    self._t_intersect = 0
                    print("PLAY: giro →", next_cmd)
                    return next_cmd
            elif not Grabador.is_intersection(L, C, R):
                self._t_intersect = 0
            return self._line_follow(L, C, R)

        # ── Forward: consumir en intersección o fin ───────
        if next_cmd == "forward":
            if Grabador.is_intersection(L, C, R) and cooldown_ok:
                if self._t_intersect == 0:
                    self._t_intersect = now
                elif time.ticks_diff(now, self._t_intersect) >= _INTERSECT_CONFIRM_MS:
                    self._t_intersect = 0
                    self._t_last_int  = now
                    self._sequence.pop(0)
                    print("PLAY: forward consumido")
                    return "forward"
            elif not Grabador.is_intersection(L, C, R):
                self._t_intersect = 0

            if not L and not C and not R:
                self._sequence.pop(0)
                if not self._sequence:
                    self._state = ARRIVED
                    self._motors.stop()
                    return "stop"

            return self._line_follow(L, C, R)

        return "stop"

    def _line_follow(self, L, C, R):
        if C:
            return "forward"
        if L and not R:
            self._last_turn = "left"
            return "left"
        if R and not L:
            self._last_turn = "right"
            return "right"
        if L and R:
            return "forward"
        return "search_right" if self._last_turn == "right" else "search_left"
