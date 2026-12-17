"""Verteiler: schreibt 12 Aufgaben (Primzahlen in Zahlenbereichen zählen)."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from pipeline_typen import QOS, Aufgabe

t = DomainParticipant()
writer = DataWriter(t, Topic(t, "Aufgaben", Aufgabe, qos=QOS), qos=QOS)
for nr in range(12):
    writer.write(Aufgabe(nr, nr * 50_000, (nr + 1) * 50_000))
print("12 Aufgaben verteilt.")
time.sleep(30)                     # Aufgaben für späte Worker bereithalten
