"""Datentyp für das erste Beispiel: eine einfache Textnachricht."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct


@dataclass
class Nachricht(IdlStruct, typename="Nachricht"):
    text: str
