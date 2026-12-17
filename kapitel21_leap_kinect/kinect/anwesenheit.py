"""Macht aus dem Tiefenstrom ein kleines Zustands-Topic: Steht jemand vor dem Spiegel?

    Kinect/Tiefe (30/s, 37 KiB) --> anwesenheit.py --> Kinect/Anwesenheit (bei Änderung)
"""
import sys
import time

import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from kinecttypen import LIVE, ZUSTAND, Anwesenheit, Tiefenbild

ZONEN = [("nah", 1.0), ("mittel", 2.0), ("fern", float("inf"))]
HYSTERESE = 0.1          # 10 cm über die Grenze hinaus, bevor die Zone wechselt


def zone_fuer(abstand, aktuell):
    if abstand is None:
        return "leer"
    unten = 0.0
    for name, oben in ZONEN:
        if name == aktuell and unten - HYSTERESE <= abstand < oben + HYSTERESE:
            return aktuell
        unten = oben
    return next(name for name, oben in ZONEN if abstand < oben)


sekunden = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
t = DomainParticipant()
reader = DataReader(t, Topic(t, "Kinect/Tiefe", Tiefenbild), qos=LIVE)
writer = DataWriter(t, Topic(t, "Kinect/Anwesenheit", Anwesenheit), qos=ZUSTAND)
start, letzte_zone, bilder = time.monotonic(), None, 0

for bild in reader.take_iter(timeout=duration(seconds=sekunden)):
    bilder += 1
    mm = np.asarray(bild.mm, dtype=np.uint16).reshape(bild.hoehe, bild.breite)
    mitte = mm[30:90, 40:120]                      # mittlerer Bildbereich
    gueltig = mitte[mitte > 0]
    # 2. Perzentil statt Minimum: einzelne verrauschte Pixel stören nicht
    abstand = float(np.percentile(gueltig, 2)) / 1000 if gueltig.size > 50 else None
    zone = zone_fuer(abstand, letzte_zone)
    if zone != letzte_zone:
        writer.write(Anwesenheit("spiegel", zone, abstand or 0.0, time.time_ns()))
        text = f"{abstand:.2f} m" if abstand else "-"
        print(f"[{time.monotonic() - start:5.1f} s] Zone {zone:6} ({text})", flush=True)
        letzte_zone = zone
    if time.monotonic() - start > sekunden:
        break
print(f"{bilder} Tiefenbilder ausgewertet")
