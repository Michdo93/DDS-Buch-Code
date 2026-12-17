"""Quelle: erzeugt 300 Testbilder (1280x720) und verteilt sie reihum.

Jeder Worker hat seine eigene Partition "worker-i". So bekommt jeder nur
die Bilder, die er bearbeiten soll – nicht alle.
"""
import sys
import time

import cv2
import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter, Publisher
from cyclonedds.qos import Policy, Qos
from cyclonedds.topic import Topic

from pipelinetypen import AUFGABEN, Rohbild

ANZAHL = int(sys.argv[1]) if len(sys.argv) > 1 else 300
worker = int(sys.argv[2]) if len(sys.argv) > 2 else 1
t = DomainParticipant()
topic = Topic(t, "Rohbilder", Rohbild, qos=AUFGABEN)
writer = [DataWriter(Publisher(t, qos=Qos(Policy.Partition([f"worker-{i}"]))),
                     topic, qos=AUFGABEN) for i in range(worker)]
while any(w.get_publication_matched_status().current_count == 0 for w in writer):
    time.sleep(0.05)
time.sleep(0.5)

rng = np.random.default_rng(1)
vorrat = []                          # 30 Testbilder vorab erzeugen, dann reihum senden
for _ in range(30):
    bild = np.zeros((720, 1280, 3), np.uint8)
    for _ in range(25):                                   # zufällige Rechtecke
        x, y = (int(v) for v in rng.integers(0, (1180, 620)))
        farbe = tuple(int(c) for c in rng.integers(40, 255, 3))
        cv2.rectangle(bild, (x, y), (x + 100, y + 100), farbe, -1)
    vorrat.append(cv2.imencode(".jpg", bild, [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tobytes())

for nr in range(ANZAHL):
    writer[nr % worker].write(Rohbild(nr, time.time_ns(), vorrat[nr % 30]))
print(f"{ANZAHL} Bilder geschrieben", flush=True)
time.sleep(15)
