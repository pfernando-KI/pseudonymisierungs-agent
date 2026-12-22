% Pseudonymisierungs-Agent – Schritt-für-Schritt-Anleitung
% Für Anwenderinnen und Anwender ohne Programmiererfahrung

```{=typst}
#pagebreak()
```

# Was macht dieses Programm?

Der **Pseudonymisierungs-Agent** entfernt persönliche Daten aus Ihren Dokumenten,
bevor Sie diese an eine KI weitergeben. Namen, E-Mail-Adressen, Telefonnummern,
Firmen und Adressen werden durch neutrale Platzhalter ersetzt – zum Beispiel
`[NAME]` oder `[EMAIL]`.

Das Besondere: **Die Verarbeitung läuft lokal auf Ihrem Computer.** Das KI-Modell läuft
über ein kostenloses Programm namens **LM Studio** direkt auf Ihrem Gerät – vorausgesetzt,
Sie laden dort ein lokales Modell (siehe Schritt 1).

> **Wichtig:** Das Programm ist eine Hilfe, keine Garantie. **Prüfen Sie jedes Ergebnis
> vollständig**, bevor Sie es weitergeben.

## Was das Programm NICHT bearbeitet

Diese Stellen bleiben im Klartext. Prüfen und ändern Sie sie selbst:

- den **Dateinamen**, zum Beispiel `Angebot_Mustermann_pseudonymisiert.docx`
- **Metadaten** wie Autor und Titel des Dokuments
- **Kopf- und Fußzeilen, Kommentare, Fußnoten und Textfelder**, samt Links darin
- in Word: **Tabellen innerhalb von Tabellenzellen**, **nachverfolgte Änderungen** (auch
  gelöschter Text), Formularfelder und automatische Felder
- in Excel: **Namen der Tabellenblätter**, als Zahl gespeicherte Telefonnummern und
  **Formeln**, auch Links, die mit der Formel `HYPERLINK` eingetragen sind
- **Bilder und eingescannte Seiten**

```{=typst}
#pagebreak()
```

# Überblick: die vier Schritte

1. **LM Studio installieren** und ein Modell laden
2. **Den Agenten installieren** (einmalig, per Doppelklick-Skript)
3. **Den Agenten starten** und ein Dokument pseudonymisieren
4. **Das fertige Dokument abholen**

```{=typst}
#pagebreak()
```

# Schritt 1 – LM Studio installieren

1. Öffnen Sie die Webseite **https://lmstudio.ai/**
2. Laden Sie LM Studio für Ihr Betriebssystem herunter (Windows oder macOS)
3. Installieren Sie das Programm wie gewohnt und öffnen Sie es

## Modell laden

1. Suchen Sie in LM Studio nach einem Modell (z. B. `gemma`)
2. Laden Sie das Modell herunter (einmalig, kann einige Minuten dauern)
3. Wählen Sie das Modell oben im Fenster aus und laden Sie es

## Nur lokale Modelle verwenden

LM Studio kann auch **Cloud-Modelle** einbinden – zum Beispiel ChatGPT (OpenAI),
Claude (Anthropic) oder Gemini (Google). Solche Modelle schicken Ihre Daten **ins
Internet**. Das widerspricht dem ganzen Zweck dieses Programms.

Der Agent hilft Ihnen dabei: Er blendet Modelle aus, deren **Name** nach einem
Cloud-Modell aussieht. Findet er kein anderes Modell, stoppt er.

> **Das ist keine Garantie.** Der Agent prüft nur den Namen. Ein Cloud-Modell mit
> unauffälligem Namen erkennt er nicht. Achten Sie deshalb selbst darauf, dass nur
> lokale Modelle geladen sind.

**Unsere Empfehlung:**

- Nur Modelle laden, die als lokale Dateien (GGUF) auf Ihrem Computer liegen
- Keine Verbindungen zu OpenAI, Anthropic, Google o. ä. aktivieren

## Den lokalen Server starten

1. Klicken Sie links auf **„Model Server"**
2. Schalten Sie oben den Schalter **„Status: Stopped"** ein – der Server startet
3. Notieren Sie sich die Adresse – in der Regel `http://localhost:1234`

Die Einstellungen des Servers finden Sie daneben unter **„Server Settings"**.

> **Hinweis:** Die Bezeichnungen stammen aus LM Studio für Mac mit deutscher Oberfläche
> (Stand 22.12.2026). Je nach Version und Sprache können sie bei Ihnen anders heißen.

> **Wichtig:** LM Studio muss laufen, solange Sie den Agenten benutzen.

```{=typst}
#pagebreak()
```

# Schritt 2 – Den Agenten installieren

Sie brauchen die Programmdateien des Agenten (als Ordner auf Ihrem Computer).
Außerdem muss **Python 3.10 oder neuer** installiert sein. Falls nicht:
laden Sie es von **https://www.python.org/downloads/** und installieren Sie es.

## Installation per Skript

**Windows:**

1. Öffnen Sie den Ordner des Agenten
2. Doppelklicken Sie auf **`install.bat`**
3. Warten Sie, bis „Installation abgeschlossen" erscheint

**macOS:**

1. Öffnen Sie das Programm **„Terminal"**
2. Tippen Sie `cd ` (mit Leerzeichen) und ziehen Sie den Agenten-Ordner ins
   Terminal-Fenster, dann **Enter**
3. Tippen Sie `./install.sh` und **Enter**
4. Warten Sie, bis „Installation abgeschlossen" erscheint

Das Skript richtet alles automatisch ein. Diesen Schritt müssen Sie nur **einmal**
ausführen.

```{=typst}
#pagebreak()
```

# Schritt 3 – Den Agenten starten

**Windows** – im Agenten-Ordner nacheinander ausführen:

```
venv\Scripts\activate.bat
python agent.py
```

**macOS** – im Terminal (im Agenten-Ordner):

```
source venv/bin/activate
python3 agent.py
```

Wenn alles funktioniert, erscheint zuerst eine **Modellauswahl**:

```
Pseudonymisierungs-Agent gestartet

Verfuegbare Modelle in LM Studio:
  1) google/gemma-3-4b  (Default)
  2) qwen2.5-7b-instruct
Wahl [Enter = google/gemma-3-4b]:
```

Drücken Sie einfach **Enter** für das vorgeschlagene Modell, oder tippen Sie die Nummer
eines anderen Modells. Wählen Sie ein Modell, das zu Ihrem Arbeitsspeicher passt –
größere Modelle brauchen mehr RAM.

> **Hinweis:** Modelle mit bekannten Cloud-Namen werden ausgeblendet. Prüfen Sie trotzdem,
> dass Sie ein lokales Modell wählen (siehe „Nur lokale Modelle verwenden").

Danach erscheint:

```
LM Studio erreichbar - Modell: google/gemma-3-4b
Ueberwache input_docs/ ...
```

Das Fenster bleibt offen. Der Agent wartet jetzt auf Dokumente.

> Erscheint stattdessen „LM Studio ist nicht erreichbar"? Dann läuft der Server
> nicht. Zurück zu Schritt 1 und den Server unter „Model Server" starten.

```{=typst}
#pagebreak()
```

# Schritt 4 – Ein Dokument pseudonymisieren

1. Legen Sie Ihr Originaldokument in den Ordner **`input_docs/`**
2. Der Agent erkennt die Datei automatisch (nach wenigen Sekunden)
3. Im Fenster sehen Sie den Fortschritt
4. Das fertige, pseudonymisierte Dokument finden Sie im Ordner **`output_docs/`**
5. Ihr Originaldokument wird automatisch nach **`processed/`** verschoben
   (es bleibt also erhalten)

## Welche Dateien funktionieren?

| Format | Beispiel |
|:-------|:---------|
| Textdateien | `.txt` |
| Word-Dokumente | `.docx` |
| PDF-Dateien | `.pdf` |
| Excel-Tabellen | `.xlsx` |
| E-Mails | `.eml`, `.msg` |

> **Hinweis zu E-Mail-Anhängen:** Anhänge (PDFs, Word, Bilder) innerhalb einer E-Mail werden **nicht** automatisch mitverarbeitet. Wenn Sie Anhänge pseudonymisieren möchten, speichern Sie diese separat ab und legen Sie sie ebenfalls in `input_docs/`.

```{=typst}
#pagebreak()
```

# Den Agenten beenden

Drücken Sie im Fenster **`Strg + C`** (macOS: `Ctrl + C`).
Der Agent zeigt zum Abschluss eine Bilanz: wie viele Daten er ersetzt hat sowie drei
Kontrollzeilen – echte Fehler, Zellen und E-Mail-Kopfzeilen mit Fallback und Absätze mit
Fallback (siehe Abschnitt „Selbstkontrolle des Agenten").

# Der Agent löscht die Protokolle von LM Studio

LM Studio schreibt mit, welche Texte es verarbeitet. In diesen Protokollen („Server-Logs")
kann der **Originaltext Ihrer Dokumente** stehen. Der Agent löscht sie deshalb beim Start,
nach jedem Dokument und beim Beenden.

Das ist die **zweite Absicherung**. Schalten Sie zuerst das Mitschreiben in LM Studio ab:

1. Klicken Sie links auf **„Model Server"**
2. Öffnen Sie unten bei **„Server Logs"** das Menü mit den **drei Punkten**
3. Schalten Sie **„Redact Content"** ein
4. Stellen Sie **„Dateiprotokol…“** (in der App abgeschnitten, englisch „File Logging Mode")
   auf **„AUS"**
5. Schalten Sie **„Ausführliche Protokollierung"** (englisch „Verbose Logging") aus
6. Schalten Sie **„Log Incoming Tokens"** aus

Je nach Version und Sprache können die Namen abweichen.

> **Wichtig:** Der Agent löscht auch Protokolle, die durch andere Nutzung von LM Studio
> entstanden sind. Wie Sie das Löschen abschalten, steht in der README unter
> „LM-Studio-Logs werden gelöscht".

# Wichtiger Hinweis zur Sorgfalt

Die KI übersieht manchmal Stellen – **ohne Warnung**. **Prüfen Sie jedes pseudonymisierte
Dokument vollständig**, bevor Sie es weitergeben. Denken Sie auch an die Stellen, die das
Programm nicht bearbeitet (siehe erster Abschnitt).

Der Agent ist absichtlich **vorsichtig**: Im Zweifel ersetzt er einen Namen lieber, als
ihn zu übersehen. Deshalb werden manchmal auch **öffentliche Stellen, Studienquellen oder
Plattformen** (z. B. IHK, Bitkom, KfW, LinkedIn) als `[FIRMA]` markiert, obwohl sie nicht
geheim sind. Das ist **kein Fehler** – Sie können solche Namen im fertigen Dokument von
Hand wieder einsetzen.

```{=typst}
#pagebreak()
```

# Selbstkontrolle des Agenten

Der Agent **prüft jede Antwort der KI noch einmal nach**. Manchmal „erfindet" die KI
einen falschen Platzhalter (z. B. `[BERUF]`) oder ersetzt etwas, das gar nicht persönlich
ist – etwa eine Abteilung wie „Vertrieb" oder eine Spalte wie „Jahr 1".

In so einem Fall **versucht es der Agent automatisch ein zweites Mal**, mit einer
strengeren Anweisung an die KI. Klappt auch das nicht, bleibt **Originaltext im
Ergebnis** stehen:

- **Im Fließtext:** Der **ORIGINALABSATZ steht komplett unverändert im Ergebnis** – mit
  allen Namen und Daten.
- **In Tabellen und E-Mail-Kopfzeilen** (Von, An, Cc, Betreff): Nur E-Mail-Adressen und Telefonnummern sind ersetzt. Namen und Firmen
  können noch im Klartext dastehen.

Der Agent zeigt dann direkt nach dem Dokument einen Kasten mit **„ACHTUNG"** und nennt die
Anzahl am Ende noch einmal.

> **Wichtig:** Geben Sie das Ergebnis **nicht weiter**, bevor Sie diese Stellen von Hand
> geprüft und korrigiert haben.

## Die Datei mit den Originalstellen

Welche Stellen betroffen sind, steht in der Datei **`pseudonymisierung_fallback.txt`**.

> **Achtung:** Diese Datei enthält **Klartext**, also echte Namen und Daten. **Löschen Sie
> sie nach der Prüfung und geben Sie sie nie weiter.**

# Hilfe bei Problemen

| Problem | Lösung |
|:--------|:-------|
| „LM Studio ist nicht erreichbar" | In LM Studio unter „Model Server" den Schalter „Status: Stopped" einschalten |
| „Keine lokalen Modelle gefunden" | In LM Studio ein lokales (GGUF-)Modell laden, kein Cloud-Modell |
| Datei landet im Ordner `fehler/` | Datei ist beschädigt – Original prüfen |
| „ACHTUNG: … enthaelt noch Originaltext" | Stellen aus `pseudonymisierung_fallback.txt` von Hand prüfen, danach die Datei löschen |
| Öffentliche Institution/Quelle als `[FIRMA]` ersetzt | So gewollt (Vorsicht) – Namen bei Bedarf manuell wieder einsetzen |
| „Datei gesperrt" | Dokument noch in Word/Excel offen – schließen |
| Klartext noch im Ergebnis | Stelle von Hand ersetzen |
