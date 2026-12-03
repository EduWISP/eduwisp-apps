# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno e i contributori di EduWISP
"""Contributo alla policy del dispositivo (EDUWISP_POLICY_PROVIDERS in eduwisp-devices).

- ``blocked``: app vietate dalla piattaforma, sempre (anche senza elenco di app consentite).
- ``allowed``: con l'elenco attivo, catalogo della piattaforma + regole dell'istituto +
  sblocchi temporanei della classe; senza elenco, solo le app obbligatorie.
- ``required``: app obbligatorie decise dall'istituto (ADR-0019), più l'app dello studente
  installata su ogni tablet Android quando il server ne ha l'APK (ADR-0023), e il DPC stesso
  per aggiornarsi da solo.
"""

from django.conf import settings
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from eduwisp_devices.models import DeviceAssignment

from . import platform_apps
from .equivalents import equivalenti
from .models import (
    AppPolicyState,
    AppRule,
    PlatformApp,
    PlatformCatalogVersion,
    PlatformStatus,
    TemporaryUnlock,
)


def classe_del_dispositivo(device):
    a = (
        DeviceAssignment.objects.filter(device=device, ended_at__isnull=True)
        .select_related("school_class__section")
        .first()
    )
    return a.school_class if a else None


def studente_del_dispositivo(device):
    """Lo studente a cui il tablet è affidato (solo tablet personali), oppure None."""
    a = (
        DeviceAssignment.objects.filter(device=device, ended_at__isnull=True, student__isnull=False)
        .select_related("student")
        .first()
    )
    return a.student if a else None


def ambito(classe, studente=None):
    """Regole valide per il tablet: istituto, indirizzo e classe, e quelle del suo studente.

    Una regola d'istituto non ha né indirizzo, né classe, né studente: le regole per un
    singolo studente non valgono mai per gli altri (ADR-0021).
    """
    q = Q(track__isnull=True, school_class__isnull=True, student__isnull=True)
    if classe is not None:
        q |= Q(school_class=classe)
        if classe.section.track_id:
            q |= Q(track_id=classe.section.track_id)
    if studente is not None:
        q |= Q(student=studente)
    return q


def _piattaforma(device, status):
    return set(
        PlatformApp.objects.filter(platform=device.platform, status=status).values_list(
            "identifier", flat=True
        )
    )


def _url(percorso):
    base = getattr(settings, "EDUWISP_PUBLIC_URL", "").rstrip("/")
    return f"{base}{percorso}" if base else None


def voce_obbligatoria(app):
    """Voce del protocollo per un'app obbligatoria: nome, logo e APK se presenti (ADR-0020)."""
    voce = {"id": app.identifier, "required": True, "name": app.name[:100]}
    if app.icon:
        icona = _url(app.icon.url)
        if icona:
            voce["icon"] = icona
    if app.apk and app.apk_sha256:
        indirizzo = _url(reverse("eduwisp_apps:apk", args=[app.pk]))
        if indirizzo:
            voce["install"] = {"url": indirizzo, "sha256": app.apk_sha256, "size": app.apk_size}
    return voce


def required_apps(device, classe=None, studente=None):
    """App obbligatorie per il dispositivo: identificativo → App del catalogo dell'istituto."""
    regole = AppRule.objects.filter(
        ambito(classe, studente),
        organization=device.organization,
        app__platform=device.platform,
        required=True,
    ).select_related("app")
    return {r.app.identifier: r.app for r in regole}


def allowed_apps(device, now=None, vietate=None):
    """Elenco per il protocollo: [{"id": ...}, {"id": ..., "until": ...}, ...] (ADR-0019)."""
    now = now or timezone.now()
    vietate = _piattaforma(device, PlatformStatus.VIETATA) if vietate is None else vietate
    classe = classe_del_dispositivo(device)
    studente = studente_del_dispositivo(device)
    obbligatorie_app = required_apps(device, classe, studente)
    obbligatorie = set(obbligatorie_app) - vietate
    sempre = (
        _piattaforma(device, PlatformStatus.CONSENTITA)
        | set(
            AppRule.objects.filter(
                ambito(classe, studente),
                organization=device.organization,
                app__platform=device.platform,
            ).values_list("app__identifier", flat=True)
        )
        | obbligatorie
    ) - vietate
    # La stessa app di sistema cambia pacchetto secondo la marca del tablet
    sempre = {e for i in sempre for e in equivalenti(device.platform, i)} - vietate
    elenco = [
        voce_obbligatoria(obbligatorie_app[i]) if i in obbligatorie else {"id": i}
        for i in sorted(sempre)
    ]
    if classe is not None:
        scadenze = {}
        for s in TemporaryUnlock.objects.filter(
            school_class=classe,
            app__platform=device.platform,
            starts_at__lte=now,
            ends_at__gt=now,
            ended_early_at__isnull=True,
        ).select_related("app"):
            for i in equivalenti(device.platform, s.app.identifier):
                if i not in sempre and i not in vietate:
                    scadenze[i] = max(scadenze.get(i, s.ends_at), s.ends_at)
        elenco += [{"id": i, "until": t.isoformat()} for i, t in sorted(scadenze.items())]
    return elenco


def requests_of_student(studente):
    """Ultima richiesta per ogni app dello studente, con l'esito (ADR-0021, ADR-0023).

    Allo studente arrivano la motivazione del docente e se la famiglia è favorevole (sì/no):
    mai il testo dei pareri dei familiari né il nome del docente.
    """
    from django.db.models import Exists, OuterRef

    from .models import AppRequest, AppRequestOpinion

    if studente is None:
        return []
    recenti = (
        AppRequest.objects.filter(student=studente)
        .annotate(favorevole=Exists(AppRequestOpinion.objects.filter(request=OuterRef("pk"))))
        .order_by("-created_at", "-pk")[:500]
    )
    ultime = {}
    for r in recenti:
        if r.identifier in ultime:
            continue
        voce = {"id": r.identifier, "status": r.status}
        if r.name:
            voce["name"] = r.name[:100]
        voce["requested_at"] = r.created_at.isoformat()
        if r.decided_at:
            voce["decided_at"] = r.decided_at.isoformat()
        if r.decision_reason.strip():
            voce["reason"] = r.decision_reason.strip()[:1000]
        voce["family_support"] = r.favorevole
        ultime[r.identifier] = voce
    return [ultime[i] for i in sorted(ultime)][:200]


def versione(device):
    """Solo il numero di versione, per le richieste frequenti dei tablet (due letture)."""
    stato = AppPolicyState.objects.filter(organization=device.organization).first()
    catalogo = PlatformCatalogVersion.objects.filter(pk=1).first()
    return (stato.version if stato else 0) + (catalogo.version if catalogo else 0)


def provide(device):
    stato = AppPolicyState.objects.filter(organization=device.organization).first()
    vietate = _piattaforma(device, PlatformStatus.VIETATA)
    if stato is not None and stato.allowlist_enabled:
        apps = {"mode": "allowlist", "allowed": allowed_apps(device, vietate=vietate)}
    else:
        obbligatorie_app = required_apps(
            device, classe_del_dispositivo(device), studente_del_dispositivo(device)
        )
        obbligatorie = sorted(set(obbligatorie_app) - vietate)
        if not vietate and not obbligatorie and not platform_apps.entries(device):
            return None
        apps = {
            "mode": "blocklist",
            "allowed": [voce_obbligatoria(obbligatorie_app[i]) for i in obbligatorie],
        }
    # App della piattaforma: il DPC stesso e l'app dello studente (ADR-0023), installate e
    # aggiornate dal DPC su ogni tablet, mai sospese.
    piattaforma = platform_apps.entries(device)
    if piattaforma:
        ids = {a["id"] for a in piattaforma}
        apps["allowed"] = [a for a in apps["allowed"] if a["id"] not in ids] + piattaforma
    apps["blocked"] = sorted(vietate)
    richieste = requests_of_student(studente_del_dispositivo(device))
    if richieste:
        apps["requests"] = richieste
    return {"policy": {"apps": apps}, "version": versione(device)}


provide.version = versione
