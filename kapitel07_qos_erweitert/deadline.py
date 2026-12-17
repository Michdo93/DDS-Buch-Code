"""Deadline: Der Reader erwartet alle 500 ms einen Wert – und meldet, wenn er ausbleibt."""
import time

from cyclonedds.core import Listener
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe


class Aufpasser(Listener):
    def on_requested_deadline_missed(self, reader, status):
        print(f"  !! Deadline verpasst (insgesamt {status.total_count})")


qos = Qos(Policy.Deadline(duration(milliseconds=500)))
a, b = DomainParticipant(), DomainParticipant()
writer = DataWriter(a, Topic(a, "Puls", Probe), qos=qos)
reader = DataReader(b, Topic(b, "Puls", Probe), qos=qos, listener=Aufpasser())
time.sleep(0.5)
for i, pause in enumerate([0.3, 0.3, 0.3, 1.3, 0.3]):
    writer.write(Probe(i))
    print(f"Wert {i} geschrieben, nächste Pause {pause} s")
    time.sleep(pause)
