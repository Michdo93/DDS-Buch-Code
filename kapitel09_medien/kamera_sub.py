"""Kamera-Subscriber: zeigt den Strom an oder misst ihn (--messen)."""
import argparse
import time

import cv2
import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from medientypen import LIVE, Bild

p = argparse.ArgumentParser()
p.add_argument("--messen", type=float, default=0, help="Sekunden messen statt anzeigen")
args = p.parse_args()

t = DomainParticipant()
reader = DataReader(t, Topic(t, "Kamera", Bild, qos=LIVE), qos=LIVE)
anzahl, latenzen, letzte, start = 0, [], -1, time.monotonic()
for b in reader.take_iter(timeout=duration(seconds=10)):
    latenzen.append((time.time_ns() - b.zeit_ns) / 1e6)
    anzahl += 1
    if args.messen:
        letzte = b.nr
        if time.monotonic() - start > args.messen:
            break
        continue
    bild = cv2.imdecode(np.frombuffer(bytes(b.jpeg), np.uint8), cv2.IMREAD_COLOR)
    cv2.imshow("DDS-Kamera", bild)
    if cv2.waitKey(1) == 27:              # Esc beendet
        break
if latenzen:
    latenzen.sort()
    print(f"{anzahl} Bilder empfangen, letztes Nr. {letzte}")
    print(f"Latenz Median {latenzen[len(latenzen) // 2]:.2f} ms, "
          f"95 % unter {latenzen[int(len(latenzen) * 0.95)]:.2f} ms")
