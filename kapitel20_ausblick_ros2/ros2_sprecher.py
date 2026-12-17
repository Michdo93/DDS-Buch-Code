"""Spricht wie der ROS-2-Knoten 'talker': schreibt auf das ROS-Topic /chatter."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.topic import Topic

from ros2_typen import String_

# ROS 2 nutzt standardmäßig Reliable, Volatile und KeepLast(10)
QOS = Qos(Policy.Reliability.Reliable(100_000_000), Policy.History.KeepLast(10),
          Policy.Durability.Volatile)

t = DomainParticipant()
writer = DataWriter(t, Topic(t, "rt/chatter", String_), qos=QOS)
for i in range(1, 6):
    writer.write(String_(data=f"Hallo aus reinem DDS: {i}"))
    print(f"gesendet: Hallo aus reinem DDS: {i}", flush=True)
    time.sleep(1.0)
