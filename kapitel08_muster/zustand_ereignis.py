"""Zustand oder Ereignis? Ein später Teilnehmer sieht Zustände, aber keine Ereignisse."""
import time
from dataclasses import dataclass

from cyclonedds.domain import DomainParticipant
from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration


@dataclass
class Licht(IdlStruct, typename="Licht"):      # Zustand: je Lampe der letzte Wert
    lampe: str
    key("lampe")
    an: bool


@dataclass
class Tastendruck(IdlStruct, typename="Tastendruck"):   # Ereignis: passiert einmal
    taster: str


ZUSTAND = Qos(Policy.Reliability.Reliable(duration(seconds=1)),
              Policy.Durability.TransientLocal, Policy.History.KeepLast(1))
EREIGNIS = Qos(Policy.Reliability.Reliable(duration(seconds=1)),
               Policy.Durability.Volatile, Policy.History.KeepAll)

haus = DomainParticipant()
licht = DataWriter(haus, Topic(haus, "Licht", Licht, qos=ZUSTAND), qos=ZUSTAND)
taste = DataWriter(haus, Topic(haus, "Taster", Tastendruck, qos=EREIGNIS), qos=EREIGNIS)
for lampe, an in [("flur", True), ("kueche", True), ("flur", False), ("bad", True)]:
    taste.write(Tastendruck(f"taster-{lampe}"))
    licht.write(Licht(lampe, an))

time.sleep(0.5)
print("Eine Anzeige startet erst jetzt ...")
app = DomainParticipant()
zustaende = DataReader(app, Topic(app, "Licht", Licht, qos=ZUSTAND), qos=ZUSTAND)
ereignisse = DataReader(app, Topic(app, "Taster", Tastendruck, qos=EREIGNIS),
                        qos=EREIGNIS)
time.sleep(1.0)
print("Zustände:  ", sorted((l.lampe, l.an) for l in zustaende.take(N=10)))
print("Ereignisse:", [e.taster for e in ereignisse.take(N=10)])
