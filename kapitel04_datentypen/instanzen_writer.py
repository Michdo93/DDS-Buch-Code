"""Drei Sensoren, eine Instanz je Key – mit Aktualisieren und Entfernen."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from haustypen import Messwert, Ort, Raum

teilnehmer = DomainParticipant()
writer = DataWriter(teilnehmer, Topic(teilnehmer, "Messwerte", Messwert))
while writer.get_publication_matched_status().current_count == 0:
    time.sleep(0.05)

sensoren = {"kueche-1": Ort(Raum.KUECHE, 0), "bad-1": Ort(Raum.BAD, 1),
            "wohnen-1": Ort(Raum.WOHNZIMMER, 0)}
for runde in range(2):
    for sensor_id, ort in sensoren.items():
        writer.write(Messwert(sensor_id=sensor_id, ort=ort,
                              temperatur=20.0 + runde + ort.etage))
    time.sleep(0.3)

# Der Badsensor wird abgebaut: Instanz entfernen (dispose)
writer.dispose(Messwert(sensor_id="bad-1", ort=sensoren["bad-1"], temperatur=0.0))
writer.wait_for_acks(1_000_000_000)
time.sleep(3.0)      # weiterleben: beim Beenden entfernt DDS alle Instanzen des Writers
