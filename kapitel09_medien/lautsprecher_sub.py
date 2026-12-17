"""Lautsprecher-Subscriber: spielt den Ton ab oder prüft ihn (--pruefen)."""
import argparse

import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from medientypen import TON, Tonblock

p = argparse.ArgumentParser()
p.add_argument("--pruefen", action="store_true", help="nicht abspielen, nur prüfen")
args = p.parse_args()

t = DomainParticipant()
reader = DataReader(t, Topic(t, "Ton", Tonblock, qos=TON), qos=TON)
ausgabe = None
if not args.pruefen:
    import sounddevice as sd
    ausgabe = sd.OutputStream(samplerate=16_000, channels=1, dtype="int16")
    ausgabe.start()

erwartet, luecken, bloecke, werte = None, 0, 0, []
for b in reader.take_iter(timeout=duration(seconds=2)):
    if erwartet is not None and b.nr != erwartet:
        luecken += b.nr - erwartet
    erwartet, bloecke = b.nr + 1, bloecke + 1
    daten = np.array(b.werte, dtype=np.int16)
    if ausgabe:
        ausgabe.write(daten)
    else:
        werte.append(daten)
print(f"{bloecke} Blöcke empfangen, {luecken} fehlend")
if werte:
    alles = np.concatenate(werte).astype(float)
    spektrum = np.abs(np.fft.rfft(alles))
    print(f"stärkste Frequenz: {np.argmax(spektrum) * 16_000 / len(alles):.0f} Hz")
