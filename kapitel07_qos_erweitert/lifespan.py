"""Lifespan: Ein Wert verfällt nach 1 s – wer zu spät liest, bekommt ihn nicht mehr."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe

a, b = DomainParticipant(), DomainParticipant()
writer = DataWriter(a, Topic(a, "Angebot", Probe),
                    qos=Qos(Policy.Lifespan(duration(seconds=1))))
reader = DataReader(b, Topic(b, "Angebot", Probe),
                    qos=Qos(Policy.Reliability.Reliable(duration(seconds=1)),
                            Policy.History.KeepAll))
time.sleep(0.5)
writer.write(Probe(1, "Parkplatz frei"))
time.sleep(0.4)
print("nach 0,4 s:", [p.text for p in reader.read(N=5)])
time.sleep(1.0)
print("nach 1,4 s:", [p.text for p in reader.read(N=5)])
