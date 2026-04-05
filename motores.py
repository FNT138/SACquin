import time
from machine import Pin, PWM
import config

# Duty alto inicial para vencer inercia estática
_KICK_DUTY = min(1023, int(config.SPEED_FULL * 1.3))
_KICK_MS   = 80  # ms de kickstart — ajustar si sigue clavado


class Motors:
    def __init__(self):
        # Direction pins
        self._lf = Pin(config.LEFT_FWD,  Pin.OUT)
        self._lb = Pin(config.LEFT_BWD,  Pin.OUT)
        self._rf = Pin(config.RIGHT_FWD, Pin.OUT)
        self._rb = Pin(config.RIGHT_BWD, Pin.OUT)

        # PWM speed pins
        self._pwm_l = PWM(Pin(config.PWM_LEFT),  freq=config.PWM_FREQ, duty=0)
        self._pwm_r = PWM(Pin(config.PWM_RIGHT), freq=config.PWM_FREQ, duty=0)

        self._moving = False
        self.stop()

    # ── primitives ───────────────────────────────────────
    def _set_left(self, fwd, bwd, speed):
        self._lf.value(fwd)
        self._lb.value(bwd)
        self._pwm_l.duty(speed)

    def _set_right(self, fwd, bwd, speed):
        self._rf.value(fwd)
        self._rb.value(bwd)
        self._pwm_r.duty(speed)
    
    def _kickstart(self, left_fwd, left_bwd, right_fwd, right_bwd, speed):
        """
        Pulso breve a duty alto para vencer inercia estática.
        Solo se aplica cuando los motores estaban detenidos.
        No bloquea el loop si ya están en movimiento.
        """
        if not self._moving:
            self._set_left(left_fwd,  left_bwd,  _KICK_DUTY)
            self._set_right(right_fwd, right_bwd, _KICK_DUTY)
            time.sleep_ms(_KICK_MS)
        self._set_left(left_fwd,  left_bwd,  speed)
        self._set_right(right_fwd, right_bwd, speed)
        self._moving = True

    # ── public commands ──────────────────────────────────
    def forward(self, speed=None):
        s = speed or config.SPEED_FULL
        self._kickstart(1, 0, 1, 0, s)

    def backward(self, speed=None):
        s = speed or config.SPEED_FULL
        self._kickstart(0, 1, 0, 1, s)

    def turn_left(self, speed=None):
        s = speed or config.SPEED_TURN
        self._kickstart(0, 1, 1, 0, s)

    def turn_right(self, speed=None):
        s = speed or config.SPEED_TURN
        self._kickstart(1, 0, 0, 1, s)

    def stop(self):
        self._set_left(0, 0, 0)
        self._set_right(0, 0, 0)
        self._moving = False

    def search(self):
        """Slow left pivot used when line is lost."""
        s = config.SPEED_SEARCH
        self._kickstart(0, 1, 1, 0, s) 