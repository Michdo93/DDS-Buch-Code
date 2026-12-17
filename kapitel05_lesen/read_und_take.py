"""read lässt Samples im Reader, take entnimmt sie – mit und ohne Bedingung."""
import time

from cyclonedds.core import InstanceState, ReadCondition, SampleState, ViewState
from cyclonedds.domain import DomainParticipant
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from zaehler import Zahl

teilnehmer = DomainParticipant()
qos = Qos(Policy.History.KeepLast(10))      # bis zu 10 Samples aufheben
reader = DataReader(teilnehmer, Topic(teilnehmer, "Zaehler", Zahl), qos=qos)
ungelesen = ReadCondition(reader, SampleState.NotRead | ViewState.Any | InstanceState.Any)

time.sleep(1.0)
print("read:            ", [z.wert for z in reader.read(N=10)])
print("read nochmal:    ", [z.wert for z in reader.read(N=10)])
time.sleep(0.7)
print("nur ungelesene:  ", [z.wert for z in reader.read(N=10, condition=ungelesen)])
print("take:            ", [z.wert for z in reader.take(N=10)])
print("take nochmal:    ", [z.wert for z in reader.take(N=10)])
