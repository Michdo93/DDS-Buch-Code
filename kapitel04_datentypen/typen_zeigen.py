"""Ein Sample erzeugen, serialisieren und wieder einlesen – ganz ohne Netzwerk."""
from haustypen import Messwert, Ort, Raum

probe = Messwert(sensor_id="bad-1", ort=Ort(raum=Raum.BAD, etage=1),
                 temperatur=22.5, verlauf=[22.1, 22.3, 22.5], batterie=87)
daten = probe.serialize()
print("Sample:     ", probe)
print("Bytes:      ", len(daten))
print("Anfang:     ", daten[:16].hex(" "))
zurueck = Messwert.deserialize(daten)
print("Zurück:     ", zurueck.verlauf)
print("Gleich?     ", zurueck == probe)          # float32 ist ungenauer als float
print("Schlüssel:  ", Messwert.__idl__.serialize_key(probe).hex(" "))
