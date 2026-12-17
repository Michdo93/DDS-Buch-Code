"""Schreibt fünf Zustände und hält sie für später kommende Reader bereit."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe

qos = Qos(Policy.Reliability.Reliable(max_blocking_time=duration(seconds=1)),
          Policy.Durability.TransientLocal,      # aufheben für späte Reader
          Policy.History.KeepLast(5),
          # Wie viele Samples für späte Reader bereitstehen, legt in
          # Cyclone DDS diese Policy fest – Standard ist nur eins.
          Policy.DurabilityService(cleanup_delay=0,
                                   history=Policy.History.KeepLast(5),
                                   max_samples=-1, max_instances=-1,
                                   max_samples_per_instance=-1))
teilnehmer = DomainParticipant()
writer = DataWriter(teilnehmer, Topic(teilnehmer, "Zustand", Probe, qos=qos), qos=qos)
for i in range(1, 8):
    writer.write(Probe(i, f"Zustand {i}"))
print("7 Zustände geschrieben, die letzten 5 bleiben abrufbar.")
time.sleep(8)
