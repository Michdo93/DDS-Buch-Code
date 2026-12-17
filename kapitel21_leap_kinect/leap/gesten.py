"""Zweite Stufe: macht aus ~110 Handbildern pro Sekunde wenige Gesten-Ereignisse.

    Leap/Hand (110/s) --> gesten.py --> Leap/Geste (wenige pro Minute)
"""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from handtypen import EREIGNIS, LIVE, Geste, Hand


class Gestenerkennung:
    """Mit Hysterese: Eine Geste erzeugt genau ein Ereignis."""

    def __init__(self, melden):
        self.melden = melden
        self.pinch = self.faust = False
        self.letztes_wischen = 0.0

    def neu(self, hand):
        if not self.pinch and hand.pinch > 0.8:
            self.pinch = True
            self.melden("pinch", hand.seite, "")
        elif self.pinch and hand.pinch < 0.3:
            self.pinch = False
        if not self.faust and hand.grab > 0.8:
            self.faust = True
            self.melden("grab", hand.seite, "")
        elif self.faust and hand.grab < 0.3:
            self.faust = False
        vx = hand.geschwindigkeit[0]
        if abs(vx) > 300 and time.monotonic() - self.letztes_wischen > 1.0:
            self.letztes_wischen = time.monotonic()
            self.melden("wischen", hand.seite, "rechts" if vx > 0 else "links")


sekunden = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
t = DomainParticipant()
reader = DataReader(t, Topic(t, "Leap/Hand", Hand), qos=LIVE)
writer = DataWriter(t, Topic(t, "Leap/Geste", Geste), qos=EREIGNIS)
start = time.monotonic()
latenzen = []


def melden(art, seite, richtung):
    writer.write(Geste(art, seite, richtung, time.time_ns()))
    print(f"[{time.monotonic() - start:5.1f} s] {art:8} {seite} {richtung}", flush=True)


erkennung = Gestenerkennung(melden)
for hand in reader.take_iter(timeout=duration(seconds=sekunden)):
    latenzen.append((time.time_ns() - hand.zeit_ns) / 1000)
    erkennung.neu(hand)
    if time.monotonic() - start > sekunden:
        break
latenzen.sort()
print(f"{len(latenzen)} Handbilder, Latenz Median {latenzen[len(latenzen) // 2]:.0f} µs")
