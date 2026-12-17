"""Datentyp und QoS für den DDS-Teil des Vergleichs."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.types import sequence, uint8
from cyclonedds.qos import Policy, Qos


@dataclass
class Paket(IdlStruct, typename="Paket"):
    nutzlast: sequence[uint8]


# Zuverlässig wie TCP (ZeroMQ) und MQTT QoS 1
QOS = Qos(Policy.Reliability.Reliable(1_000_000_000), Policy.History.KeepLast(1))
