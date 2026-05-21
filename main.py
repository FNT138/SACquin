import time
import config
from motores            import Motors
from sensores           import Sensors
from seguimiento_lineas import decide
from servidor_web       import WebServer
from grabador           import Grabador
from reproductor        import Reproductor

time.sleep(3)

state = {
    "mode":         "auto",
    "command":      "stop",
    "rec_origin":   "pos0",
    "rec_dest":     "",
    "rec_action":   None,
    "rec_save":     False,
    "rec_finish":   False,
    "rec_restart":  False,
    "rec_waiting":  False,
    "play_origin":  "pos0",
    "play_dest":    "",
    "play_start":   False,
    "position":     "pos0",
    "msg":          "",
    "routes":       [],
}

motors      = Motors()
sensors     = Sensors()
grabador    = Grabador()
reproductor = Reproductor(motors)
server      = WebServer(state)
server.start()

state["routes"] = Grabador.list_routes()
print("LineBot listo. Rutas:", state["routes"])

_dispatch = {
    "forward":  motors.forward,
    "backward": motors.backward,
    "left":     motors.turn_left,
    "right":    motors.turn_right,
    "stop":     motors.stop,
    "search":   motors.search,
    "search_left":  motors.search_left,
    "search_right": motors.search_right,
}

_prev_cmd = None
_prev_mode = state["mode"]
_loop_us  = config.LOOP_MS * 1000

while True:
    t0 = time.ticks_us()

    server.poll()

    current_mode = state["mode"]
    if current_mode != _prev_mode:
        if _prev_mode == "record" and current_mode != "record":
            grabador.stop()
        if (_prev_mode == "play" and current_mode != "play" and
                reproductor.state == "running"):
            reproductor.cancel()
        _prev_mode = current_mode

    L, C, R = False, False, False
    cmd = "stop"

    # ════════════════════════════════════════════════════
    # MODO AUTO
    # ════════════════════════════════════════════════════
    if state["mode"] == "auto":
        L, C, R = sensors.read()
        cmd = decide((L, C, R))

    # ════════════════════════════════════════════════════
    # MODO MANUAL
    # ════════════════════════════════════════════════════
    elif state["mode"] == "manual":
        cmd = state["command"]

    # ════════════════════════════════════════════════════
    # MODO RECORD
    # ════════════════════════════════════════════════════
    elif state["mode"] == "record":

        if state["rec_restart"] or not grabador.recording:
            state["rec_restart"] = False
            grabador.start(state["rec_origin"])
            state["msg"] = "Grabando desde " + state["rec_origin"]

        state["rec_waiting"] = grabador.waiting

        if grabador.waiting:
            cmd = "stop"
            if state["rec_action"] is not None:
                cmd = grabador.resolve_intersection(state["rec_action"])
                state["rec_action"] = None
                state["rec_waiting"] = False
                state["msg"] = "Ejecutando: " + cmd
        else:
            L, C, R = sensors.read()
            cmd = decide((L, C, R))
            if grabador.poll_intersection(L, C, R):
                cmd = "stop"
                state["rec_waiting"] = True
                state["msg"] = "Intersección — elige dirección"

        if state["rec_save"] and state["rec_dest"]:
            ok = grabador.save_checkpoint(state["rec_dest"])
            state["rec_save"] = False
            state["routes"]   = Grabador.list_routes()
            state["msg"]      = ("Guardado: " + state["rec_origin"] +
                                 "→" + state["rec_dest"]) if ok else "Error"

        if state["rec_finish"] and state["rec_dest"]:
            ok = grabador.finish(state["rec_dest"])
            state["rec_finish"] = False
            state["routes"]     = Grabador.list_routes()
            state["mode"]       = "auto"
            state["msg"]        = "Ruta guardada ✓" if ok else "Error al guardar"
            cmd = "stop"

    # ════════════════════════════════════════════════════
    # MODO PLAY
    # ════════════════════════════════════════════════════
    elif state["mode"] == "play":

        if state["play_start"]:
            state["play_start"] = False
            seq = Grabador.get_route(state["play_origin"], state["play_dest"])
            if seq:
                reproductor.start(seq, state["play_dest"])
                state["msg"] = ("Reproduciendo: " + state["play_origin"] +
                                "→" + state["play_dest"])
            else:
                state["msg"]  = "Ruta no encontrada"
                state["mode"] = "auto"

        if reproductor.state == "arrived":
            state["position"] = reproductor.position
            state["mode"]     = "auto"
            state["msg"]      = "Llegó a " + state["position"]
            cmd = "stop"
        elif reproductor.state == "running":
            L, C, R = sensors.read()
            cmd = reproductor.poll(L, C, R)
        else:
            cmd = "stop"

    # ════════════════════════════════════════════════════
    # EJECUTAR COMANDO
    # ════════════════════════════════════════════════════
    if cmd != _prev_cmd:
        fn = _dispatch.get(cmd, motors.stop)
        fn()
        _prev_cmd = cmd

    elapsed  = time.ticks_diff(time.ticks_us(), t0)
    sleep_us = _loop_us - elapsed
    if sleep_us > 0:
        time.sleep_us(sleep_us)
