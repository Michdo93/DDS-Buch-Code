"""Web-Dashboard: zeigt den DDS-Kamerastrom im Browser und schickt Befehle."""
import threading
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration
from flask import Flask, Response, jsonify, request

from medientypen import LIVE, STEUERUNG, Bild, Steuerung

app = Flask(__name__)
t = DomainParticipant()
bilder = DataReader(t, Topic(t, "Kamera", Bild, qos=LIVE), qos=LIVE)
befehle = DataWriter(t, Topic(t, "KameraSteuerung", Steuerung, qos=STEUERUNG),
                     qos=STEUERUNG)
neuestes = {"jpeg": b"", "nr": -1, "zeit": 0.0, "anzahl": 0}
sperre = threading.Lock()


def empfangen():
    for b in bilder.take_iter(timeout=duration(seconds=3600)):
        with sperre:
            neuestes.update(jpeg=bytes(b.jpeg), nr=b.nr, zeit=time.time(),
                            anzahl=neuestes["anzahl"] + 1)


threading.Thread(target=empfangen, daemon=True).start()

SEITE = """<!doctype html><meta charset="utf-8"><title>DDS-Kamera</title>
<body style="font-family:sans-serif;background:#111;color:#eee">
<h2>DDS-Kamera</h2><img src="/stream" width="480"><p id="info"></p>
<p>fps <input id="fps" type="number" value="10" min="1" max="30">
Qualität <input id="q" type="number" value="70" min="10" max="95">
<button onclick="senden(false)">Übernehmen</button>
<button onclick="senden(true)">Pause</button></p>
<script>
function senden(pause){fetch('/steuerung',{method:'POST',headers:{'Content-Type':
'application/json'},body:JSON.stringify({fps:+fps.value,qualitaet:+q.value,pause:pause})})}
setInterval(()=>fetch('/status').then(r=>r.json()).then(s=>info.textContent=
'Bild '+s.nr+' – '+s.anzahl+' empfangen'),1000)
</script>"""


@app.route("/")
def seite():
    return SEITE


@app.route("/stream")
def stream():
    def bilderfolge():
        letzte = -1
        while True:
            with sperre:
                nr, jpeg = neuestes["nr"], neuestes["jpeg"]
            if nr != letzte and jpeg:
                letzte = nr
                yield b"--rahmen\r\nContent-Type: image/jpeg\r\n\r\n" + jpeg + b"\r\n"
            time.sleep(0.02)
    return Response(bilderfolge(), mimetype="multipart/x-mixed-replace; boundary=rahmen")


@app.route("/status")
def status():
    with sperre:
        return jsonify(nr=neuestes["nr"], anzahl=neuestes["anzahl"])


@app.route("/steuerung", methods=["POST"])
def steuerung():
    d = request.get_json()
    befehle.write(Steuerung("kamera-1", float(d["fps"]), int(d["qualitaet"]),
                            bool(d["pause"])))
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, threaded=True)
