"""Typen und QoS für Bild und Ton."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import int16, int32, int64, sequence, uint8
from cyclonedds.qos import Policy, Qos


@dataclass
class Bild(IdlStruct, typename="Bild"):
    quelle: str
    key("quelle")
    nr: int32
    zeit_ns: int64              # Aufnahmezeit, für die Latenzmessung
    breite: int32
    hoehe: int32
    jpeg: sequence[uint8]       # komprimiertes Bild


@dataclass
class Tonblock(IdlStruct, typename="Tonblock"):
    quelle: str
    key("quelle")
    nr: int32
    abtastrate: int32
    werte: sequence[int16]      # 16-Bit-PCM, mono


# Medien: lieber den neuesten Rahmen als einen verspäteten alten
LIVE = Qos(Policy.Reliability.BestEffort, Policy.History.KeepLast(1))
# Ton: Lücken hört man – zuverlässig, aber nur ein kurzer Puffer
TON = Qos(Policy.Reliability.Reliable(max_blocking_time=0), Policy.History.KeepLast(8))


@dataclass
class Steuerung(IdlStruct, typename="KameraSteuerung"):
    quelle: str
    key("quelle")
    fps: float
    qualitaet: int32
    pause: bool


# Steuerbefehle: zuverlässig, und eine später gestartete Kamera bekommt den letzten
STEUERUNG = Qos(Policy.Reliability.Reliable(max_blocking_time=1_000_000_000),
                Policy.Durability.TransientLocal, Policy.History.KeepLast(1))
