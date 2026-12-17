"""Hallo DDS: schreibt eine Nachricht in das Topic "Ankuendigungen"."""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from nachricht import Nachricht

name = sys.argv[1] if len(sys.argv) > 1 else input("Wie heißt du? ")

teilnehmer = DomainParticipant()                       # Domain 0
topic = Topic(teilnehmer, "Ankuendigungen", Nachricht)
writer = DataWriter(teilnehmer, topic)

time.sleep(1.0)          # Discovery: Reader und Writer müssen sich erst finden
writer.write(Nachricht(text=f"{name} hat seine erste DDS-Anwendung gestartet!"))
print("Nachricht gesendet.")
time.sleep(0.5)          # Zeit lassen, bis die Nachricht hinaus ist
