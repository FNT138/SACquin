import socket
import network
import config

# ── Minimal HTML page ────────────────────────────────────
_HTML = b"""\
HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n
<!DOCTYPE html><html><head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LineBot</title>
<style>
 body{font-family:sans-serif;text-align:center;background:#111;color:#eee;margin:0;padding:20px}
 h2{color:#0cf}
 .g{display:grid;grid-template-columns:repeat(3,80px);gap:8px;justify-content:center;margin:16px auto}
 button{padding:14px;font-size:14px;border:none;border-radius:8px;
        background:#0cf;color:#111;font-weight:bold;cursor:pointer;width:80px}
 button:active{background:#09a}
 .stop{background:#f44;color:#fff;width:80px}
 .mode{background:#4a4;color:#fff;margin-top:12px;width:260px;padding:12px;font-size:13px}
 #status{margin-top:12px;font-size:13px;color:#aaa}
</style>
<script>
function cmd(a){
  fetch('/cmd?action='+a).then(r=>r.text()).then(t=>{
    document.getElementById('status').innerText=t;
  });
}
</script>
</head><body>
<h2>&#x1F916; LineBot Control</h2>
<div class="g">
  <div></div>
  <button onclick="cmd('forward')">&#9650; FWD</button>
  <div></div>
  <button onclick="cmd('left')">&#9664; LEFT</button>
  <button class="stop" onclick="cmd('stop')">STOP</button>
  <button onclick="cmd('right')">RIGHT &#9654;</button>
  <div></div>
  <button onclick="cmd('backward')">&#9660; BWD</button>
  <div></div>
</div>
<br>
<button class="mode" onclick="cmd('toggle_mode')">&#x21BB; Toggle AUTO / MANUAL</button>
<div id="status">Ready</div>
</body></html>
"""

_404 = b"HTTP/1.1 404 Not Found\r\nConnection: close\r\n\r\nNot found"


class WebServer:
    def __init__(self, state):
        """
        state: shared dict with keys 'mode' and 'command'
        mode    : 'auto' | 'manual'
        command : last web command string
        """
        self._state = state
        self._sock  = None

    def start(self):
        wifi = network.WLAN(network.STA_IF)
        wifi.active(True)
        wifi.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
        while not wifi.isconnected():
            pass
        print("IP: ", wifi.ifconfig()[0])

    def poll(self):
        """Call every loop iteration. Non-blocking."""
        if self._sock is None:
            return
        try:
            conn, _ = self._sock.accept()
        except OSError:
            return                          # no pending connection

        try:
            conn.settimeout(0.3)
            req = conn.recv(256).decode("utf-8", "ignore")

            if "GET /cmd" in req:
                action = self._parse_action(req)
                reply  = self._handle(action)
                conn.send(b"HTTP/1.1 200 OK\r\nConnection: close\r\n\r\n")
                conn.send(reply.encode())
            elif "GET / " in req or "GET /index" in req:
                conn.send(_HTML)
            else:
                conn.send(_404)
        except Exception:
            pass
        finally:
            conn.close()

    # ── internals ────────────────────────────────────────
    @staticmethod
    def _parse_action(req):
        try:
            qs = req.split("GET /cmd?action=")[1].split(" ")[0].strip()
            return qs
        except Exception:
            return ""

    def _handle(self, action):
        s = self._state
        if action == "toggle_mode":
            s["mode"] = "manual" if s["mode"] == "auto" else "auto"
            s["command"] = "stop"
            return "Mode: " + s["mode"].upper()

        if action in ("forward", "backward", "left", "right", "stop"):
            if s["mode"] == "manual":
                s["command"] = action
            return ("CMD: " + action) if s["mode"] == "manual" else "Switch to MANUAL first"

        return "Unknown command"