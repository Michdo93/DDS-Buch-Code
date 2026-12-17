"""Liveliness: Ein Writer muss sich regelmäßig melden, sonst gilt er als tot."""
import time

from cyclonedds.core import Listener
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe


class Lebenszeichen(Listener):
    def on_liveliness_changed(self, reader, status):
        print(f"  Writer lebendig: {status.alive_count}, nicht lebendig: "
              f"{status.not_alive_count}")


qos = Qos(Policy.Liveliness.ManualByTopic(lease_duration=duration(seconds=1)))
a, b = DomainParticipant(), DomainParticipant()
writer = DataWriter(a, Topic(a, "Herz", Probe), qos=qos)
reader = DataReader(b, Topic(b, "Herz", Probe), qos=qos, listener=Lebenszeichen())
time.sleep(0.5)
for i in range(3):
    writer.write(Probe(i))            # jedes write zählt als Lebenszeichen
    print(f"Wert {i} geschrieben")
    time.sleep(0.5)
print("Writer hängt jetzt 2 s ...")
time.sleep(2.0)
writer.write(Probe(99))
print("Wert 99 geschrieben")
time.sleep(0.5)
