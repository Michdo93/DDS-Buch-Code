"""Zeigt das Farbbild oder speichert mit --speichern ein Bild als Datei."""
import sys
import time

import cv2
import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from kinecttypen import LIVE, Farbbild

speichern = "--speichern" in sys.argv
t = DomainParticipant()
reader = DataReader(t, Topic(t, "Kinect/Farbbild", Farbbild), qos=LIVE)
start, anzahl = time.monotonic(), 0
for bild in reader.take_iter(timeout=duration(seconds=10)):
    anzahl += 1
    rgb = cv2.imdecode(np.asarray(bild.jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
    if speichern:
        cv2.imwrite("kinect_farbbild.jpg", rgb)
        print(f"Bild Nr. {bild.nr} gespeichert: {rgb.shape[1]} x {rgb.shape[0]}")
        break
    cv2.imshow("Kinect", rgb)
    if cv2.waitKey(1) == 27:                       # Esc beendet
        break
print(f"{anzahl} Bilder in {time.monotonic() - start:.1f} s")
