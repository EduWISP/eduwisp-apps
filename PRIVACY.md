# Privacy — eduwisp-apps

Documento vivo: va aggiornato a ogni modifica che riguarda dati personali. Riferimenti: [Quadro normativo](https://eduwisp.org/docs/sicurezza-privacy/quadro-normativo/), [Requisiti di conformità](https://eduwisp.org/docs/requisiti/requisiti/#requisiti-di-conformità).

## Dati personali previsti

- Elenco delle app assegnate per classe, gruppo o dispositivo.
- Report di installazione (solo app gestite).

## Prototipo v0 (ADR-0019)

- Il modulo conserva il **catalogo** delle app dell'istituto e le **regole** per istituto, indirizzo e classe: nessun dato personale.
- Gli **sblocchi temporanei** registrano docente, classe, app e orari; lo sblocco e la fine anticipata vanno anche nel registro delle operazioni.
- **Nessun inventario** delle app installate sui tablet viene inviato al server.
- **APK** (ADR-0020): conservati fuori dai file pubblici, scaricabili solo dai tablet dell'istituto per cui l'app è obbligatoria; nessun dato personale.

## Richieste di app (ADR-0021)

- Si registrano: studente, classe, app richiesta, motivazione facoltativa dello studente, pareri dei familiari con motivazione, decisione con motivazione e autore.
- Le vedono solo i docenti della classe, il dirigente e la famiglia (per i maggiorenni solo con il loro consenso); mai in elenchi generali (FAQ del Garante 6 e 7).
- Al tablet dello studente (e quindi all'app dello studente, ADR-0023) arrivano solo stato, date, motivazione della decisione e se c'è un parere favorevole della famiglia: mai il testo dei pareri né il nome del docente.
- Le app per il singolo studente non riportano il motivo (per esempio un PDP): nessun dato sulla salute.

## Da definire prima dello sviluppo

| Dato | Finalità | Base giuridica | Conservazione | Chi vi accede |
|---|---|---|---|---|
| | | | | |

---

🇬🇧 *Expected personal data:*

- *Apps assigned per class, group or device.*
- *Installation reports (managed apps only).*
