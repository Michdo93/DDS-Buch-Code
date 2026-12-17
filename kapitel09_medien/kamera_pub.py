"""Kamera-Publisher: Webcam (oder Testbild mit --sim) als JPEG über DDS."""
import argparse
import time

import cv2
import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from medientypen import LIVE, Bild

p = argparse.ArgumentParser()
p.add_argument("--sim", action="store_true", help="Testbild statt Webcam")
p.add_argument("--fps", type=float, default=15)
p.add_argument("--sekunden", type=float, default=0, help="0 = endlos")
p.add_argument("--qualitaet", type=int, default=80)
args = p.parse_args()

kamera = None if args.sim else cv2.VideoCapture(0)
t = DomainParticipant()
writer = DataWriter(t, Topic(t, "Kamera", Bild, qos=LIVE), qos=LIVE)


def testbild(nr):
    """Farbverlauf mit wandernder Kugel und Bildnummer – wie eine bewegte Szene."""
    bild = np.zeros((480, 640, 3), np.uint8)
    bild[:, :, 0] = np.linspace(40, 200, 640, dtype=np.uint8)
    bild[:, :, 1] = np.linspace(60, 120, 480, dtype=np.uint8)[:, None]
    x = int(320 + 250 * np.sin(nr / 15))
    cv2.circle(bild, (x, 240), 60, (0, 140, 255), -1)
    cv2.putText(bild, f"Bild {nr}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4,
                (255, 255, 255), 3)
    return bild


nr, start = 0, time.monotonic()
while not args.sekunden or time.monotonic() - start < args.sekunden:
    if kamera:
        ok, bild = kamera.read()
        if not ok:
            break
    else:
        bild = testbild(nr)
    ok, jpeg = cv2.imencode(".jpg", bild, [cv2.IMWRITE_JPEG_QUALITY, args.qualitaet])
    writer.write(Bild("kamera-1", nr, time.time_ns(), bild.shape[1], bild.shape[0],
                      jpeg.tobytes()))
    nr += 1
    time.sleep(max(0.0, start + nr / args.fps - time.monotonic()))
print(f"{nr} Bilder gesendet, zuletzt {len(jpeg) / 1024:.0f} KiB je Bild")
