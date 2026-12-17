"""Datentyp für Kapitel 12."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import float32, int32


@dataclass
class Wert(IdlStruct, typename="Wert"):
    quelle: str
    key("quelle")
    nr: int32
    wert: float32
