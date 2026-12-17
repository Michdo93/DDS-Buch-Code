"""Typen für die Pipeline: Aufgabe und Ergebnis."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import int32, int64

from cyclonedds.qos import Policy, Qos
from cyclonedds.util import duration


@dataclass
class Aufgabe(IdlStruct, typename="Aufgabe"):
    nr: int32
    key("nr")
    von: int64
    bis: int64


@dataclass
class Ergebnis(IdlStruct, typename="Ergebnis"):
    nr: int32
    key("nr")
    worker: str
    primzahlen: int32


QOS = Qos(Policy.Reliability.Reliable(duration(seconds=1)), Policy.History.KeepAll,
          Policy.Durability.TransientLocal)   # auch spät gestartete Worker bekommen Arbeit
