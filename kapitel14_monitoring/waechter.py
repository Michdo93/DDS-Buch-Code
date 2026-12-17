"""Überwacht eine Domain: wer kommt, wer geht, welche Topics hängen in der Luft?"""
import sys
import time

from cyclonedds.builtin import (BuiltinDataReader, BuiltinTopicDcpsParticipant,
                                BuiltinTopicDcpsPublication,
                                BuiltinTopicDcpsSubscription)
from cyclonedds.core import InstanceState, ReadCondition, SampleState, ViewState
from cyclonedds.domain import DomainParticipant
from cyclonedds.qos import Policy

laufzeit = float(sys.argv[1]) if len(sys.argv) > 1 else 3600
ich = DomainParticipant()
reader = {
    "Teilnehmer": BuiltinDataReader(ich, BuiltinTopicDcpsParticipant),
    "Writer": BuiltinDataReader(ich, BuiltinTopicDcpsPublication),
    "Reader": BuiltinDataReader(ich, BuiltinTopicDcpsSubscription),
}
bekannt = {art: {} for art in reader}         # GUID -> Beschreibung
start = time.monotonic()


def zeit():
    return f"[{time.monotonic() - start:5.1f} s]"


def beschreibung(art, probe):
    if art == "Teilnehmer":
        if probe.qos and Policy.EntityName in probe.qos:
            return probe.qos[Policy.EntityName].name
        return str(probe.key)[:8]
    return probe.topic_name


def pruefen():
    for art, r in reader.items():
        alle = ReadCondition(r, SampleState.Any | ViewState.Any | InstanceState.Any)
        for probe in r.take(N=100, condition=alle):
            guid = str(probe.key)
            if guid.startswith(str(ich.guid)[:26]):
                continue                        # die eigenen Einträge überspringen
            lebt = probe.sample_info.instance_state == InstanceState.Alive
            if lebt and art != "Teilnehmer" and probe.topic_name.startswith("DCPS"):
                continue                        # interne Topics der Discovery
            if lebt and guid not in bekannt[art]:
                bekannt[art][guid] = beschreibung(art, probe)
                print(f"{zeit()} + {art:10} {bekannt[art][guid]}")
            elif not lebt and guid in bekannt[art]:
                print(f"{zeit()} - {art:10} {bekannt[art].pop(guid)}")


def bilanz():
    writer = list(bekannt["Writer"].values())
    leser = list(bekannt["Reader"].values())
    print(f"{zeit()} Bilanz: {len(bekannt['Teilnehmer'])} Teilnehmer")
    for topic in sorted(set(writer) | set(leser)):
        w, r = writer.count(topic), leser.count(topic)
        warnung = "  <- niemand hört zu" if r == 0 else (
            "  <- niemand schreibt" if w == 0 else "")
        print(f"         {topic:14} {w} Writer, {r} Reader{warnung}")


naechste_bilanz = 5.0
while time.monotonic() - start < laufzeit:
    pruefen()
    if time.monotonic() - start >= naechste_bilanz:
        bilanz()
        naechste_bilanz += 5.0
    time.sleep(0.2)
