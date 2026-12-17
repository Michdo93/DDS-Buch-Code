#!/bin/sh
# RTPS-Verkehr mitschneiden und nach Nachrichtenarten zusammenfassen.
# Cyclone DDS nutzt für Unicast zufällige Ports, daher filtern wir nach UDP
# und lassen tshark die RTPS-Pakete selbst erkennen.
SCHNITTSTELLE=${1:-any}
SEKUNDEN=${2:-5}
tshark -i "$SCHNITTSTELLE" -a duration:"$SEKUNDEN" -f udp -w rtps.pcapng -q 2>/dev/null
echo "RTPS-Pakete: $(tshark -r rtps.pcapng -Y rtps 2>/dev/null | wc -l)"
echo "Nachrichtenarten:"
tshark -r rtps.pcapng -Y rtps -T fields -e _ws.col.Info 2>/dev/null \
    | tr ',' '\n' | sed 's/^ *//; s/(.*//' | sort | uniq -c | sort -rn
