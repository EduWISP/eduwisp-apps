# Changelog — eduwisp-apps

## Non rilasciato / Unreleased

- Sblocco per la lezione anche di 15 e 45 minuti; versione della policy leggibile con due sole query, per i controlli frequenti. / *15- and 45-minute unlocks; cheap policy version.*
- Fotocamera e Galleria preinstallate consentite in partenza in tutti gli istituti con l'elenco di app consentite; l'amministratore può toglierle o vietarle, la scuola può spegnere la fotocamera dalla policy. / *Preinstalled camera and gallery allowed by default in every school; admins can remove or forbid them.*
- Con la fotocamera è consentita anche la galleria preinstallata, per rivedere e cancellare le proprie foto (dalle prove sul tablet vero); mai se è vietata. / *Allowing the camera also allows the preinstalled gallery, to review and delete one's photos.*
- App di sistema equivalenti (`equivalents.py`): consentire o sbloccare Fotocamera, File, Galleria, Calcolatrice, Registratore o Orologio vale anche per i pacchetti di Google e Samsung; le app vietate restano escluse. / *Equivalent system apps: allowing Camera, Files, Gallery, Calculator, Recorder or Clock also covers the Google and Samsung packages; forbidden apps stay excluded.*
- Creazione del repository (fase di progettazione). / *Repository created (design phase).*
- Licenza AGPL-3.0-or-later con termini aggiuntivi (sezione 7), publiccode.yml e controllo DCO. / *AGPL-3.0-or-later licence with additional terms, publiccode.yml and DCO check.*
- Prototipo v0 (ADR-0019): catalogo dell'istituto, app consentite per istituto, indirizzo e classe, sblocchi temporanei dei docenti (massimo 4 ore, registrati), contributo alla policy per eduwisp-devices. / *v0 prototype: app allowlist and audited temporary unlocks.*
- Catalogo della piattaforma (app consentite ovunque e app vietate: social, incontri, VPN, Tor), app obbligatorie dell'istituto, modalità `blocklist` quando l'elenco non è attivo (ADR-0019). / *Platform catalogue (allowed and forbidden apps), required apps, blocklist mode.*
- Elenco unico con la spunta «obbligatoria» (sostituisce l'elenco separato, dati convertiti dalla migrazione), logo e APK nel catalogo, download degli APK solo per i tablet dell'istituto, app Argo nel catalogo della piattaforma (ADR-0020). / *Single list with required flag, app logos and APKs, Argo apps.*
- App per il singolo studente e richieste di app con parere della famiglia e decisione motivata del docente (ADR-0021). / *Per-student apps and app requests.*
- Esito delle richieste nella policy del tablet per l'app dello studente: nome, date, motivazione del docente e parere favorevole sì/no, senza il testo dei pareri (ADR-0023). / *Request outcome in the tablet policy for the student app.*
- App EduWISP Studente installata dal DPC su ogni tablet Android: voce obbligatoria di piattaforma nella policy e download riservato ai tablet registrati, con l'APK indicato da `EDUWISP_STUDENT_APP_APK` (ADR-0023). / *Student app installed by the DPC on every Android tablet.*
- Il DPC si aggiorna da solo: con `EDUWISP_DPC_APK` la policy lo propone come app della piattaforma, come l'app dello studente; download in `/api/protocol/v0/apps/<nome>/apk`. / *The DPC updates itself (platform app).*
