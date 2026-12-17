"""Filtern und Abfragen: Instanzen, neue Instanzen und Bedingungen auf den Inhalt."""
import time

from cyclonedds.core import (InstanceState, QueryCondition, ReadCondition,
                             SampleState, ViewState)
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic

from raumklima import MESSUNGEN, Raumklima

ALLE = SampleState.Any | ViewState.Any | InstanceState.Any
a, b = DomainParticipant(), DomainParticipant()
writer = DataWriter(a, Topic(a, "Raumklima", Raumklima))
reader = DataReader(b, Topic(b, "Raumklima", Raumklima),
                    qos=Qos(Policy.History.KeepLast(1)))    # je Raum der neueste Wert
neue_raeume = ReadCondition(reader, SampleState.Any | ViewState.New | InstanceState.Any)
zu_warm = QueryCondition(reader, ALLE, lambda k: k.temperatur > 25.0)
schlechte_luft = QueryCondition(reader, ALLE, lambda k: k.co2 >= 1000)
time.sleep(0.5)

for raum, temperatur, co2 in MESSUNGEN[:4]:
    writer.write(Raumklima(raum, temperatur, co2))
time.sleep(0.3)
print("neue Räume:     ", sorted(k.raum for k in reader.read(N=20, condition=neue_raeume)))
for raum, temperatur, co2 in MESSUNGEN[4:]:
    writer.write(Raumklima(raum, temperatur, co2))
time.sleep(0.3)
print("neue Räume:     ", sorted(k.raum for k in reader.read(N=20, condition=neue_raeume)))
print("zu warm (>25°C):", sorted(k.raum for k in reader.read(N=20, condition=zu_warm)))
print("CO₂ ≥ 1000 ppm: ",
      sorted(k.raum for k in reader.read(N=20, condition=schlechte_luft)))

# Eine bestimmte Instanz gezielt lesen
handle = reader.lookup_instance(Raumklima("kueche", 0.0, 0))
kueche = reader.read(N=1, instance_handle=handle)[0]
print(f"Küche gezielt:   {kueche.temperatur} °C, {kueche.co2} ppm")
print("alle Räume:     ", len(reader.read(N=20)), "Instanzen")
