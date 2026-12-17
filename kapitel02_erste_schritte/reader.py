"""Hallo DDS: liest Nachrichten aus dem Topic "Ankuendigungen"."""
from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from nachricht import Nachricht

teilnehmer = DomainParticipant()
topic = Topic(teilnehmer, "Ankuendigungen", Nachricht)
reader = DataReader(teilnehmer, topic)

print("Warte auf Nachrichten (Strg+C beendet) ...")
try:
    for nachricht in reader.take_iter(timeout=duration(seconds=60)):
        print("Empfangen:", nachricht.text)
except KeyboardInterrupt:
    print("\nBeendet.")
