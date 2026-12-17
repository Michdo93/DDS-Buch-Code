"""Liest je Instanz nur den neuesten Wert und erkennt entfernte Sensoren."""
import time

from cyclonedds.core import InstanceState
from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from haustypen import Messwert

ZUSTAND = {InstanceState.Alive: "lebt",
           InstanceState.NotAliveDisposed: "entfernt",
           InstanceState.NotAliveNoWriters: "ohne Writer"}

teilnehmer = DomainParticipant()
reader = DataReader(teilnehmer, Topic(teilnehmer, "Messwerte", Messwert))
time.sleep(2.0)                         # Writer schreiben lassen

for probe in reader.read(N=100):        # read: Samples bleiben im Reader
    info = probe.sample_info
    if not info.valid_data:             # nur Statusmeldung, keine Daten
        print(f"{probe.sensor_id:9} -> Instanz entfernt")
    else:
        zustand = ZUSTAND[info.instance_state]
        print(f"{probe.sensor_id:9} {probe.ort.raum.name:11} "
              f"{probe.temperatur:4.1f} °C  {zustand}")
