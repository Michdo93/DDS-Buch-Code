"""Worker i von n: bearbeitet nur Aufgaben mit nr % n == i."""
import sys

from cyclonedds.core import (InstanceState, QueryCondition, SampleState, ViewState,
                             WaitSet)
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from pipeline_typen import QOS, Aufgabe, Ergebnis

index, anzahl = int(sys.argv[1]), int(sys.argv[2])
name = f"worker-{index}"


def ist_primzahl(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


t = DomainParticipant()
aufgaben = DataReader(t, Topic(t, "Aufgaben", Aufgabe, qos=QOS), qos=QOS)
ergebnisse = DataWriter(t, Topic(t, "Ergebnisse", Ergebnis, qos=QOS), qos=QOS)
meine = QueryCondition(aufgaben, SampleState.Any | ViewState.Any | InstanceState.Any,
                       lambda a: a.nr % anzahl == index)
warten = WaitSet(t)
warten.attach(meine)
while warten.wait(duration(seconds=3)) > 0:       # 3 s nichts Neues: fertig
    for a in aufgaben.take(N=10, condition=meine):
        n = sum(1 for z in range(a.von, a.bis) if ist_primzahl(z))
        ergebnisse.write(Ergebnis(a.nr, name, n))
        print(f"{name}: Aufgabe {a.nr:2} -> {n} Primzahlen", flush=True)
ergebnisse.wait_for_acks(duration(seconds=2))
