from machine import Pin, PWM
import config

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

    # ── public commands ──────────────────────────────────
    def forward(self, speed=None):
        s = speed or config.SPEED_FULL
        self._set_left(1, 0, s)
        self._set_right(1, 0, s)

    def backward(self, speed=None):
        s = speed or config.SPEED_FULL
        self._set_left(0, 1, s)
        self._set_right(0, 1, s)

    def turn_left(self, speed=None):
        s = speed or config.SPEED_TURN
        self._set_left(0, 1, s)   # left motor reverse
        self._set_right(1, 0, s)  # right motor forward

    def turn_right(self, speed=None):
        s = speed or config.SPEED_TURN
        self._set_left(1, 0, s)
        self._set_right(0, 1, s)

    def stop(self):
        self._set_left(0, 0, 0)
        self._set_right(0, 0, 0)

    def search(self):
        """Slow left pivot used when line is lost."""
        self._set_left(0, 1, config.SPEED_SEARCH)
        self._set_right(1, 0, config.SPEED_SEARCH)