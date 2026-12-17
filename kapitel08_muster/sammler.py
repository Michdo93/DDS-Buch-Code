"""Sammler: wartet auf alle 12 Ergebnisse und summiert."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from pipeline_typen import QOS, Ergebnis

t = DomainParticipant()
reader = DataReader(t, Topic(t, "Ergebnisse", Ergebnis, qos=QOS), qos=QOS)
start, gesamt, je_worker = time.monotonic(), 0, {}
for e in reader.take_iter(timeout=duration(seconds=20)):
    gesamt += e.primzahlen
    je_worker[e.worker] = je_worker.get(e.worker, 0) + 1
    if sum(je_worker.values()) == 12:
        break
print(f"Primzahlen unter 600 000: {gesamt}  ({time.monotonic() - start:.1f} s)")
print("Aufgaben je Worker:", dict(sorted(je_worker.items())))
