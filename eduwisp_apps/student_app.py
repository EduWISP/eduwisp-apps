# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""App EduWISP Studente installata dal DPC su tutti i tablet Android (ADR-0023).

È un'app della piattaforma, non del catalogo di un istituto: l'APK firmato con la stessa chiave
del DPC sta sul server, nel percorso dell'impostazione ``EDUWISP_STUDENT_APP_APK``. Senza
impostazione (o senza file) la policy non la propone.
"""

import hashlib
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from django.urls import reverse

ID = "org.eduwisp.studente"
NOME = "EduWISP Studente"


def apk():
    """Percorso dell'APK, se configurato ed esistente."""
    percorso = getattr(settings, "EDUWISP_STUDENT_APP_APK", "") or ""
    p = Path(percorso) if percorso else None
    return p if p is not None and p.is_file() else None


@lru_cache(maxsize=4)
def _impronta(percorso, mtime_ns, size):
    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        for blocco in iter(lambda: f.read(1 << 20), b""):
            h.update(blocco)
    return h.hexdigest()


def impronta(p):
    st = p.stat()
    return _impronta(str(p), st.st_mtime_ns, st.st_size), st.st_size


def entry(device):
    """Voce del protocollo (app obbligatoria con APK), oppure None."""
    from .policy import _url

    if device.platform != "android":
        return None
    p = apk()
    indirizzo = _url(reverse("eduwisp_apps:student_app_apk"))
    if p is None or not indirizzo:
        return None
    sha256, size = impronta(p)
    return {
        "id": ID,
        "required": True,
        "name": NOME,
        "install": {"url": indirizzo, "sha256": sha256, "size": size},
    }
