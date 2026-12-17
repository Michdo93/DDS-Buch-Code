"""Misst die Umlaufzeit (Ping -> Pong -> Ping) für verschiedene Paketgrößen."""
import statistics
import time

from cyclonedds.core import ReadCondition, SampleState, ViewState, InstanceState, WaitSet
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from messtypen import ZUVERLAESSIG, Paket

GROESSEN = [16, 1024, 16 * 1024, 64 * 1024, 1024 * 1024]
RUNDEN = 1000

t = DomainParticipant()
writer = DataWriter(t, Topic(t, "Ping", Paket), qos=ZUVERLAESSIG)
reader = DataReader(t, Topic(t, "Pong", Paket), qos=ZUVERLAESSIG)
neu = ReadCondition(reader, SampleState.NotRead | ViewState.Any | InstanceState.Any)
warten = WaitSet(t)
warten.attach(neu)
while (writer.get_publication_matched_status().current_count == 0
       or reader.get_subscription_matched_status().current_count == 0):
    time.sleep(0.05)

print(f"{'Größe':>9} {'Median':>9} {'99 %':>9} {'Maximum':>9}   (Umlaufzeit)")
for groesse in GROESSEN:
    nutzlast = bytes(groesse)
    runden = RUNDEN if groesse < 1024 * 1024 else 100
    zeiten = []
    for nr in range(runden + 20):                   # 20 Runden zum Aufwärmen
        start = time.perf_counter_ns()
        writer.write(Paket(nr, start, nutzlast))
        antwort = []
        while not antwort:
            warten.wait(duration(seconds=2))
            antwort = reader.take(N=1)
        if nr >= 20:
            zeiten.append((time.perf_counter_ns() - start) / 1000)
    zeiten.sort()
    p99 = zeiten[int(len(zeiten) * 0.99) - 1]
    print(f"{groesse:>8} B {statistics.median(zeiten):>7.0f} µs {p99:>7.0f} µs "
          f"{zeiten[-1]:>7.0f} µs")
