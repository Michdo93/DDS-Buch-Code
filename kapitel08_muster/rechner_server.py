"""Request/Reply-Server: liest Anfragen, schreibt Antworten mit derselben Nummer."""
import operator
import sys

from cyclonedds.domain import DomainParticipant
from cyclonedds.pub import DataWriter
from cyclonedds.qos import Policy, Qos
from cyclonedds.sub import DataReader
from cyclonedds.topic import Topic
from cyclonedds.util import duration

from rechner_typen import Anfrage, Antwort

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
qos = Qos(Policy.Reliability.Reliable(duration(seconds=1)), Policy.History.KeepAll)
t = DomainParticipant()
anfragen = DataReader(t, Topic(t, "Rechner_Anfrage", Anfrage), qos=qos)
antworten = DataWriter(t, Topic(t, "Rechner_Antwort", Antwort), qos=qos)

print("Rechner-Server bereit.")
laufzeit = int(sys.argv[1]) if len(sys.argv) > 1 else 3600
for a in anfragen.take_iter(timeout=duration(seconds=laufzeit)):
    try:
        ergebnis, fehler = OPS[a.op](a.a, a.b), ""
    except (KeyError, ZeroDivisionError) as e:
        ergebnis, fehler = 0.0, type(e).__name__
    antworten.write(Antwort(a.client, a.nummer, ergebnis, fehler))
    print(f"{a.client} #{a.nummer}: {a.a} {a.op} {a.b} = {ergebnis} {fehler}")
