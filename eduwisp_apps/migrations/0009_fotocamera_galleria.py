# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fotocamera e galleria preinstallate consentite in partenza in tutti gli istituti.

Le varianti delle altre marche arrivano da ``equivalents.py``. Una voce già presente nel
catalogo (per esempio vietata dall'amministratore) non si tocca. La scuola può sempre spegnere
la fotocamera con l'impostazione ``camera_disabled`` della policy.
"""

from django.db import migrations
from django.db.models import F

APP = [("Fotocamera", "com.android.camera2"), ("Galleria", "com.android.gallery3d")]


def aggiungi(apps, schema_editor):
    PlatformApp = apps.get_model("eduwisp_apps", "PlatformApp")
    nuove = 0
    for nome, identificativo in APP:
        _, creata = PlatformApp.objects.get_or_create(
            platform="android",
            identifier=identificativo,
            defaults={"name": nome, "category": "strumenti di base", "status": "consentita"},
        )
        nuove += creata
    if nuove:
        # I tablet già registrati devono ricevere la nuova policy.
        Versione = apps.get_model("eduwisp_apps", "PlatformCatalogVersion")
        Versione.objects.get_or_create(pk=1)
        Versione.objects.filter(pk=1).update(version=F("version") + 1)


class Migration(migrations.Migration):
    dependencies = [("eduwisp_apps", "0008_richieste")]

    operations = [migrations.RunPython(aggiungi, migrations.RunPython.noop)]
