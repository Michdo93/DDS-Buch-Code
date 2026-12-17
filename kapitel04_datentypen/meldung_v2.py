"""Version 2: ein neues Feld am Ende – alte Programme laufen weiter."""
from dataclasses import dataclass

from cyclonedds.idl import IdlStruct
from cyclonedds.idl.annotations import appendable
from cyclonedds.idl.types import int32


@dataclass
@appendable
class Meldung(IdlStruct, typename="Meldung"):
    geraet: str
    text: str
    prioritaet: int32 = 0
