"""Ein Writer mit Version 2 des Typs."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from meldung_v2 import Meldung

teilnehmer = DomainParticipant()
writer = DataWriter(teilnehmer, Topic(teilnehmer, "Meldungen", Meldung))
while writer.get_publication_matched_status().current_count == 0:
    time.sleep(0.05)
for m in (Meldung("rauchmelder-flur", "Batterie schwach", prioritaet=2),
          Meldung("tuer-haus", "offen", prioritaet=1)):
    writer.write(m)
    print("V2 schreibt:", m)
    time.sleep(0.3)
writer.wait_for_acks(1_000_000_000)
