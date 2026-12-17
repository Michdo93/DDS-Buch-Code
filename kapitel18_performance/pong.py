"""Antwortet auf jedes Ping sofort mit demselben Paket."""
from cyclonedds.core import ReadCondition, SampleState, ViewState, InstanceState, WaitSet
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from messtypen import ZUVERLAESSIG, Paket

t = DomainParticipant()
reader = DataReader(t, Topic(t, "Ping", Paket), qos=ZUVERLAESSIG)
writer = DataWriter(t, Topic(t, "Pong", Paket), qos=ZUVERLAESSIG)
neu = ReadCondition(reader, SampleState.NotRead | ViewState.Any | InstanceState.Any)
warten = WaitSet(t)
warten.attach(neu)
print("Pong bereit", flush=True)
while warten.wait(duration(seconds=30)) > 0:
    for paket in reader.take(N=10):
        writer.write(paket)
