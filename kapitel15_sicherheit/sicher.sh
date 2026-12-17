#!/bin/sh
# Startet ein Python-Programm mit DDS Security als <rolle>.
# Aufruf: ./sicher.sh <rolle> <skript.py> [argumente]
# Rollen: sensor, anzeige, eindringling
ROLLE=$1; shift
S=$(cd "$(dirname "$0")" && pwd)/sicherheit
CA=ca_cert.pem
[ "$ROLLE" = eindringling ] && CA=fremd_ca_cert.pem
export CYCLONEDDS_URI="<CycloneDDS><Domain id=\"any\"><Security>
  <Authentication>
    <IdentityCertificate>file:$S/${ROLLE}_cert.pem</IdentityCertificate>
    <IdentityCA>file:$S/$CA</IdentityCA>
    <PrivateKey>file:$S/${ROLLE}_key.pem</PrivateKey>
  </Authentication>
  <AccessControl>
    <PermissionsCA>file:$S/ca_cert.pem</PermissionsCA>
    <Governance>file:$S/governance.p7s</Governance>
    <Permissions>file:$S/permissions.p7s</Permissions>
  </AccessControl>
</Security></Domain></CycloneDDS>"
exec python "$@"
