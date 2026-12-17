"""Gemeinsamer Datentyp für Kapitel 3: ein Temperaturmesswert."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct


@dataclass
class Temperatur(IdlStruct, typename="Temperatur"):
    sensor: str
    wert: float
    zaehler: int
