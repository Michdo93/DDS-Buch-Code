"""Hört wie der ROS-2-Knoten 'listener' auf /chatter – ganz ohne ROS 2."""
from cyclonedds.domain import DomainParticipant
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from ros2_typen import String_

QOS = Qos(Policy.Reliability.Reliable(100_000_000), Policy.History.KeepLast(10),
          Policy.Durability.Volatile)

t = DomainParticipant()
reader = DataReader(t, Topic(t, "rt/chatter", String_), qos=QOS)
for nachricht in reader.take_iter(timeout=duration(seconds=15)):
    print("empfangen:", nachricht.data, flush=True)
