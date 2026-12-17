"""Ein Leser mit Version 1 empfängt Meldungen eines Writers mit Version 2."""
import sys

from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from meldung_v1 import Meldung

teilnehmer = DomainParticipant()
reader = DataReader(teilnehmer, Topic(teilnehmer, "Meldungen", Meldung))
sekunden = int(sys.argv[1]) if len(sys.argv) > 1 else 30
for m in reader.take_iter(timeout=duration(seconds=sekunden)):
    print("V1 liest:", m)
