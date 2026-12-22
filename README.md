# Pseudonymisierungs-Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Verarbeitung: lokal](https://img.shields.io/badge/Verarbeitung-lokal-brightgreen.svg)
![Modi: VOLLTEXT · TABELLE](https://img.shields.io/badge/Modi-VOLLTEXT%20%C2%B7%20TABELLE-lightgrey.svg)

> **Kurz gesagt:** Dieses Tool ersetzt Namen, E-Mail-Adressen, Telefonnummern, Firmen und
> Adressen in deinen Dokumenten durch Platzhalter wie `[NAME]` – **lokal auf deinem
> Rechner**, bevor du sie an eine KI gibst. Unterstützt TXT, DOCX, PDF, XLSX und
> E-Mails. Einrichtung in wenigen Minuten (LM Studio + ein Install-Skript).

Lokales Werkzeug zum Pseudonymisieren von Dokumenten **bevor** sie an externe
KI-Systeme weitergegeben werden.

Originaldokumente mit Personenbezug werden lokal pseudonymisiert und zur manuellen
Prüfung ausgegeben. Das Sprachmodell läuft über [LM Studio](https://lmstudio.ai/) auf
deinem Rechner – vorausgesetzt, dort ist ein lokales Modell geladen.

> ⚠️ **Wichtig – bitte vor der ersten Nutzung lesen**
>
> **Jedes Ergebnis muss vor der Weitergabe manuell geprüft werden.** Dieses Tool ist nur
> eine **Vorverarbeitung**. Das Modell übersieht Stellen, und zwar ohne Warnung.
>
> **Diese Stellen bearbeitet der Agent NICHT – sie bleiben im Klartext:**
> - **Dateiname:** Aus `Angebot_Mustermann.docx` wird `Angebot_Mustermann_pseudonymisiert.docx`.
> - **Metadaten:** zum Beispiel Autor und Titel in Word und Excel
> - **Kopf- und Fußzeilen, Kommentare, Fußnoten und Textfelder**, samt Links darin
> - **Word:** Tabellen innerhalb von Tabellenzellen, nachverfolgte Änderungen (auch
>   gelöschter Text), Formularfelder und Inhaltssteuerelemente, automatische Felder,
>   Namen von Textmarken
> - **Excel:** Namen der Tabellenblätter, als Zahl gespeicherte Werte (zum Beispiel
>   Telefonnummern ohne Leerzeichen) und alle Formeln. Das gilt auch für Links, die als
>   Formel eingetragen sind: `=HYPERLINK("mailto:…")` behält die volle Adresse.
> - **Bilder und eingescannte Seiten:** Es gibt keine Texterkennung.
>
> **Manchmal bleibt ein ganzer Originalabsatz stehen:** Liefert das Modell zweimal keine
> brauchbare Antwort, steht der **ORIGINALABSATZ unverändert im Ergebnis**. Der Agent
> warnt dann deutlich. Siehe [Wenn Originaltext stehen bleibt](#wenn-originaltext-stehen-bleibt).
>
> **Die Cloud-Sperre ist keine Garantie:** LM Studio kann auch Cloud-Modelle einbinden.
> Der Agent erkennt sie nur am Namen. Prüfe selbst, dass ein lokales Modell geladen ist.
>
> **Manchmal wird zu viel ersetzt:** Auch öffentliche Institutionen, Studienquellen und
> Plattformen (z. B. IHK, Bitkom, KfW, LinkedIn) können zu `[FIRMA]` werden. Setze sie bei
> Bedarf von Hand wieder ein.

---

## Hintergrund

Als Transformationsberaterin für KMU verarbeite ich Dokumente, die unter keinen
Umständen in Cloud-LLMs gelangen dürfen. Statt mich auf Drittanbieter-Versprechen zu
verlassen, habe ich eine lokale Lösung gebaut: Gemma via LM Studio, Verarbeitung auf dem
eigenen Rechner. Dieses Repository dokumentiert die Umsetzung und macht den Ansatz für
andere nutzbar.

---

## Features

- **6 Dateiformate:** `.txt`, `.docx`, `.pdf`, `.xlsx`, `.eml`, `.msg`
- **2 automatisch erkannte Modi:**
  - **VOLLTEXT** – TXT, PDF, einfache DOCX, E-Mails → gesamter Inhalt
  - **TABELLE** – XLSX, Tabellen in DOCX → nur Zellen mit Personenbezug
    (schneller Regex-Vorfilter für E-Mail/Telefon, LLM nur bei mehrdeutigen Zellen)
- **Verarbeitung lokal** – mit einem lokalen Modell in LM Studio, ohne Cloud-Dienst
- **Weitgehend formaterhaltend** – DOCX-Absatzformate und XLSX-Formeln/Zahlen bleiben erhalten;
  Hervorhebungen einzelner Wörter in Word (z. B. fett) können verloren gehen
- **Links in Word und Excel werden aufgelöst** – in Word in Absätzen und Tabellenzellen, in
  Excel in allen Zellen: Das Linkziel wird entfernt, auch bei Webadressen und
  Telefonlinks. Der sichtbare Text wird normal bearbeitet. Ausnahme: `HYPERLINK`-Formeln
  in Excel.
- **Robust** – erkennt in Word/Excel geöffnete (gesperrte) Dateien und versucht es erneut

---

## Voraussetzungen

- **Python 3.10** oder neuer (`python3 --version`)
- **LM Studio** installiert mit einem geladenen Modell (z. B. `google/gemma-3-4b`)

---

## Schnellstart

```bash
# Vorher prüfen: Python 3.10 oder neuer muss installiert sein
python3 --version

git clone https://github.com/pfernando-KI/pseudonymisierungs-agent.git
cd pseudonymisierungs-agent

# macOS / Linux
./install.sh

# Windows
install.bat
```

Das Install-Skript legt eine virtuelle Umgebung an, installiert alle
Abhängigkeiten und erstellt die Arbeitsordner.

---

## Manuelle Installation

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate.bat
pip install -r requirements.txt
```

---

## LM Studio einrichten

1. **LM Studio öffnen**
2. Ein Modell auswählen und laden (Standard in der Konfiguration: `google/gemma-3-4b`)
3. Links auf **„Model Server"** klicken
4. Oben den Server über den Schalter **„Status: Stopped"** starten. Die Einstellungen liegen
   daneben unter **„Server Settings"**.
5. Standard-Adresse ist `http://localhost:1234` – nutzt LM Studio einen anderen Port,
   die Adresse über die Umgebungsvariable `LM_STUDIO_URL` setzen
   (siehe [Konfiguration](#konfiguration)).
6. **„Serve on Local Network" ausgeschaltet lassen**
   (siehe [Lokale KI sicher betreiben](#lokale-ki-sicher-betreiben)).

> **Hinweis:** Die Bezeichnungen rund um „Model Server" und „Server Logs" stammen aus
> LM Studio für macOS mit deutscher Oberfläche (Stand 22.12.2026). Je nach Version und
> Sprache können sie abweichen.

---

## Lokales Modell sicher auswählen

**Wichtig:** LM Studio kann sowohl lokale als auch Cloud-Modelle (OpenAI, Anthropic,
Google) einbinden. Dieser Agent ist ausschließlich für lokale Modelle gedacht. Wenn du
versehentlich ein Cloud-Modell wählst, verlassen deine Daten den Rechner.

**Hilfe im Agenten – keine Garantie:** Beim Start vergleicht der Agent die Namen der in
LM Studio gemeldeten Modelle mit bekannten Cloud-Namen. Mehr prüft er nicht: Ein
Cloud-Modell mit unauffälligem oder neuem Namen erkennt er **nicht**. Erkannte Cloud-Modelle werden ausgeblendet und nicht zur
Auswahl angeboten. Wenn keine lokalen Modelle gefunden werden, bricht der Agent mit einer
Fehlermeldung ab.

**Empfehlung zur Modellauswahl in LM Studio:**

1. In LM Studio nur Modelle laden, die als GGUF-Dateien lokal gespeichert sind
2. Keine API-Bridges zu OpenAI, Anthropic, Google oder anderen Cloud-Anbietern aktivieren
3. Unter „Model Server" prüfen: nur lokale Modelle dürfen geladen sein

**Wenn der Agent unerwartet Modelle ausblendet:** Prüfe `CLOUD_MODEL_MUSTER` in `config.py`.
Diese Liste filtert nach Namensmustern und kann bei falsch-positiven Treffern angepasst
werden.

---

## Lokale KI sicher betreiben

„Lokal" heißt nicht automatisch „sicher". Auch lokale KI-Software hat Sicherheitslücken.

### Warum das wichtig ist

LM Studio führt GGUF-Modelle über austauschbare Laufzeitumgebungen („Runtimes") aus, zum
Beispiel [llama.cpp](https://lmstudio.ai/docs/app/offline). In llama.cpp wurden 2026 unter
anderem diese Lücken veröffentlicht:

| Lücke | Worum es geht | Behoben in llama.cpp |
|-------|---------------|----------------------|
| [CVE-2026-27940](https://github.com/ggml-org/llama.cpp/security/advisories/GHSA-3p4r-fq3f-q74v) | Eine präparierte GGUF-Datei kann beim Laden fremden Code ausführen | b8146 |
| [CVE-2026-33298](https://github.com/ggml-org/llama.cpp/security/advisories/GHSA-96jg-mvhq-q7q7) | Eine präparierte GGUF-Datei löst einen Speicherfehler aus, der möglicherweise fremden Code ausführt | b7824 |
| [CVE-2026-43632](https://nvd.nist.gov/vuln/detail/CVE-2026-43632) | Anfragen an den Server `llama-server` können ihn abstürzen lassen oder möglicherweise Code ausführen – nur mit der Option `--sleep-idle-seconds` | siehe NVD-Eintrag |

**Zur Einordnung:** Die Meldungen betreffen llama.cpp. Ob und in welchen Versionen
LM Studio betroffen war, sagen sie nicht. CVE-2026-43632 betrifft das Programm
`llama-server`; einen Beleg, dass LM Studio davon betroffen ist, habe ich nicht gefunden.
Die Lücken zeigen aber zwei Dinge: Eine Modelldatei kann gefährlich sein, und ein
KI-Server gehört nicht offen ins Netzwerk. Das
[llama.cpp-Projekt](https://github.com/ggml-org/llama.cpp/blob/master/SECURITY.md) rät selbst
zur Vorsicht bei Modellen aus unbekannter Quelle und davon ab, `llama-server` in
nicht vertrauenswürdigen Netzwerken einzusetzen.

### 1. LM Studio und Runtime aktuell halten

Prüfe **einmal im Monat** beides – die Runtime wird
[getrennt von der App](https://lmstudio.ai/docs/app/offline) aktualisiert:

- **LM Studio:** in der App nach Updates suchen
- **Runtime:** in den Runtime-Einstellungen von LM Studio oder im Terminal
  ([Doku](https://lmstudio.ai/docs/cli/runtime/runtime)):

```bash
lms runtime ls        # installierte Runtimes anzeigen
lms runtime update    # Runtimes aktualisieren
```

### 2. Modelle nur aus vertrauenswürdigen Quellen

- Modelle direkt von bekannten Anbietern oder etablierten Herausgebern laden
- Keine GGUF-Dateien aus Foren, Chats, E-Mails oder von unbekannten Konten öffnen

### 3. Server nur auf diesem Rechner

- **„Serve on Local Network" ausgeschaltet lassen.** Sonst ist der Server
  [für andere Geräte im Netzwerk erreichbar](https://lmstudio.ai/docs/developer/core/server/serve-on-network).
- **Kein Autostart:** Die Option, den Server beim Anmelden zu starten, ausgeschaltet
  lassen. Ist sie an, läuft der Server
  [nach dem Schließen der App im Hintergrund weiter](https://lmstudio.ai/docs/developer/core/headless).

### 4. Nur bei Bedarf starten, danach ganz beenden

Ein geschlossenes Fenster reicht nicht. Stoppe den Server und beende LM Studio ganz
(macOS: `Cmd + Q`; Windows: über das Symbol im Infobereich). LM Studio stellt beim nächsten
Öffnen den letzten Serverzustand wieder her – deshalb den Server vor dem Beenden stoppen.

Danach prüfen, ob noch etwas auf dem Port lauscht:

```bash
# macOS
lsof -nP -iTCP:1234 -sTCP:LISTEN

# Windows
netstat -ano | findstr :1234
```

- **Keine Ausgabe:** Der Server ist aus.
- **`127.0.0.1:1234`:** Der Server läuft und ist nur von diesem Rechner erreichbar.
- **`*:1234` oder `0.0.0.0:1234`:** Der Server ist auch aus dem Netzwerk erreichbar – sofort
  stoppen und „Serve on Local Network" ausschalten.

### 5. Ausgehende Verbindungen sperren

Zum Arbeiten braucht LM Studio
[kein Internet](https://lmstudio.ai/docs/app/offline), nur für die Modellsuche, Downloads
und Updates. Sperre die ausgehenden Verbindungen und gib sie für Updates kurz frei.

- **macOS:** [LuLu](https://objective-see.org/products/lulu.html), eine kostenlose
  Open-Source-Firewall für ausgehende Verbindungen. Verbindungen von LM Studio blockieren.
- **Windows:** Die eingebaute Firewall erlaubt ausgehende Verbindungen standardmäßig. Lege
  unter „Windows Defender Firewall mit erweiterter Sicherheit" → „Ausgehende Regeln" eine
  Regel an, die das Programm LM Studio blockiert
  ([Anleitung von Microsoft](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/configure#create-an-outbound-program-or-service-rule)).
  Für Updates die Regel kurz deaktivieren.

LM Studio kann aus mehreren Programmen bestehen (z. B. App und Hintergrunddienst). Prüfe
deshalb nach dem Einrichten, ob die Sperre wirkt: Die Modellsuche in LM Studio darf nichts
mehr laden, der Agent muss weiter funktionieren.

### 6. Originale, Logs und Backups schützen

- **Mitschreiben in LM Studio abschalten:** Klicke links auf **„Model Server"** und öffne
  unten bei **„Server Logs"** das **Drei-Punkte-Menü**. Stelle dort ein:

  | Einstellung | Englisch | Wert |
  |-------------|----------|------|
  | „Redact Content" | „Redact Content" | **an** – Inhalte von Anfragen und Antworten werden nicht mitgeschrieben |
  | „Dateiprotokol…" (in der App abgeschnitten) | „File Logging Mode" | **AUS** (statt „Prägnant" oder „Vollständig") – es entstehen keine Logdateien |
  | „Ausführliche Protokollierung" | „Verbose Logging" | **aus** |
  | „Log Incoming Tokens" | „Log Incoming Tokens" | **aus** |

  Die Namen können je nach Version und Sprache abweichen.

  Das Löschen durch den Agenten ist die **zweite Absicherung**
  (siehe [LM-Studio-Logs werden gelöscht](#lm-studio-logs-werden-gelöscht)). Prüfe die
  Einstellungen nach Updates von LM Studio.
- **Verschlüsseln:** Festplatte mit
  [FileVault](https://support.apple.com/guide/security/volume-encryption-with-filevault-sec4c6dc1b6e/1/web/1)
  (macOS) oder
  [BitLocker](https://learn.microsoft.com/de-de/windows/security/operating-system-security/data-protection/bitlocker/)
  (Windows), Backups ebenfalls (z. B.
  [Time Machine](https://support.apple.com/guide/mac-help/keep-your-time-machine-backup-disk-secure-mh21241/mac)).
- **Nicht in Cloud-Ordnern:** Den Agenten-Ordner nicht in iCloud Drive, OneDrive, Dropbox
  oder Google Drive ablegen. Das gilt auch für „Schreibtisch" und „Dokumente", wenn sie
  synchronisiert werden.

### 7. Nach einem Modellwechsel zuerst mit erfundenen Daten testen

Jedes Modell arbeitet anders. Lege zuerst ein Dokument mit erfundenen Namen, Firmen und
Adressen ein und prüfe das Ergebnis Zeile für Zeile. Das gilt auch nach Updates von
LM Studio, der Runtime oder des Agenten.

---

## Modell wählen

Beim Start zeigt der Agent die in LM Studio verfügbaren Modelle als nummerierte Liste.
Du wählst per Zahl; **Enter** nimmt den Standard (`MODEL` aus `config.py`). So kann jeder
das Modell nutzen, das zu seinem Arbeitsspeicher passt – ohne Code zu ändern.

Das Menü lässt sich abschalten (fester Wert aus `config.py`): Flag
`MODELL_BEIM_START_WAEHLEN = False` setzen oder Umgebungsvariable
`MODELL_BEIM_START_WAEHLEN=0`. Im Headless-Betrieb (kein Terminal) wird automatisch der
Standard verwendet.

### Welches Modell passt zu meinem RAM?

Die folgenden Angaben sind **Erfahrungswerte aus eigener Nutzung – keine Garantie**.
Der tatsächliche Speicherbedarf hängt von Modell, Quantisierung und Kontextlänge ab.
Maßgeblich sind die Angaben auf der jeweiligen **Modellkarte in LM Studio** sowie die
[LM-Studio-Dokumentation](https://lmstudio.ai/docs):

| RAM (ungefähr) | Erfahrungswert |
|----------------|----------------|
| 8–16 GB | kleinere Modelle (~1B–3B, z. B. quantisiert) |
| ab 24–32 GB | größere Modelle (~7B–8B) für genauere Urteile |

Lädt LM Studio ein Modell wegen zu wenig Speicher nicht (HTTP-400-Meldung), gibt der Agent
einen klaren Hinweis: kleineres Modell wählen oder Speicher freigeben.

---

## Nutzung

```bash
source venv/bin/activate        # Windows: venv\Scripts\activate.bat
python3 agent.py
```

Beispiel eines typischen Laufs:

```
$ python3 agent.py
==================================================
Pseudonymisierungs-Agent gestartet
Unterstuetzte Formate: .docx, .eml, .msg, .pdf, .txt, .xlsx
Modi: VOLLTEXT | TABELLE (automatisch erkannt)
==================================================

Verfuegbare Modelle in LM Studio:
  1) google/gemma-3-4b  (Default)
  2) qwen2.5-7b-instruct
Wahl [Enter = google/gemma-3-4b]: <Enter>

LM Studio erreichbar - Modell: google/gemma-3-4b
Ueberwache input_docs/ ...

==================================================
Verarbeite: testdokument.docx
  Modus: VOLLTEXT (DOCX)
Gespeichert: output_docs/testdokument_pseudonymisiert.docx
Zusammenfassung fuer testdokument.docx:
  Personennamen: 3
  E-Mail-Adressen: 2
  Telefonnummern: 1
Original verschoben nach: processed/

^C
==================================================
Agent beendet - Sitzungs-Zusammenfassung:
  Personennamen: 3
  E-Mail-Adressen: 2
  Telefonnummern: 1
Insgesamt ersetzt: 6 Eintraege
0 echte Fehler (siehe pseudonymisierung_fehler.txt)
0 Zellen/E-Mail-Kopfzeilen mit Fallback (Namen und Firmen koennen im Klartext dastehen)
0 Absaetze mit Fallback (ORIGINALABSATZ steht unveraendert im Ergebnis)
==================================================
```

Dann:

1. Originaldokument in **`input_docs/`** ablegen
2. Der Agent erkennt die Datei automatisch (Wartezeit bis ~5 Sekunden)
3. Pseudonymisiertes Dokument aus **`output_docs/`** abholen
4. Das Original liegt anschließend in **`processed/`** (zur Sicherheit aufbewahrt)

Beenden mit **`Strg + C`** – der Agent zeigt eine Sitzungsbilanz: ersetzte Daten,
echte Fehler sowie Zellen, E-Mail-Kopfzeilen und Absätze, in denen Originaltext stehen geblieben ist.

---

## Unterstützte Formate

| Dateiformat | Modus | Was passiert |
|-------------|-------|--------------|
| `.txt` | VOLLTEXT | Gesamter Text wird pseudonymisiert |
| `.pdf` | VOLLTEXT | Seitenweise verarbeitet, Ausgabe als `.txt` |
| `.docx` (Fließtext) | VOLLTEXT | Gesamter Text wird pseudonymisiert |
| `.docx` (mit Tabelle) | TABELLE | Tabellenzellen mit Personenbezug + Fließtext |
| `.xlsx` | TABELLE | Formeln und Zahlen bleiben unverändert |
| `.eml` / `.msg` | VOLLTEXT | Von, An, Cc, Betreff und Textinhalt |

> **Hinweis zu E-Mail-Anhängen:** Anhänge in `.eml`/`.msg`-Dateien werden **nicht** automatisch mitverarbeitet. Wenn Anhänge pseudonymisiert werden sollen, müssen sie separat in `input_docs/` abgelegt werden.

---

## Was wird pseudonymisiert?

| Platzhalter | Ersetzt |
|-------------|---------|
| `[NAME]` | Personennamen |
| `[FIRMA]` | Firmennamen |
| `[EMAIL]` | E-Mail-Adressen |
| `[TELEFON]` | Telefonnummern |
| `[ADRESSE]` | Straße, Hausnummer, Postleitzahl |
| `[ORT]` | Städte und spezifische Orte |
| `[DATUM]` | Personenbezogene Datumsangaben |

### Warum „pseudonymisiert“ und nicht „anonym“?

- **Feste Platzhalter:** Jede Person wird zu `[NAME]`, jede Firma zu `[FIRMA]`. Die
  Platzhalter sind nicht nummeriert – zwei verschiedene Personen sind am Platzhalter
  nicht mehr zu unterscheiden.
- **Keine Zuordnungstabelle:** Der Agent führt keine Liste, welcher Platzhalter für
  welchen Namen steht. Er kann die Ersetzung nicht rückgängig machen.
- **Trotzdem nicht anonym:** Das Original bleibt lokal bei dir (in `processed/`). Damit
  lässt sich der Personenbezug wiederherstellen. Auch der übrige Text kann
  Rückschlüsse erlauben, etwa durch eine seltene Funktion oder ein besonderes Ereignis.

Behandle die Ergebnisse deshalb weiterhin als möglicherweise personenbezogen.

> **Hinweis:** Ein Sprachmodell übersieht Stellen. Prüfe jedes Ergebnis vollständig, bevor
> du es weitergibst.

### Wenn Originaltext stehen bleibt

Der Agent prüft, ob die Antwort des Modells nur die 7 obigen Platzhalter enthält. Erfindet
das Modell ein anderes Token (z. B. `[BERUF]`), startet ein zweiter, strengerer Versuch.
Scheitert auch der, bleibt Originaltext im Ergebnis:

| Wo | Was im Ergebnis steht |
|----|-----------------------|
| **Fließtext** | der **ORIGINALABSATZ, komplett unverändert** – mit allen Namen und Daten |
| **Tabellenzelle, E-Mail-Kopfzeile** (Von, An, Cc, Betreff) | nur E-Mail-Adressen und Telefonnummern sind ersetzt, **Namen und Firmen können im Klartext dastehen** |

Der Agent warnt direkt nach dem Dokument und noch einmal in der Sitzungsbilanz. **Gib das
Ergebnis nicht weiter, bevor du diese Stellen von Hand geprüft hast.**

Diese Prüfung findet nur erfundene Platzhalter. Übersieht das Modell einen Namen, gibt es
**keine Warnung**.

> ⚠️ **`pseudonymisierung_fallback.txt` enthält Klartext.** Dort stehen die betroffenen
> Originalstellen zum Nachschlagen. Lösche die Datei nach der Prüfung und gib sie nie
> weiter – auch nicht als Anhang einer Fehlermeldung.

---

## Konfiguration

Alle Einstellungen stehen in **`config.py`** – dort ändern, nie in `agent.py`:

| Einstellung | Standardwert | Beschreibung |
|-------------|--------------|--------------|
| `LM_STUDIO_URL` | `http://localhost:1234/v1` | Adresse des LM-Studio-Servers |
| `MODEL` | `google/gemma-3-4b` | Modell-ID / Vorauswahl (muss mit LM Studio übereinstimmen) |
| `MODELL_BEIM_START_WAEHLEN` | `True` | Modell-Auswahlmenü beim Start (False = fester Wert) |
| `LM_STUDIO_LOGS_LOESCHEN` | `True` | Server-Logs von LM Studio löschen (siehe unten) |
| `LM_STUDIO_LOG_DIR` | `~/.lmstudio/server-logs` | Log-Ordner von LM Studio; muss `server-logs` heißen |
| `POLL_SEKUNDEN` | `5` | Wie oft `input_docs/` geprüft wird |
| `RETRY_SEKUNDEN` | `30` | Wartezeit bei gesperrten Dateien |

`LM_STUDIO_URL` und `MODEL` lassen sich auch ohne Codeänderung über eine
`.env`-Datei oder Umgebungsvariablen überschreiben:

```bash
cp .env.example .env
# .env bearbeiten, z. B. anderer Port: LM_STUDIO_URL=http://localhost:1235/v1
```

> ⚠️ Trage hier kein anderes Gerät ein. Die Originaltexte gingen sonst unverschlüsselt
> über das Netzwerk, und die Server-Logs lägen auf dem anderen Gerät. Der Agent warnt
> beim Start, wenn die Adresse nicht auf diesen Rechner zeigt.

### LM-Studio-Logs werden gelöscht

LM Studio schreibt Anfragen in eigene Server-Logs – und damit möglicherweise den Rohtext
deiner Dokumente. Der Agent löscht diese Logs **beim Start, nach jedem Dokument und beim
Beenden**.

Das ist nur die zweite Absicherung. Schalte zuerst das Mitschreiben in LM Studio selbst ab:
[Originale, Logs und Backups schützen](#6-originale-logs-und-backups-schützen).

> ⚠️ Dabei werden **auch Logs anderer LM-Studio-Nutzung** gelöscht. Wenn du sie brauchst,
> schalte das Löschen mit `LM_STUDIO_LOGS_LOESCHEN=0` in der `.env` ab.

| System | Log-Ordner | Beleg |
|--------|------------|-------|
| macOS | `~/.lmstudio/server-logs` | [LM-Studio-Blog](https://lmstudio.ai/blog/lmstudio-v0.3.26) |
| Windows | `C:\Users\<Name>\.lmstudio\server-logs` | [Startausgabe von LM Studio im offiziellen Bugtracker](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/1599) |
| ältere Versionen | `.cache/lm-studio/server-logs` im Benutzerordner | [ebenso](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/946) |

Eine feste Zusage zum Pfad macht die LM-Studio-Dokumentation nicht. Maßgeblich ist die
Zeile „Logs are saved into …" beim Start des Servers. Weicht sie ab, setze
`LM_STUDIO_LOG_DIR`.

- **Was gelöscht wird:** nur `*.log` in diesem Ordner und seinen Monatsordnern
  (z. B. `2026-12/`). Heißt der Ordner nicht `server-logs`, löscht der Agent nichts und warnt.
- **LM Studio auf einem anderen Gerät:** Die Logs liegen dort und werden nicht gelöscht.
- **Unter Windows** kann eine Logdatei gesperrt sein, solange LM Studio läuft. Der Agent
  warnt dann. Schließt du dort das Fenster, statt `Strg + C` zu drücken, entfällt das
  letzte Löschen.
- **Grenzen:** Löschen ist kein sicheres Überschreiben. Backups (z. B. Time Machine) können
  Kopien enthalten.

---

## Tests (ohne LM Studio)

Prüft die Logik des Agenten mit einem Stub-Modell – kein laufendes LM Studio nötig:

```bash
python3 test_offline.py
```

Erwartetes Ergebnis: alle Prüfungen bestanden.

---

## Verzeichnisübersicht

```
pseudonymisierungs-agent/
├── input_docs/      ← Originaldokumente hier ablegen
├── output_docs/     ← pseudonymisierte Dokumente hier abholen
├── processed/       ← Originale nach erfolgreicher Verarbeitung
├── fehler/          ← Dateien, die nicht gelesen werden konnten
├── agent.py         ← Hauptagent
├── config.py        ← zentrale Konfiguration
├── test_offline.py  ← Offline-Tests
├── install.sh       ← Installation (macOS / Linux)
└── install.bat      ← Installation (Windows)
```

`input_docs/`, `output_docs/`, `processed/` und `fehler/` werden **nicht** versioniert
(siehe `.gitignore`) – sie können personenbezogene Daten enthalten.

---

## Fehlerbehebung

| Meldung / Problem | Ursache | Lösung |
|-------------------|---------|--------|
| „LM Studio ist nicht erreichbar" | Server nicht gestartet | LM Studio → „Model Server" → Schalter „Status: Stopped" einschalten |
| „Modell konnte nicht geladen werden" | Modell zu groß für den RAM | kleineres Modell wählen oder Speicher freigeben |
| Datei wandert nach `fehler/` | Datei beschädigt / nicht lesbar | `pseudonymisierung_fehler.txt` für Details öffnen |
| „ACHTUNG: … enthaelt noch Originaltext" oder „X Zellen/E-Mail-Kopfzeilen/Absaetze mit Fallback" | Modell-Antworten zweimal verworfen, Originaltext steht im Ergebnis | Stellen aus `pseudonymisierung_fallback.txt` im Ergebnis von Hand prüfen, danach die Datei löschen (Klartext) |
| „Datei gesperrt" | Datei noch in Word/Excel offen | Datei schließen – Agent versucht es nach 30 s erneut |
| Klartext im Ausgabedokument | Modell hat eine Stelle übersehen oder der Agent bearbeitet sie nicht (siehe „Wichtig“ ganz oben) | Stelle von Hand ersetzen |

---

## Lessons Learned aus der Entwicklung

- **Kleine Modelle halluzinieren bei Tabellenzellen.** Ohne Kontext erfindet ein 3B-Modell
  Platzhalter wie [BERUF] oder [ROHGEWINN]. Gelöst über einen Guard, der nur die definierten
  7 Platzhalter erlaubt.

- **Lokal heißt nicht automatisch DSGVO-konform.** Auch der lokale LLM-Pfad braucht
  Validierung, Logging und manuelle Stichproben – sonst entsteht nur eine andere Art von
  Blackbox.

- **Modellauswahl beim Start statt Hardcoding.** Nutzer haben unterschiedliche
  RAM-Ausstattungen. Eine interaktive Auswahl mit Default-Vorschlag ist robuster als ein
  fester Wert in der Config.

- **Tests ohne LLM.** `test_offline.py` mit Stub-LLM erlaubt schnelle Iteration ohne
  LM Studio – kritisch für CI/CD und Reproduzierbarkeit.

---

## Sicherheit

Sicherheitslücken bitte **nicht** über öffentliche Issues melden, sondern über die private
Reporting-Funktion – siehe [SECURITY.md](SECURITY.md).

---

## Geplante Verbesserungen (nach v1.1)

Diese Verbesserungen sind für künftige Versionen vorgesehen und werden nach
Praxis-Feedback priorisiert:

- **Schonung öffentlicher Institutionen und Quellen:** Erweiterung des Prompts um eine
  Negativ-Liste bekannter Institutionen (IHK, Bitkom, KfW, Destatis etc.), damit diese im
  Volltext erhalten bleiben. Aktuell werden sie konservativ als [FIRMA] markiert und
  müssen manuell restauriert werden.
- **Weitere Verbesserungen entstehen aus echtem Nutzer-Feedback** – wenn du auf
  systematische Über- oder Unter-Pseudonymisierung stößt, freue ich mich über ein Issue
  (private vulnerability reporting für Privacy-relevante Funde, normales Issue für alles
  andere).

---

## Lizenz

[MIT](LICENSE) © 2026 Patricia Fernando
