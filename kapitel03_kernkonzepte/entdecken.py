"""Wer ist im Netz? Die eingebauten Topics der Discovery auslesen."""
import time

from cyclonedds.builtin import (BuiltinDataReader, BuiltinTopicDcpsParticipant,
                                BuiltinTopicDcpsPublication,
                                BuiltinTopicDcpsSubscription)
from cyclonedds.domain import DomainParticipant

teilnehmer = DomainParticipant()
teilnehmer_reader = BuiltinDataReader(teilnehmer, BuiltinTopicDcpsParticipant)
pub_reader = BuiltinDataReader(teilnehmer, BuiltinTopicDcpsPublication)
sub_reader = BuiltinDataReader(teilnehmer, BuiltinTopicDcpsSubscription)

time.sleep(2.0)                                     # Discovery laufen lassen
eigene = str(teilnehmer.guid)
print("Teilnehmer:")
for p in teilnehmer_reader.take(N=100):
    print("  ", p.key, "(ich)" if str(p.key) == eigene else "")
print("Writer:")
for w in pub_reader.take(N=100):
    if not w.topic_name.startswith("DCPS"):
        print(f"   {w.topic_name:16} Typ {w.type_name}")
print("Reader:")
for r in sub_reader.take(N=100):
    if not r.topic_name.startswith("DCPS"):
        print(f"   {r.topic_name:16} Typ {r.type_name}")
