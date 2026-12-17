/* Ein Sensor in C: schreibt fünf Temperaturen auf das Topic "Temperaturen". */
#include <stdio.h>
#include <stdlib.h>
#include "dds/dds.h"
#include "temperatur.h"

int main (int argc, char **argv)
{
  char *name = argc > 1 ? argv[1] : "keller";
  dds_entity_t teilnehmer = dds_create_participant (DDS_DOMAIN_DEFAULT, NULL, NULL);
  dds_entity_t topic = dds_create_topic (teilnehmer, &haus_Temperatur_desc,
                                         "Temperaturen", NULL, NULL);
  dds_entity_t writer = dds_create_writer (teilnehmer, topic, NULL, NULL);
  if (writer < 0) {
    fprintf (stderr, "Fehler: %s\n", dds_strretcode (-writer));
    return EXIT_FAILURE;
  }

  /* Warten, bis ein Reader gefunden ist */
  dds_publication_matched_status_t status = { 0 };
  while (status.current_count == 0) {
    dds_get_publication_matched_status (writer, &status);
    dds_sleepfor (DDS_MSECS (50));
  }

  for (int i = 0; i < 5; i++) {
    haus_Temperatur probe = { .sensor = name, .wert = 18.0 + i * 0.5, .zaehler = i };
    dds_write (writer, &probe);
    printf ("geschrieben: %s %.2f (Nr. %d)\n", probe.sensor, probe.wert, i);
    fflush (stdout);
    dds_sleepfor (DDS_MSECS (500));
  }
  dds_wait_for_acks (writer, DDS_SECS (1));
  dds_delete (teilnehmer);          /* löscht auch Topic und Writer */
  return EXIT_SUCCESS;
}
