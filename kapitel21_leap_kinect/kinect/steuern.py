"""Schickt der Kinect einen Befehl: python steuern.py <neigung> <led>"""
import sys
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from kinecttypen import ZUSTAND, KinectBefehl

neigung = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
led = sys.argv[2] if len(sys.argv) > 2 else "green"
t = DomainParticipant()
writer = DataWriter(t, Topic(t, "Kinect/Befehl", KinectBefehl), qos=ZUSTAND)
writer.write(KinectBefehl(neigung, led))
# TransientLocal: Der Befehl bleibt abrufbar, solange dieser Writer lebt
while writer.get_publication_matched_status().current_count == 0:
    time.sleep(0.05)
writer.wait_for_acks(1_000_000_000)
print(f"gesendet: Neigung {neigung:+.0f}°, LED {led}")
