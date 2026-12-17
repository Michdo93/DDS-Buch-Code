"""Steuerbare Kamera: sendet Bilder und folgt Befehlen aus dem Dashboard."""
import argparse
import time

import cv2
import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from medientypen import LIVE, STEUERUNG, Bild, Steuerung

p = argparse.ArgumentParser()
p.add_argument("--sim", action="store_true")
p.add_argument("--sekunden", type=float, default=0)
args = p.parse_args()

t = DomainParticipant()
bilder = DataWriter(t, Topic(t, "Kamera", Bild, qos=LIVE), qos=LIVE)
befehle = DataReader(t, Topic(t, "KameraSteuerung", Steuerung, qos=STEUERUNG),
                     qos=STEUERUNG)
kamera = None if args.sim else cv2.VideoCapture(0)
stand = Steuerung("kamera-1", fps=10.0, qualitaet=70, pause=False)

nr, start = 0, time.monotonic()
while not args.sekunden or time.monotonic() - start < args.sekunden:
    for s in befehle.take(N=5):
        if s.quelle == stand.quelle and s != stand:
            stand = s
            print(f"neuer Befehl: {s.fps:g} fps, Qualität {s.qualitaet}, "
                  f"{'Pause' if s.pause else 'läuft'}", flush=True)
    if stand.pause:
        time.sleep(0.1)
        continue
    if kamera:
        ok, bild = kamera.read()
    else:
        bild = np.full((360, 480, 3), 30, np.uint8)
        cv2.putText(bild, f"{nr}", (40, 200), cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 200, 255), 6)
    ok, jpeg = cv2.imencode(".jpg", bild, [cv2.IMWRITE_JPEG_QUALITY, stand.qualitaet])
    bilder.write(Bild(stand.quelle, nr, time.time_ns(), bild.shape[1], bild.shape[0],
                      jpeg.tobytes()))
    nr += 1
    time.sleep(1 / stand.fps)
