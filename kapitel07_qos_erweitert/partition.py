"""Partitionen: dasselbe Topic, getrennte Bereiche – mit Platzhaltern abonnierbar."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter, Publisher
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader, Subscriber
from cyclonedds.topic import Topic

from typen import Probe


def schreiber(partition):
    t = DomainParticipant()
    pub = Publisher(t, qos=Qos(Policy.Partition([partition])))
    return t, DataWriter(pub, Topic(t, "Licht", Probe))


def leser(*partitionen):
    t = DomainParticipant()
    sub = Subscriber(t, qos=Qos(Policy.Partition(list(partitionen))))
    return t, DataReader(sub, Topic(t, "Licht", Probe),
                         qos=Qos(Policy.History.KeepAll))   # alle behalten


w = {p: schreiber(p) for p in ("haus/eg", "haus/og", "garten")}
leser_eg = leser("haus/eg")
leser_haus = leser("haus/*")
time.sleep(1.0)
for p, (_, writer) in w.items():
    writer.write(Probe(0, p))
time.sleep(0.5)
print("liest haus/eg:", [x.text for x in leser_eg[1].take(N=10)])
print("liest haus/* :", sorted(x.text for x in leser_haus[1].take(N=10)))
