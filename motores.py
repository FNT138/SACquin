from machine import Pin, PWM
import config


class Motors:
    def __init__(self):
        self._lf = Pin(config.LEFT_FWD, Pin.OUT)
        self._lb = Pin(config.LEFT_BWD, Pin.OUT)
        self._rf = Pin(config.RIGHT_FWD, Pin.OUT)
        self._rb = Pin(config.RIGHT_BWD, Pin.OUT)

        self._pwm_l = PWM(Pin(config.PWM_LEFT), freq=config.PWM_FREQ, duty=0)
        self._pwm_r = PWM(Pin(config.PWM_RIGHT), freq=config.PWM_FREQ, duty=0)

        self.stop()

    @staticmethod
    def _clamp_speed(speed):
        if speed < 0:
            return 0
        if speed > 1023:
            return 1023
        return speed

    def _set_left(self, fwd, bwd, speed):
        self._lf.value(fwd)
        self._lb.value(bwd)
        self._pwm_l.duty(self._clamp_speed(speed))

    def _set_right(self, fwd, bwd, speed):
        self._rf.value(fwd)
        self._rb.value(bwd)
        self._pwm_r.duty(self._clamp_speed(speed))

    def forward(self, speed=None):
        s = speed if speed is not None else config.SPEED_FULL
        self._set_left(1, 0, s)
        self._set_right(1, 0, s)

    def backward(self, speed=None):
        s = speed if speed is not None else config.SPEED_FULL
        self._set_left(0, 1, s)
        self._set_right(0, 1, s)

    def turn_left(self, speed=None):
        s = speed if speed is not None else config.SPEED_TURN
        self._set_left(0, 1, s)
        self._set_right(1, 0, s)

    def turn_right(self, speed=None):
        s = speed if speed is not None else config.SPEED_TURN
        self._set_left(1, 0, s)
        self._set_right(0, 1, s)

    def stop(self):
        self._set_left(0, 0, 0)
        self._set_right(0, 0, 0)

    def search_left(self):
        self.turn_left(config.SPEED_SEARCH)

    def search_right(self):
        self.turn_right(config.SPEED_SEARCH)

    def search(self):
        self.search_left()
