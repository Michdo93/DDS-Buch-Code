"""Worker i: Kantenerkennung für alle Bilder in seiner Partition "worker-i"."""
import sys

import cv2
import numpy as np
from cyclonedds.qos import Policy, Qos
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader, Subscriber
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from pipelinetypen import AUFGABEN, Auswertung, Rohbild

name = f"worker-{int(sys.argv[1])}"
t = DomainParticipant()
eingang = Subscriber(t, qos=Qos(Policy.Partition([name])))
rohbilder = DataReader(eingang, Topic(t, "Rohbilder", Rohbild, qos=AUFGABEN),
                       qos=AUFGABEN)
ergebnisse = DataWriter(t, Topic(t, "Auswertungen", Auswertung, qos=AUFGABEN),
                        qos=AUFGABEN)
fertig = 0
for b in rohbilder.take_iter(timeout=duration(seconds=4)):
    bild = cv2.imdecode(np.frombuffer(bytes(b.jpeg), np.uint8), cv2.IMREAD_GRAYSCALE)
    kanten = cv2.Canny(cv2.GaussianBlur(bild, (5, 5), 0), 50, 150)
    ergebnisse.write(Auswertung(b.nr, b.zeit_ns, name, int(np.count_nonzero(kanten))))
    fertig += 1
print(f"{name}: {fertig} Bilder bearbeitet", flush=True)
