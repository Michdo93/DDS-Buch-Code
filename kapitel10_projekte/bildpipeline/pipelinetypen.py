"""Typen und QoS der Bildverarbeitungs-Pipeline."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import int32, int64, sequence, uint8
from cyclonedds.qos import Policy, Qos
from cyclonedds.util import duration


@dataclass
class Rohbild(IdlStruct, typename="Rohbild"):
    nr: int32
    key("nr")
    zeit_ns: int64
    jpeg: sequence[uint8]


@dataclass
class Auswertung(IdlStruct, typename="Auswertung"):
    nr: int32
    key("nr")
    zeit_ns: int64
    worker: str
    kantenpixel: int32


# Jede Aufgabe muss ankommen – Bilder werden hier nicht verworfen
AUFGABEN = Qos(Policy.Reliability.Reliable(duration(seconds=10)), Policy.History.KeepAll)
