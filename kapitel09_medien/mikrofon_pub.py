"""Mikrofon-Publisher: 16-kHz-Ton in Blöcken zu 20 ms (oder Testton mit --sim)."""
import argparse
import time

import numpy as np
from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.topic import Topic

from medientypen import TON, Tonblock

RATE, BLOCK = 16_000, 320                     # 320 Werte = 20 ms
p = argparse.ArgumentParser()
p.add_argument("--sim", action="store_true", help="440-Hz-Testton statt Mikrofon")
p.add_argument("--sekunden", type=float, default=5)
args = p.parse_args()

t = DomainParticipant()
writer = DataWriter(t, Topic(t, "Ton", Tonblock, qos=TON), qos=TON)
bloecke = int(args.sekunden * RATE / BLOCK)

if args.sim:
    zeit = np.arange(BLOCK * bloecke) / RATE
    ton = (np.sin(2 * np.pi * 440 * zeit) * 8000).astype(np.int16)
    start = time.monotonic()
    for nr in range(bloecke):
        block = ton[nr * BLOCK:(nr + 1) * BLOCK]
        writer.write(Tonblock("mikro-1", nr, RATE, block.tolist()))
        time.sleep(max(0.0, start + (nr + 1) * BLOCK / RATE - time.monotonic()))
else:
    import sounddevice as sd             # nur mit echtem Mikrofon nötig
    with sd.InputStream(samplerate=RATE, channels=1, dtype="int16",
                        blocksize=BLOCK) as stream:
        for nr in range(bloecke):
            block, _ = stream.read(BLOCK)
            writer.write(Tonblock("mikro-1", nr, RATE, block[:, 0].tolist()))
print(f"{bloecke} Tonblöcke gesendet ({args.sekunden:g} s)")
