"""Datentypen für Kapitel 4: Enum, Key, Sequenz, Optional, verschachtelte Struktur."""
from dataclasses import dataclass, field
from enum import auto
from typing import Optional

from cyclonedds.idl import IdlEnum, IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import float32, int32, sequence, uint8


class Raum(IdlEnum, typename="Raum"):
    KUECHE = auto()
    BAD = auto()
    WOHNZIMMER = auto()


@dataclass
class Ort(IdlStruct, typename="Ort"):
    raum: Raum
    etage: int32


@dataclass
class Messwert(IdlStruct, typename="Messwert"):
    sensor_id: str                       # Key: eine Instanz je Sensor
    key("sensor_id")
    ort: Ort
    temperatur: float32
    feuchte: Optional[float32] = None    # nicht jeder Sensor misst Feuchte
    verlauf: sequence[float32] = field(default_factory=list)
    batterie: uint8 = 100
