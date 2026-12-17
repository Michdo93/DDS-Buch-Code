"""asyncio: Samples mit async for lesen, nebenbei läuft eine zweite Aufgabe."""
import asyncio

from cyclonedds.domain import DomainParticipant
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from zaehler import Zahl


async def lesen(reader):
    async for z in reader.read_aiter(timeout=duration(seconds=2)):
        print("gelesen:", z.wert)


async def herzschlag():
    for i in range(4):
        print(f"... Herzschlag {i}")
        await asyncio.sleep(0.5)


async def main():
    teilnehmer = DomainParticipant()
    reader = DataReader(teilnehmer, Topic(teilnehmer, "Zaehler", Zahl))
    await asyncio.gather(lesen(reader), herzschlag())


asyncio.run(main())
