"""Schreibt dauerhaft Temperaturen – ein Testobjekt für die Werkzeuge."""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.topic import Topic

from temperatur import Temperatur

sekunden = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
t = DomainParticipant(qos=Qos(Policy.EntityName("wohnzimmer-sensor")))
writer = DataWriter(t, Topic(t, "Temperaturen", Temperatur))
start, nr = time.monotonic(), 0
while time.monotonic() - start < sekunden:
    writer.write(Temperatur("wohnzimmer", 21.0 + (nr % 10) / 10, nr))
    nr += 1
    time.sleep(0.5)
