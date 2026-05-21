import socket
import network
import config
import time

_POSITIONS = ["pos0","pos1","pos2","pos3","pos4","pos5","pos6","pos7"]


def _build_html(state):
    mode   = state.get("mode", "auto")
    pos    = state.get("position", "pos0")
    msg    = state.get("msg", "")
    routes = state.get("routes", [])

    def pos_opts(selected=""):
        return "".join(
            "<option value='{p}' {s}>{p}</option>".format(
                p=p, s="selected" if p == selected else "")
            for p in _POSITIONS
        )

    route_opts = "".join(
        "<option value='{r}'>{r}</option>".format(r=r)
        for r in routes
    ) if routes else "<option value=''>Sin rutas</option>"

    intersect = (
        "<div class='section warn-box'><h3>&#x26A0; Intersección — elige dirección</h3>"
        "<div style='display:flex;gap:8px;justify-content:center'>"
        "<button class='ibtn' onclick=\"cmd('rec_left')\">&#9664; IZQ</button>"
        "<button class='ibtn' onclick=\"cmd('rec_forward')\">&#9650; RECTO</button>"
        "<button class='ibtn' onclick=\"cmd('rec_right')\">DER &#9654;</button>"
        "</div></div>"
    ) if mode == "record" and state.get("rec_waiting", False) else ""

    return (
        "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n"
        "<!DOCTYPE html><html><head>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<meta http-equiv='refresh' content='3'>"
        "<title>LineBot</title>"
        "<style>"
        "body{font-family:sans-serif;text-align:center;background:#111;color:#eee;margin:0;padding:16px}"
        "h2{color:#0cf;margin-bottom:4px}"
        ".badge{background:#333;border-radius:20px;padding:3px 14px;font-size:.8rem;"
        "color:#aaa;display:inline-block;margin-bottom:12px}"
        ".section{background:#1a1a1a;border-radius:10px;padding:14px;margin:10px auto;max-width:340px}"
        "h3{color:#0cf;font-size:.9rem;margin:0 0 10px}"
        ".g{display:grid;grid-template-columns:repeat(3,80px);gap:8px;justify-content:center}"
        "button{padding:12px;font-size:13px;border:none;border-radius:8px;"
        "background:#0cf;color:#111;font-weight:bold;cursor:pointer;width:80px}"
        "button:active{opacity:.6}"
        ".stop{background:#f44;color:#fff}"
        ".mbtn{background:#333;color:#eee;width:100%;padding:10px;"
        "margin:3px 0;border-radius:8px;font-size:13px;font-weight:bold}"
        ".mbtn.active{background:#0cf;color:#111}"
        ".abtn{background:#fa0;color:#111;width:100%;padding:10px;"
        "border-radius:8px;font-size:13px;font-weight:bold;margin-top:6px}"
        ".rbtn{background:#f60;color:#fff}"
        ".ibtn{background:#fa0;color:#111;font-weight:bold;font-size:13px;"
        "border:none;border-radius:8px;padding:12px 18px;cursor:pointer}"
        ".warn-box{background:#2a1a00;border:1px solid #f80;border-radius:10px;"
        "padding:14px;margin:10px auto;max-width:340px}"
        ".dbtn{background:#f44;color:#fff;font-size:11px;padding:6px 10px;"
        "border-radius:6px;width:auto;margin-left:8px}"
        "select{padding:8px;border-radius:6px;background:#333;color:#eee;"
        "border:none;font-size:13px;width:160px}"
        "label{font-size:12px;color:#888}"
        "#msg{margin:10px auto;font-size:12px;color:#0f0;font-weight:bold;min-height:16px}"
        "</style>"
        "<script>"
        "function cmd(a,x){"
        "fetch('/cmd?action='+a+(x||'')).then(r=>r.text()).then(t=>{"
        "document.getElementById('msg').textContent=t"
        "}).catch(()=>setTimeout(()=>cmd(a,x),300))}"
        "function startRec(){"
        "var o=document.getElementById('rec_origin').value;"
        "cmd('mode_record','&origin='+o)}"
        "function saveChk(){"
        "var d=document.getElementById('rec_dest').value;"
        "cmd('rec_save','&dest='+d)}"
        "function finishRec(){"
        "var d=document.getElementById('rec_dest').value;"
        "cmd('rec_finish','&dest='+d)}"
        "function goPlay(){"
        "var o=document.getElementById('play_o').value;"
        "var d=document.getElementById('play_d').value;"
        "cmd('play_go','&origin='+o+'&dest='+d)}"
        "function delRoute(){"
        "var r=document.getElementById('route_list').value;"
        "if(r)cmd('del_route','&key='+r)}"
        "</script></head><body>"
        "<h2>&#x1F916; LineBot</h2>"
        "<div class='badge'>Modo: {mode} | Pos: {pos}</div>"

        "<div class='section'><h3>Modos</h3>"
        "<button class='mbtn {ca}' onclick=\"cmd('mode_auto')\">&#x1F4CD; AUTO</button>"
        "<button class='mbtn {cm}' onclick=\"cmd('mode_manual')\">&#x1F3AE; MANUAL</button>"
        "</div>"

        "<div class='section'><h3>Control Manual</h3>"
        "<div class='g'>"
        "<div></div><button onclick=\"cmd('forward')\">&#9650; FWD</button><div></div>"
        "<button onclick=\"cmd('left')\">&#9664; IZQ</button>"
        "<button class='stop' onclick=\"cmd('stop')\">STOP</button>"
        "<button onclick=\"cmd('right')\">DER &#9654;</button>"
        "<div></div><button onclick=\"cmd('backward')\">&#9660; ATR</button><div></div>"
        "</div></div>"

        "{intersect}"

        "<div class='section'><h3>&#x1F534; Grabar Ruta</h3>"
        "<label>Origen</label><br>"
        "<select id='rec_origin'>{po}</select><br><br>"
        "<button class='abtn rbtn' onclick='startRec()'>&#x25CF; INICIAR GRABACIÓN</button>"
        "<br><br><label>Destino del checkpoint</label><br>"
        "<select id='rec_dest'>{pd}</select><br>"
        "<button class='abtn' style='background:#4a4' onclick='saveChk()'>&#x1F4CD; Guardar posición</button>"
        "<button class='abtn rbtn' onclick='finishRec()'>&#x25A0; Fin grabación</button>"
        "</div>"

        "<div class='section'><h3>&#x25B6; Reproducir Ruta</h3>"
        "<label>Desde</label><br><select id='play_o'>{po2}</select><br><br>"
        "<label>Hasta</label><br><select id='play_d'>{pd2}</select><br><br>"
        "<button class='abtn' onclick='goPlay()'>&#x1F680; IR AL DESTINO</button>"
        "</div>"

        "<div class='section'><h3>&#x1F4BE; Rutas Guardadas</h3>"
        "<select id='route_list'>{routes}</select>"
        "<button class='dbtn' onclick='delRoute()'>&#x2715; Borrar</button><br><br>"
        "<button class='abtn' style='background:#f44;color:#fff' "
        "onclick=\"cmd('clear_routes')\">&#x26A0; Borrar todas</button>"
        "</div>"

        "<div id='msg'>{msg}</div>"
        "</body></html>"
    ).format(
        mode=mode, pos=pos, msg=msg,
        po=pos_opts(state.get("rec_origin","pos0")),
        pd=pos_opts(),
        po2=pos_opts(state.get("play_origin","pos0")),
        pd2=pos_opts(),
        routes=route_opts,
        intersect=intersect,
        ca="active" if mode=="auto"   else "",
        cm="active" if mode=="manual" else "",
    )


_404 = b"HTTP/1.1 404 Not Found\r\nConnection: close\r\n\r\n404"


class WebServer:
    def __init__(self, state):
        self._state = state
        self._sock  = None

    def start(self):
        wifi = network.WLAN(network.STA_IF)
        wifi.active(False)
        time.sleep(1)
        wifi.active(True)
        wifi.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        print("Connecting to Wifi...")
        while not wifi.isconnected():
            time.sleep(0.5)
        ip = wifi.ifconfig()[0]
        print("Conectado. IP:", ip)
        self._sock = socket.socket()
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(('0.0.0.0', 80))
        self._sock.listen(5)
        self._sock.setblocking(False)
        print("Web server en http://", ip)

    def poll(self):
        if self._sock is None:
            return
        try:
            conn, _ = self._sock.accept()
        except OSError:
            return
        try:
            conn.setblocking(False)
            req = b""
            while True:
                try:
                    chunk = conn.recv(128)
                except OSError:
                    break
                if not chunk:
                    break
                req += chunk
                if b"\r\n\r\n" in req:
                    break
            if not req:
                return
            req = req.decode("utf-8", "ignore")
            if "GET /cmd?" in req:
                reply = self._handle(req)
                conn.send(
                    b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n"
                    b"Connection: close\r\nAccess-Control-Allow-Origin: *\r\n\r\n"
                )
                conn.send(reply.encode())
            elif "GET / " in req or "GET /index" in req:
                conn.send(_build_html(self._state).encode())
            else:
                conn.send(_404)
        except Exception:
            pass
        finally:
            conn.close()

    def _handle(self, req):
        s = self._state
        try:
            qs = req.split("GET /cmd?")[1].split(" ")[0]
            params = {}
            for part in qs.split("&"):
                if "=" in part:
                    k, v = part.split("=", 1)
                    params[k] = v.replace("%20"," ").replace("+"," ")
            action = params.get("action", "")
        except Exception:
            return "Error"

        if action == "mode_auto":
            s["mode"] = "auto"; s["command"] = "stop"
            return "Modo: AUTO"

        if action == "mode_manual":
            s["mode"] = "manual"; s["command"] = "stop"
            return "Modo: MANUAL"

        if action in ("forward","backward","left","right","stop"):
            if s["mode"] == "manual":
                s["command"] = action
                return "CMD: " + action
            return "Cambiar a MANUAL primero"

        if action == "mode_record":
            s["mode"]       = "record"
            s["rec_origin"] = params.get("origin", "pos0")
            s["rec_restart"] = True
            s["rec_action"] = None
            s["rec_save"] = False
            s["rec_finish"] = False
            s["rec_waiting"] = False
            s["command"]    = "stop"
            return "Grabando desde " + s["rec_origin"]

        if action == "rec_forward":
            if not s.get("rec_waiting", False): return "Todavia no hay interseccion"
            s["rec_action"] = "forward"; return "Intersección: RECTO"

        if action == "rec_left":
            if not s.get("rec_waiting", False): return "Todavia no hay interseccion"
            s["rec_action"] = "left";    return "Intersección: IZQ"

        if action == "rec_right":
            if not s.get("rec_waiting", False): return "Todavia no hay interseccion"
            s["rec_action"] = "right";   return "Intersección: DER"

        if action == "rec_save":
            dest = params.get("dest","")
            if not dest: return "Selecciona destino"
            s["rec_dest"] = dest; s["rec_save"] = True
            return "Guardando: " + dest

        if action == "rec_finish":
            dest = params.get("dest","")
            if not dest: return "Selecciona destino"
            s["rec_dest"] = dest; s["rec_finish"] = True
            return "Finalizando → " + dest

        if action == "play_go":
            o = params.get("origin","")
            d = params.get("dest","")
            if not o or not d:    return "Selecciona origen y destino"
            if o == d:            return "Origen = Destino"
            s["play_origin"] = o
            s["play_dest"]   = d
            s["play_start"]  = True
            s["mode"]        = "play"
            return "Yendo a " + d

        if action == "del_route":
            from grabador import Grabador
            key = params.get("key","")
            if Grabador.delete_route(key):
                s["routes"] = Grabador.list_routes()
                return "Eliminada: " + key
            return "No encontrada"

        if action == "clear_routes":
            from grabador import Grabador
            Grabador.clear_all()
            s["routes"] = []
            return "Todas eliminadas"

        return "Acción desconocida"
