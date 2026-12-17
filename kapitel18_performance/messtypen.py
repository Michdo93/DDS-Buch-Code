"""Datentyp und QoS für die Messungen."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.types import int64, sequence, uint8
from cyclonedds.qos import Policy, Qos


@dataclass
class Paket(IdlStruct, typename="Paket"):
    nr: int64
    gesendet_ns: int64
    nutzlast: sequence[uint8]


ZUVERLAESSIG = Qos(Policy.Reliability.Reliable(1_000_000_000),
                   Policy.History.KeepLast(1))
STROM = Qos(Policy.Reliability.Reliable(1_000_000_000), Policy.History.KeepAll)
