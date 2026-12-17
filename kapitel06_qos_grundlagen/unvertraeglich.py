"""Requested vs. Offered: Der Reader verlangt mehr, als der Writer bietet."""
import time

from cyclonedds.core import Listener
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Probe


class Warnung(Listener):
    def on_requested_incompatible_qos(self, reader, status):
        print(f"Reader: unverträgliche QoS (Policy-ID {status.last_policy_id}),"
              f" {status.total_count} Writer betroffen")

    def on_offered_incompatible_qos(self, writer, status):
        print(f"Writer: unverträgliche QoS (Policy-ID {status.last_policy_id})")


a, b = DomainParticipant(), DomainParticipant()
writer = DataWriter(a, Topic(a, "Streit", Probe),
                    qos=Qos(Policy.Reliability.BestEffort), listener=Warnung())
reader = DataReader(b, Topic(b, "Streit", Probe),
                    qos=Qos(Policy.Reliability.Reliable(duration(seconds=1))),
                    listener=Warnung())
time.sleep(1.5)
print("verbunden:", writer.get_publication_matched_status().current_count)
