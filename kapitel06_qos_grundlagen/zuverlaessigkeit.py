"""Best Effort gegen Reliable: zwei Reader, ein Writer, 20 000 Samples ohne Pause."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe

ANZAHL = 20_000
schnell = Qos(Policy.Reliability.BestEffort, Policy.History.KeepLast(1))
sicher = Qos(Policy.Reliability.Reliable(max_blocking_time=duration(seconds=1)),
             Policy.History.KeepAll)

# Writer und Reader in getrennten Teilnehmern (wie getrennte Programme)
pt, st, rt = DomainParticipant(), DomainParticipant(), DomainParticipant()
writer = DataWriter(pt, Topic(pt, "Last", Probe), qos=sicher)
r_schnell = DataReader(st, Topic(st, "Last", Probe), qos=schnell)
r_sicher = DataReader(rt, Topic(rt, "Last", Probe), qos=sicher)
while writer.get_publication_matched_status().current_count < 2:
    time.sleep(0.05)
time.sleep(0.5)

zaehler = {"Best Effort / KeepLast(1)": 0, "Reliable / KeepAll": 0}
start = time.monotonic()
for i in range(ANZAHL):
    writer.write(Probe(i))
    if i % 500 == 0:                     # zwischendurch lesen, wie ein echtes Programm
        zaehler["Best Effort / KeepLast(1)"] += len(r_schnell.take(N=ANZAHL))
        zaehler["Reliable / KeepAll"] += len(r_sicher.take(N=ANZAHL))
writer.wait_for_acks(duration(seconds=5))
dauer = time.monotonic() - start
time.sleep(0.5)
zaehler["Best Effort / KeepLast(1)"] += len(r_schnell.take(N=ANZAHL))
zaehler["Reliable / KeepAll"] += len(r_sicher.take(N=ANZAHL))
print(f"{ANZAHL} Samples in {dauer:.2f} s geschrieben")
for name, n in zaehler.items():
    print(f"{name:27} {n:6} empfangen ({100 * n / ANZAHL:5.1f} %)")
