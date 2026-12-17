"""Ein Sensor in Python – mit dem Typ, den idlc aus temperatur.idl erzeugt hat."""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from haus import Temperatur          # erzeugt mit: idlc -l py temperatur.idl

name = sys.argv[1] if len(sys.argv) > 1 else "dachboden"
teilnehmer = DomainParticipant()
writer = DataWriter(teilnehmer, Topic(teilnehmer, "Temperaturen", Temperatur))
while writer.get_publication_matched_status().current_count == 0:
    time.sleep(0.05)
for i in range(5):
    writer.write(Temperatur(sensor=name, wert=25.0 + i * 0.5, zaehler=i))
    print(f"geschrieben: {name} {25.0 + i * 0.5:.2f} (Nr. {i})")
    time.sleep(0.5)
writer.wait_for_acks(1_000_000_000)
