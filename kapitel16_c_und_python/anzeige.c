/* Eine Anzeige in C: liest Temperaturen, bis 10 s lang nichts mehr kommt. */
#include <stdio.h>
#include <stdlib.h>
#include "dds/dds.h"
#include "temperatur.h"

#define MAX 10

int main (void)
{
  dds_entity_t teilnehmer = dds_create_participant (DDS_DOMAIN_DEFAULT, NULL, NULL);
  dds_entity_t topic = dds_create_topic (teilnehmer, &haus_Temperatur_desc,
                                         "Temperaturen", NULL, NULL);
  dds_entity_t reader = dds_create_reader (teilnehmer, topic, NULL, NULL);

  /* Ein WaitSet wacht auf, sobald der Reader Daten hat */
  dds_entity_t waitset = dds_create_waitset (teilnehmer);
  dds_set_status_mask (reader, DDS_DATA_AVAILABLE_STATUS);
  dds_waitset_attach (waitset, reader, reader);

  void *proben[MAX] = { NULL };     /* NULL: Cyclone stellt den Speicher bereit */
  dds_sample_info_t infos[MAX];
  while (dds_waitset_wait (waitset, NULL, 0, DDS_SECS (10)) > 0) {
    int n = dds_take (reader, proben, infos, MAX, MAX);
    for (int i = 0; i < n; i++) {
      if (!infos[i].valid_data)
        continue;
      haus_Temperatur *t = proben[i];
      printf ("%-12s %5.2f °C  (Nr. %lld)\n", t->sensor, t->wert,
              (long long) t->zaehler);
    }
    dds_return_loan (reader, proben, n);
    fflush (stdout);
  }
  dds_delete (teilnehmer);
  return EXIT_SUCCESS;
}
