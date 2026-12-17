"""Schreibt so schnell wie möglich Pakete einer festen Größe."""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from messtypen import STROM, Paket

groesse = int(sys.argv[1]) if len(sys.argv) > 1 else 1024
sekunden = float(sys.argv[2]) if len(sys.argv) > 2 else 6
t = DomainParticipant()
writer = DataWriter(t, Topic(t, "Strom", Paket), qos=STROM)
while writer.get_publication_matched_status().current_count == 0:
    time.sleep(0.05)
nutzlast = bytes(groesse)
start, nr = time.monotonic(), 0
while time.monotonic() - start < sekunden:
    writer.write(Paket(nr, 0, nutzlast))
    nr += 1
print(f"{groesse:>8} B: {nr / sekunden:10.0f} Pakete/s geschrieben", flush=True)
