"""Request/Reply-Client: schickt Anfragen und wartet auf die passende Antwort."""
import os
import time

from cyclonedds.core import (InstanceState, QueryCondition, SampleState, ViewState,
                             WaitSet)
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from rechner_typen import Anfrage, Antwort

ich = f"client-{os.getpid()}"
qos = Qos(Policy.Reliability.Reliable(duration(seconds=1)), Policy.History.KeepAll)
t = DomainParticipant()
anfragen = DataWriter(t, Topic(t, "Rechner_Anfrage", Anfrage), qos=qos)
antworten = DataReader(t, Topic(t, "Rechner_Antwort", Antwort), qos=qos)
# Nur Antworten an mich – den Filter wertet der Reader lokal aus
meine = QueryCondition(antworten, SampleState.Any | ViewState.Any | InstanceState.Any,
                       lambda s: s.client == ich)
warten = WaitSet(t)
warten.attach(meine)
while anfragen.get_publication_matched_status().current_count == 0:
    time.sleep(0.05)
time.sleep(0.2)


def rechne(nummer, a, op, b, frist=2.0):
    anfragen.write(Anfrage(ich, nummer, a, b, op))
    ende = time.monotonic() + frist
    while (rest := ende - time.monotonic()) > 0:
        warten.wait(duration(seconds=rest))          # schläft, bis eine Antwort da ist
        for antwort in antworten.take(N=10, condition=meine):
            if antwort.nummer == nummer:
                return antwort
    return None


for nr, (a, op, b) in enumerate([(6, "*", 7), (10, "/", 4), (1, "/", 0)], 1):
    start = time.perf_counter()
    r = rechne(nr, a, op, b)
    ms = (time.perf_counter() - start) * 1000
    print(f"{a} {op} {b} = {r.ergebnis} {r.fehler}  ({ms:.2f} ms)"
          if r else "keine Antwort")
