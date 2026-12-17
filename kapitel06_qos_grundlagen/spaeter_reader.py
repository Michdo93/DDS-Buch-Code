"""Startet nach dem Writer: Mit TransientLocal kommen die alten Werte nach."""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe

art = sys.argv[1] if len(sys.argv) > 1 else "transient"
haltbarkeit = (Policy.Durability.TransientLocal if art == "transient"
               else Policy.Durability.Volatile)
qos = Qos(Policy.Reliability.Reliable(max_blocking_time=duration(seconds=1)),
          haltbarkeit, Policy.History.KeepLast(5))
teilnehmer = DomainParticipant()
reader = DataReader(teilnehmer, Topic(teilnehmer, "Zustand", Probe, qos=qos), qos=qos)
time.sleep(1.5)
print(f"{art:9}:", [p.nr for p in reader.take(N=10)])
