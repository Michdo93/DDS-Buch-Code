#!/bin/sh
# Erzeugt eine eigene Zertifizierungsstelle (CA), Identitäten für die Teilnehmer
# und signiert Governance und Permissions. Alles landet im Ordner sicherheit/.
set -e
mkdir -p sicherheit && cd sicherheit

# 1. Die CA des Hauses – sie beglaubigt Identitäten und Regeln
openssl ecparam -name prime256v1 -genkey -noout -out ca_key.pem
openssl req -x509 -new -key ca_key.pem -days 3650 -out ca_cert.pem \
        -subj "/C=DE/O=Smart Home/CN=Haus-CA"

# 2. Je Teilnehmer ein Schlüssel und ein von der CA signiertes Zertifikat
for name in sensor anzeige; do
    openssl ecparam -name prime256v1 -genkey -noout -out ${name}_key.pem
    openssl req -new -key ${name}_key.pem -out ${name}.csr \
            -subj "/C=DE/O=Smart Home/CN=${name}"
    openssl x509 -req -in ${name}.csr -CA ca_cert.pem -CAkey ca_key.pem \
            -CAcreateserial -days 365 -out ${name}_cert.pem 2>/dev/null
    rm ${name}.csr
done

# 3. Ein Eindringling mit eigener, fremder CA (für den Gegentest)
openssl ecparam -name prime256v1 -genkey -noout -out fremd_ca_key.pem
openssl req -x509 -new -key fremd_ca_key.pem -days 3650 -out fremd_ca_cert.pem \
        -subj "/C=DE/O=Fremd/CN=Fremde-CA"
openssl ecparam -name prime256v1 -genkey -noout -out eindringling_key.pem
openssl req -new -key eindringling_key.pem -out eindringling.csr \
        -subj "/C=DE/O=Smart Home/CN=sensor"
openssl x509 -req -in eindringling.csr -CA fremd_ca_cert.pem \
        -CAkey fremd_ca_key.pem -CAcreateserial -days 365 \
        -out eindringling_cert.pem 2>/dev/null
rm eindringling.csr

# 4. Regeln signieren: Governance (für alle) und Permissions (je Teilnehmer)
for datei in governance permissions; do
    openssl smime -sign -in ../${datei}.xml -text -out ${datei}.p7s \
            -signer ca_cert.pem -inkey ca_key.pem
done
echo "Fertig:"; ls
