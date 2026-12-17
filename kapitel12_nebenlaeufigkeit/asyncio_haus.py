"""asyncio: zwei Topics gleichzeitig lesen und periodisch schreiben – ohne Threads."""
import asyncio
import time

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from typen import Wert

t = DomainParticipant()
temp_w = DataWriter(t, Topic(t, "Temperatur", Wert))
licht_w = DataWriter(t, Topic(t, "Helligkeit", Wert))
temp_r = DataReader(t, Topic(t, "Temperatur", Wert))
licht_r = DataReader(t, Topic(t, "Helligkeit", Wert))
start = time.monotonic()


async def schreiben(writer, quelle, takt, anzahl):
    for nr in range(anzahl):
        writer.write(Wert(quelle, nr, 20.0 + nr))
        await asyncio.sleep(takt)


async def lesen(reader, name):
    async for w in reader.take_aiter(timeout=duration(seconds=1)):
        print(f"{time.monotonic() - start:4.2f} s  {name:10} Nr. {w.nr}")


async def main():
    await asyncio.sleep(0.3)
    await asyncio.gather(schreiben(temp_w, "temp", 0.5, 3),
                         schreiben(licht_w, "licht", 0.3, 4),
                         lesen(temp_r, "Temperatur"), lesen(licht_r, "Helligkeit"))


asyncio.run(main())
