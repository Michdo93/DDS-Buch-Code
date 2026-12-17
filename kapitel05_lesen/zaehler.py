"""Datentyp und Writer für Kapitel 5: zählt im Takt von 0,2 s hoch."""
import sys
import time
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.types import int32


@dataclass
class Zahl(IdlStruct, typename="Zahl"):
    wert: int32


if __name__ == "__main__":
    from cyclonedds.domain import DomainParticipant
    from cyclonedds.pub import DataWriter
    from cyclonedds.topic import Topic

    anzahl = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    teilnehmer = DomainParticipant()
    writer = DataWriter(teilnehmer, Topic(teilnehmer, "Zaehler", Zahl))
    while writer.get_publication_matched_status().current_count == 0:
        time.sleep(0.05)
    for i in range(1, anzahl + 1):
        writer.write(Zahl(i))
        time.sleep(0.2)
    writer.wait_for_acks(1_000_000_000)
