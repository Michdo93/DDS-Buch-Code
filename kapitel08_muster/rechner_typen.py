"""Typen für Anfrage und Antwort: zwei Topics, verbunden über eine Anfrage-ID."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import key
from cyclonedds.idl.types import float64, int64


@dataclass
class Anfrage(IdlStruct, typename="Anfrage"):
    client: str
    key("client")
    nummer: int64
    a: float64
    b: float64
    op: str


@dataclass
class Antwort(IdlStruct, typename="Antwort"):
    client: str
    key("client")
    nummer: int64
    ergebnis: float64
    fehler: str = ""
