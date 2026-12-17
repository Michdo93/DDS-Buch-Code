"""Prüft die Installation: Python, Paketversion, erster Teilnehmer."""
import platform
from importlib.metadata import version

from cyclonedds.domain import DomainParticipant

print("Python       ", platform.python_version())
print("cyclonedds   ", version("cyclonedds"))
teilnehmer = DomainParticipant(0)
print("Teilnehmer   ", teilnehmer.guid)
