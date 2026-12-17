"""Zählt, wie viele Pakete und Bytes pro Sekunde ankommen."""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from messtypen import STROM, Paket

sekunden = float(sys.argv[1]) if len(sys.argv) > 1 else 5
t = DomainParticipant()
reader = DataReader(t, Topic(t, "Strom", Paket), qos=STROM)
print("Empfänger bereit", flush=True)
pakete = bytes_gesamt = 0
start = None
while start is None or time.monotonic() - start < sekunden:
    for paket in reader.take(N=1000):
        if start is None:
            start = time.monotonic()
        pakete += 1
        bytes_gesamt += len(paket.nutzlast)
    time.sleep(0.001)
dauer = time.monotonic() - start
print(f"{pakete / dauer:10.0f} Pakete/s  {bytes_gesamt / dauer / 2**20:8.1f} MiB/s",
      flush=True)
