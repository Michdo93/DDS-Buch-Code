"""Datentypen und QoS der Kinect-Brücke."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import float32, int32, int64, sequence, uint8, uint16
from cyclonedds.qos import Policy, Qos


@dataclass
class Farbbild(IdlStruct, typename="kinect.Farbbild"):
    nr: int64
    breite: int32
    hoehe: int32
    jpeg: sequence[uint8]            # JPEG statt 900 KiB Rohdaten pro Bild
    zeit_ns: int64


@dataclass
class Tiefenbild(IdlStruct, typename="kinect.Tiefenbild"):
    nr: int64
    breite: int32                    # verkleinert auf 160 x 120
    hoehe: int32
    mm: sequence[uint16]             # Abstand je Pixel in Millimetern, 0 = unbekannt
    zeit_ns: int64


@dataclass
class KinectBefehl(IdlStruct, typename="kinect.Befehl"):
    neigung_grad: float32            # Motor, -30 … 30
    led: str                         # off, green, red, yellow, blink_green


@dataclass
class Anwesenheit(IdlStruct, typename="kinect.Anwesenheit"):
    bereich: str                     # z. B. "spiegel" – der Schlüssel
    key("bereich")
    zone: str                        # nah, mittel, fern, leer
    abstand_m: float32
    zeit_ns: int64


LIVE = Qos(Policy.Reliability.BestEffort, Policy.History.KeepLast(1))
ZUSTAND = Qos(Policy.Reliability.Reliable(1_000_000_000), Policy.History.KeepLast(1),
              Policy.Durability.TransientLocal)
