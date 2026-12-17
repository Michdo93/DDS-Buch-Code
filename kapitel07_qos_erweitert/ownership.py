"""Exclusive Ownership: Der stärkere von zwei Sensoren gewinnt.

Fällt er aus, übernimmt der schwächere."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe


def writer(staerke):
    t = DomainParticipant()
    qos = Qos(Policy.Ownership.Exclusive, Policy.OwnershipStrength(staerke),
              Policy.Liveliness.Automatic(duration(milliseconds=500)))
    return t, DataWriter(t, Topic(t, "Temperatur", Probe, qos=qos), qos=qos)


lt = DomainParticipant()
rqos = Qos(Policy.Ownership.Exclusive,
           Policy.Liveliness.Automatic(duration(milliseconds=500)))
reader = DataReader(lt, Topic(lt, "Temperatur", Probe, qos=rqos), qos=rqos)
haupt_t, haupt = writer(10)        # genauer Hauptsensor
ersatz_t, ersatz = writer(1)       # einfacher Ersatzsensor
time.sleep(0.8)

for runde in range(6):
    if runde == 3:
        haupt_t = haupt = None     # Hauptsensor fällt aus (Prozess weg)
        print("-- Hauptsensor fällt aus --")
        time.sleep(0.8)
    if haupt:
        haupt.write(Probe(runde, "haupt"))
    ersatz.write(Probe(runde, "ersatz"))
    time.sleep(0.2)
    for p in reader.take(N=5):
        print(f"Runde {p.nr}: Wert von {p.text}")
