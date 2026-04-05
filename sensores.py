from machine import Pin
import config

class Sensors:
    def __init__(self):
        # GPIO34/35 are input-only on ESP32; no pull needed from L298N side
        self._left   = Pin(config.LEFT_SENSOR,   Pin.IN)
        self._center = Pin(config.CENTER_SENSOR, Pin.IN)
        self._right  = Pin(config.RIGHT_SENSOR,  Pin.IN)

        self._active_low = config.LINE_ACTIVE_LOW

    def _read(self, pin):
        """Return True if line is detected under this sensor."""
        raw = pin.value()
        return (raw == 0) if self._active_low else (raw == 1)

    def read(self):
        """Return (left, center, right) as booleans. True = line detected."""
        return ( 
            self._read(self._left),
               self._read(self._center),
               self._read(self._right),
        )
    def read_raw(self):
        """Valores crudos para diagnóstico."""
        return (
            self._left.value(),
            self._center.value(),
            self._right.value(),
        )