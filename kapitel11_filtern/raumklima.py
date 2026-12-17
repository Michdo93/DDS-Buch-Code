"""Datentyp und Testdaten für Kapitel 11: Raumklima je Raum (Key)."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import float32, int32


@dataclass
class Raumklima(IdlStruct, typename="Raumklima"):
    raum: str
    key("raum")
    temperatur: float32
    co2: int32


MESSUNGEN = [("kueche", 22.5, 650), ("bad", 24.0, 1400), ("wohnen", 21.0, 900),
             ("kind", 26.5, 1800), ("kueche", 23.0, 700), ("buero", 25.5, 1100)]
