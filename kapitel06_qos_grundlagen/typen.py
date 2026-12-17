"""Datentyp für Kapitel 6."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.types import int32


@dataclass
class Probe(IdlStruct, typename="Probe"):
    nr: int32
    text: str = ""
