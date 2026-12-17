"""Domains trennen: Ein Writer in Domain 0 erreicht keinen Reader in Domain 1."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from temperatur import Temperatur


def leser(domain):
    t = DomainParticipant(domain)
    return DataReader(t, Topic(t, "Temperaturen", Temperatur))


schreiber_teilnehmer = DomainParticipant(0)
writer = DataWriter(schreiber_teilnehmer,
                    Topic(schreiber_teilnehmer, "Temperaturen", Temperatur))
leser0, leser1 = leser(0), leser(1)
time.sleep(1.0)
writer.write(Temperatur(sensor="keller", wert=14.5, zaehler=1))
time.sleep(0.5)
print("Domain 0 liest:", [p.wert for p in leser0.take()])
print("Domain 1 liest:", [p.wert for p in leser1.take()])
