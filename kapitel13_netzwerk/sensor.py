"""Ein Sensor schreibt fünf Messwerte – erst, nachdem ein Leser da ist."""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from temperatur import Temperatur

name = sys.argv[1] if len(sys.argv) > 1 else "wohnzimmer"
teilnehmer = DomainParticipant()
topic = Topic(teilnehmer, "Temperaturen", Temperatur)
writer = DataWriter(teilnehmer, topic)

# Statt einer festen Pause: warten, bis mindestens ein Reader gefunden ist
start = time.monotonic()
while writer.get_publication_matched_status().current_count == 0:
    time.sleep(0.05)
print(f"Reader gefunden nach {time.monotonic() - start:.2f} s")

for i in range(5):
    probe = Temperatur(sensor=name, wert=21.0 + i * 0.25, zaehler=i)
    writer.write(probe)
    print("geschrieben:", probe)
    time.sleep(0.5)
writer.wait_for_acks(1_000_000_000)   # max. 1 s, bis alle Reader bestätigt haben
