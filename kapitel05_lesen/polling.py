"""Polling: in einer Schleife nachsehen, ob etwas da ist."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from zaehler import Zahl

teilnehmer = DomainParticipant()
reader = DataReader(teilnehmer, Topic(teilnehmer, "Zaehler", Zahl))
start, leer = time.monotonic(), 0
while time.monotonic() - start < 3.0:
    proben = reader.take(N=10)
    if not proben:
        leer += 1                  # umsonst nachgesehen
    for z in proben:
        print(f"{time.monotonic() - start:4.2f} s  Wert {z.wert}")
    time.sleep(0.05)
print(f"{leer} von {int(3.0 / 0.05)} Durchläufen waren leer")
