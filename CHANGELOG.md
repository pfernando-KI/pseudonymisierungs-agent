# Änderungen

Alle wichtigen Änderungen an diesem Projekt stehen in dieser Datei.

## v1.1.0 – unveröffentlicht

### Umbenannt

- Das Projekt heißt jetzt **Pseudonymisierungs-Agent** (vorher „Anonymisierungs-Agent“).
  Die Ergebnisse sind pseudonymisiert, nicht anonym. Die README erklärt den Unterschied.
- Ergebnisse enden auf `_pseudonymisiert` statt `_anonymisiert`.
- Die Protokolle des Agenten heißen `pseudonymisierung_fehler.txt` und
  `pseudonymisierung_fallback.txt`.

**Beim Umstieg von v1.0.0:** Die alten Dateien `anonymisierung_fehler.txt` und
`anonymisierung_fallback.txt` bleiben im Projektordner liegen und können Klartext
enthalten. Lösche sie von Hand.

### Neu

- **LM-Studio-Logs werden gelöscht:** beim Start, nach jedem Dokument und beim Beenden.
  In diesen Logs kann der Originaltext stehen. Das betrifft auch Logs aus anderer Nutzung
  von LM Studio. Abschalten mit `LM_STUDIO_LOGS_LOESCHEN`, Ordner ändern mit
  `LM_STUDIO_LOG_DIR`.
- **Deutliche Warnung**, wenn Originaltext im Ergebnis stehen geblieben ist: direkt nach
  dem Dokument und in der Bilanz am Ende.
- README-Abschnitt **„Lokale KI sicher betreiben“** mit Quellen.

### Behoben

- **Verlinkte Adressen in Word** blieben in Absätzen und Tabellenzellen im Klartext stehen.
  Links werden jetzt aufgelöst: Das Linkziel wird entfernt, der Linktext mitbearbeitet.
  **Prüfe Word-Dateien, die du mit v1.0.0 bearbeitet hast, noch einmal auf Links.**
- **Links in Excel:** Hinter verlinkten Zellen blieb das Linkziel stehen, zum Beispiel die
  volle E-Mail-Adresse. Es wird jetzt entfernt. `HYPERLINK`-Formeln bleiben unverändert.
  **Prüfe auch Excel-Dateien aus v1.0.0 noch einmal.**
- **E-Mail-Kopfzeilen** (Von, An, Cc, Betreff) wurden ohne Prüfung vom Modell übernommen.
  Sie laufen jetzt wie Tabellenzellen: E-Mail-Adressen und Telefonnummern werden vorab
  ersetzt, erfundene Platzhalter verworfen, und bei Originaltext erscheint die Warnung.
- `test_offline.py` wartet im Terminal nicht mehr unsichtbar auf eine Eingabe.

### Geändert

- README und Anleitung nennen klar, was der Agent **nicht** bearbeitet und dass die
  Cloud-Sperre nur Modellnamen prüft.
- Die Angabe „etwa 90 %“ Genauigkeit ist gestrichen. Stattdessen steht dort: Das Modell
  übersieht Stellen.
- Alle Hinweise nennen die aktuellen Bezeichnungen in LM Studio („Model Server“ statt
  „Developer → Local Server“).
- README und Anleitung empfehlen, das Mitschreiben in LM Studio abzuschalten („Redact
  Content“ an, „File Logging Mode“ aus). Das Löschen der Logs ist die zweite Absicherung.
- In `.env.example` ist `MODEL` auskommentiert. Ohne Eintrag gilt der Wert aus `config.py`.

## v1.0.0 – 2026-06-26

- Erste Veröffentlichung.
