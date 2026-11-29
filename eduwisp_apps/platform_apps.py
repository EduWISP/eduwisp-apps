# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""App della piattaforma installate e aggiornate dal DPC su ogni tablet Android.

Non sono app del catalogo di un istituto: l'APK firmato con la chiave del progetto sta sul
server, nel percorso indicato da un'impostazione. Senza impostazione (o senza file) la policy
non le propone.

- ``EDUWISP_DPC_APK``: il DPC stesso, che così si aggiorna da solo (ADR-0020).
- ``EDUWISP_STUDENT_APP_APK``: l'app EduWISP Studente (ADR-0023).
"""

import hashlib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from django.urls import reverse


@dataclass(frozen=True)
class AppPiattaforma:
    nome_breve: str  # nell'indirizzo di download
    id: str
    nome: str
    impostazione: str


APPS = (
    AppPiattaforma("dpc", "org.eduwisp.dpc", "EduWISP DPC", "EDUWISP_DPC_APK"),
    AppPiattaforma(
        "studente", "org.eduwisp.studente", "EduWISP Studente", "EDUWISP_STUDENT_APP_APK"
    ),
)
PER_NOME = {a.nome_breve: a for a in APPS}
IDS = {a.id for a in APPS}


def apk(app):
    """Percorso dell'APK, se configurato ed esistente."""
    percorso = getattr(settings, app.impostazione, "") or ""
    p = Path(percorso) if percorso else None
    return p if p is not None and p.is_file() else None


@lru_cache(maxsize=8)
def _impronta(percorso, mtime_ns, size):
    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        for blocco in iter(lambda: f.read(1 << 20), b""):
            h.update(blocco)
    return h.hexdigest()


def impronta(p):
    st = p.stat()
    return _impronta(str(p), st.st_mtime_ns, st.st_size), st.st_size


def entries(device):
    """Voci del protocollo (app obbligatorie con APK) per il dispositivo."""
    from .policy import _url

    if device.platform != "android":
        return []
    voci = []
    for app in APPS:
        p = apk(app)
        indirizzo = _url(reverse("eduwisp_apps:platform_apk", args=[app.nome_breve]))
        if p is None or not indirizzo:
            continue
        sha256, size = impronta(p)
        voci.append(
            {
                "id": app.id,
                "required": True,
                "name": app.nome,
                "install": {"url": indirizzo, "sha256": sha256, "size": size},
            }
        )
    return voci
