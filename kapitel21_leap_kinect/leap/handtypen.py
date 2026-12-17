"""Datentypen und QoS der Leap-Motion-Brücke."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import array, float32, int32, int64
from cyclonedds.qos import Policy, Qos


@dataclass
class Hand(IdlStruct, typename="leap.Hand"):
    seite: str                       # "links" oder "rechts" – der Schlüssel
    key("seite")
    bild_nr: int64
    position: array[float32, 3]      # Handfläche in mm, relativ zum Gerät
    geschwindigkeit: array[float32, 3]
    pinch: float32                   # 0 … 1: Daumen und Zeigefinger zusammen
    grab: float32                    # 0 … 1: Faust
    finger_gestreckt: int32
    zeit_ns: int64                   # Sendezeit für die Latenzmessung


@dataclass
class Geste(IdlStruct, typename="leap.Geste"):
    art: str                         # pinch, grab, wischen
    seite: str
    richtung: str
    zeit_ns: int64


@dataclass
class LeapStatus(IdlStruct, typename="leap.Status"):
    verbunden: bool
    geraet: str
    modus: str


# Handdaten: nur der neueste Wert zählt, verlorene Bilder werden nicht nachgesendet
LIVE = Qos(Policy.Reliability.BestEffort, Policy.History.KeepLast(1))
# Gesten sind seltene Ereignisse: keines darf verloren gehen
EREIGNIS = Qos(Policy.Reliability.Reliable(1_000_000_000), Policy.History.KeepLast(20))
# Status bekommt auch, wer später dazukommt
ZUSTAND = Qos(Policy.Reliability.Reliable(1_000_000_000), Policy.History.KeepLast(1),
              Policy.Durability.TransientLocal)
