import ujson
import time

RUTAS_FILE = "/rutas.json"

_INTERSECT_CONFIRM_MS  = 200
_INTERSECT_COOLDOWN_MS = 800


class Grabador:
    def __init__(self):
        self._recording   = False
        self._origin      = None
        self._sequence    = []
        self._waiting     = False
        self._t_intersect = 0
        self._t_last_int  = 0
        self._last_cmd    = None

    @property
    def recording(self):
        return self._recording

    @property
    def waiting(self):
        return self._waiting

    def start(self, origin):
        self._recording   = True
        self._origin      = origin
        self._sequence    = []
        self._waiting     = False
        self._t_intersect = 0
        self._t_last_int  = 0
        self._last_cmd    = None
        print("RECORD: iniciando desde", origin)

    def stop(self):
        self._recording = False
        self._waiting   = False
        self._sequence  = []
        print("RECORD: cancelado")

    def record_cmd(self, cmd):
        if not self._recording or self._waiting:
            return
        if cmd == "stop" or cmd.startswith("search"):
            return
        if cmd != self._last_cmd:
            self._sequence.append(cmd)
            self._last_cmd = cmd
            print("RECORD: +", cmd, "| total:", len(self._sequence))

    @staticmethod
    def is_intersection(L, C, R):
        """
        True si hay intersección T o cruce +.
        L=1 C=1 R=1  cruce completo
        L=1 C=1 R=0  T ramal izquierdo
        L=0 C=1 R=1  T ramal derecho
        L=0 C=1 R=0  línea recta — NO es intersección
        """
        return C and (L or R)

    def poll_intersection(self, L, C, R):
        if not self._recording or self._waiting:
            return False

        now = time.ticks_ms()
        cooldown_ok = time.ticks_diff(now, self._t_last_int) >= _INTERSECT_COOLDOWN_MS

        if self.is_intersection(L, C, R) and cooldown_ok:
            if self._t_intersect == 0:
                self._t_intersect = now
            elif time.ticks_diff(now, self._t_intersect) >= _INTERSECT_CONFIRM_MS:
                self._t_intersect = 0
                self._t_last_int  = now
                self._waiting     = True
                print("RECORD: intersección L:{} C:{} R:{}".format(
                    int(L), int(C), int(R)))
                return True
        elif not self.is_intersection(L, C, R):
            self._t_intersect = 0

        return False

    def resolve_intersection(self, cmd):
        if not self._waiting:
            return "stop"
        self._waiting  = False
        self._sequence.append(cmd)
        self._last_cmd = cmd
        print("RECORD: resuelta →", cmd)
        return cmd

    def save_checkpoint(self, destination):
        if not self._recording or not self._sequence:
            print("RECORD: nada que guardar")
            return False
        key   = "{}_{}".format(self._origin, destination)
        rutas = self._load_file()
        rutas[key] = list(self._sequence)
        ok = self._save_file(rutas)
        if ok:
            print("RECORD: guardado", key, "→", self._sequence)
        return ok

    def finish(self, destination):
        ok = self.save_checkpoint(destination)
        self._recording = False
        self._waiting   = False
        return ok

    @staticmethod
    def _load_file():
        try:
            with open(RUTAS_FILE, "r") as f:
                return ujson.load(f)
        except Exception:
            return {}

    @staticmethod
    def _save_file(data):
        try:
            with open(RUTAS_FILE, "w") as f:
                ujson.dump(data, f)
            return True
        except Exception as e:
            print("RECORD: error guardando:", e)
            return False

    @staticmethod
    def list_routes():
        try:
            with open(RUTAS_FILE, "r") as f:
                data = ujson.load(f)
            return list(data.keys())
        except Exception:
            return []

    @staticmethod
    def get_route(origin, destination):
        key = "{}_{}".format(origin, destination)
        try:
            with open(RUTAS_FILE, "r") as f:
                data = ujson.load(f)
            return data.get(key, None)
        except Exception:
            return None

    @staticmethod
    def delete_route(key):
        try:
            with open(RUTAS_FILE, "r") as f:
                data = ujson.load(f)
            if key in data:
                del data[key]
                with open(RUTAS_FILE, "w") as f:
                    ujson.dump(data, f)
                return True
        except Exception:
            pass
        return False

    @staticmethod
    def clear_all():
        try:
            with open(RUTAS_FILE, "w") as f:
                ujson.dump({}, f)
            return True
        except Exception:
            return False
