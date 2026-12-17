"""WaitSet: blockierend auf mehrere Bedingungen warten – auch auf ein Stoppsignal."""
import threading

from cyclonedds.core import (GuardCondition, InstanceState, ReadCondition,
                             SampleState, ViewState, WaitSet)
from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from zaehler import Zahl

teilnehmer = DomainParticipant()
reader = DataReader(teilnehmer, Topic(teilnehmer, "Zaehler", Zahl))
daten = ReadCondition(reader, SampleState.Any | ViewState.Any | InstanceState.Any)
stopp = GuardCondition(teilnehmer)

waitset = WaitSet(teilnehmer)
waitset.attach(daten)
waitset.attach(stopp)
threading.Timer(2.0, lambda: stopp.set(True)).start()   # nach 2 s anhalten

while True:
    waitset.wait(duration(seconds=10))
    if stopp.read():
        print("Stoppsignal – Ende.")
        break
    for z in reader.take(N=10, condition=daten):
        print("Wert", z.wert)
