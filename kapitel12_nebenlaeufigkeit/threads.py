"""Drei Threads schreiben über einen gemeinsamen Writer, ein Thread liest."""
import random
import threading
import time
from collections import Counter

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Wert

qos = Qos(Policy.Reliability.Reliable(duration(seconds=1)), Policy.History.KeepAll)
t = DomainParticipant()
topic = Topic(t, "Werte", Wert, qos=qos)
writer = DataWriter(t, topic, qos=qos)          # DDS-Entitäten sind threadsicher
reader = DataReader(t, topic, qos=qos)
empfangen = Counter()


def sensor(name):
    for nr in range(200):
        writer.write(Wert(name, nr, random.uniform(18, 25)))
        time.sleep(0.002)


def leser():
    for w in reader.take_iter(timeout=duration(seconds=1)):
        empfangen[w.quelle] += 1


lesethread = threading.Thread(target=leser)
lesethread.start()
start = time.monotonic()
sensoren = [threading.Thread(target=sensor, args=(n,)) for n in ("eg", "og", "dg")]
for s in sensoren:
    s.start()
for s in sensoren:
    s.join()
lesethread.join()
print(f"empfangen nach {time.monotonic() - start:.1f} s:", dict(sorted(empfangen.items())))
