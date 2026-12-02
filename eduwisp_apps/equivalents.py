# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""App di sistema con la stessa funzione ma un pacchetto diverso secondo la marca del tablet.

La scuola consente «Fotocamera» una volta sola: sul tablet deve funzionare la fotocamera che
c'è. Solo app preinstallate di base e senza cloud; un pacchetto assente sul tablet non fa nulla.
Le app vietate (ADR-0019) restano escluse: il filtro è in ``policy.allowed_apps``.
"""

GRUPPI_ANDROID = (
    # Fotocamera
    {"com.android.camera2", "com.google.android.GoogleCamera", "com.sec.android.app.camera"},
    # File
    {"com.android.documentsui", "com.google.android.documentsui", "com.sec.android.app.myfiles"},
    # Galleria
    {"com.android.gallery3d", "com.sec.android.gallery3d"},
    # Calcolatrice
    {
        "com.android.calculator2",
        "com.google.android.calculator",
        "com.sec.android.app.popupcalculator",
    },
    # Registratore
    {"com.android.soundrecorder", "com.sec.android.app.voicenote"},
    # Orologio
    {
        "com.android.deskclock",
        "com.google.android.deskclock",
        "com.sec.android.app.clockpackage",
    },
)

_PER_PACCHETTO = {p: frozenset(g) for g in GRUPPI_ANDROID for p in g}


def equivalenti(platform, identifier):
    """Tutti i pacchetti con la stessa funzione, compreso quello dato."""
    if platform != "android":
        return frozenset({identifier})
    return _PER_PACCHETTO.get(identifier, frozenset({identifier}))
