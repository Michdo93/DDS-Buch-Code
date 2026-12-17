"""Version 1 des Typs Meldung – so wurde er zuerst ausgeliefert."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import appendable


@dataclass
@appendable                       # darf später am Ende wachsen
class Meldung(IdlStruct, typename="Meldung"):
    geraet: str
    text: str
