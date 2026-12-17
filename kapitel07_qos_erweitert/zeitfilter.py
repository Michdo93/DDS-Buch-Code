"""TimeBasedFilter: Der Reader will höchstens einen Wert pro Sekunde sehen."""
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe

a, b, c = DomainParticipant(), DomainParticipant(), DomainParticipant()
writer = DataWriter(a, Topic(a, "Strom", Probe))
alles = DataReader(b, Topic(b, "Strom", Probe), qos=Qos(Policy.History.KeepAll))
gefiltert = DataReader(c, Topic(c, "Strom", Probe),
                       qos=Qos(Policy.History.KeepAll,
                               Policy.TimeBasedFilter(duration(seconds=1))))
time.sleep(0.5)
for i in range(30):                  # 3 s lang zehn Werte pro Sekunde
    writer.write(Probe(i))
    time.sleep(0.1)
time.sleep(0.3)
print("ohne Filter:", len(alles.take(N=100)), "Werte")
print("mit Filter: ", [p.nr for p in gefiltert.take(N=100)])
