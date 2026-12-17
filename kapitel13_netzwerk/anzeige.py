"""Eine Anzeige liest alle Temperaturen, egal von welchem Sensor."""
import sys

from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from temperatur import Temperatur

sekunden = int(sys.argv[1]) if len(sys.argv) > 1 else 30
teilnehmer = DomainParticipant()
topic = Topic(teilnehmer, "Temperaturen", Temperatur)
reader = DataReader(teilnehmer, topic)

for probe in reader.take_iter(timeout=duration(seconds=sekunden)):
    print(f"{probe.sensor:12} {probe.wert:5.2f} °C  (Nr. {probe.zaehler})")
