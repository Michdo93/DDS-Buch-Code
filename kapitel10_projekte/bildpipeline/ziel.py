"""Ziel: sammelt die Auswertungen und misst Durchsatz und Latenz."""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from pipelinetypen import AUFGABEN, Auswertung

ANZAHL = int(sys.argv[1]) if len(sys.argv) > 1 else 300
t = DomainParticipant()
reader = DataReader(t, Topic(t, "Auswertungen", Auswertung, qos=AUFGABEN), qos=AUFGABEN)
start_ns, latenzen, je_worker = None, [], {}
for a in reader.take_iter(timeout=duration(seconds=30)):
    start_ns = min(start_ns or a.zeit_ns, a.zeit_ns)    # erstes gesendetes Bild
    latenzen.append((time.time_ns() - a.zeit_ns) / 1e6)
    je_worker[a.worker] = je_worker.get(a.worker, 0) + 1
    if len(latenzen) == ANZAHL:
        break
dauer = (time.time_ns() - start_ns) / 1e9
print(f"{len(latenzen)} Bilder in {dauer:.1f} s = {len(latenzen) / dauer:.0f} Bilder/s")
print("je Worker:", dict(sorted(je_worker.items())))
