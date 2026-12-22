"""Offline-Tests fuer den Pseudonymisierungs-Agenten.

Ersetzt den LM-Studio-Client durch einen Stub, damit Format-Erkennung,
Modus-Wahl, XLSX-/EML-Verarbeitung, Regex-Vorfilter und der Zaehler
ohne erreichbares Modell geprueft werden koennen.

Aufruf:  python test_offline.py
Der echte End-to-End-Test mit LM Studio bleibt davon unberuehrt.
"""
import contextlib
import io
import re
import sys
import tempfile
from pathlib import Path

import agent


# --- Fake-LLM -------------------------------------------------------------
class _Msg:
    def __init__(self, content):
        self.content = content


class _Choice:
    def __init__(self, content):
        self.message = _Msg(content)


class _Resp:
    def __init__(self, content):
        self.choices = [_Choice(content)]


class _Completions:
    @staticmethod
    def create(model, messages, temperature):
        """Simuliert das Modell: Guard-Szenarien + Standard-Ersetzungen.

        Der 2. Versuch nutzt PROMPT_ANTWORT_STRIKT (erkennbar am Wort 'VERBOTEN'),
        sodass der Stub pro Versuch unterschiedlich antworten kann.
        """
        inhalt = messages[0]["content"]
        strikt = "VERBOTEN" in inhalt
        text = inhalt.split("Text:\n", 1)[1] if "Text:\n" in inhalt else inhalt
        zelle = text.strip()

        # --- Guard-Test-Szenarien (eindeutige Eingaben) ---
        if zelle == "Hans Beispiel":
            # 1. Versuch erfindet Token, 2. Versuch liefert gueltigen Platzhalter
            return _Resp("[NAME]" if strikt else "[BERUF]")
        if zelle == "Steuerberater":
            # beide Versuche erfinden ein Token -> Fallback
            return _Resp("[ROHGEWINN]" if strikt else "[BERUF]")
        if zelle == "Krankenkasse":
            # 2. Versuch wirft eine Exception -> Fallback
            if strikt:
                raise ConnectionError("Simulierter Verbindungsabbruch")
            return _Resp("[BERUF]")

        # --- Volltext-Guard-Szenarien (eindeutige Absaetze) ---
        if zelle == "Absatz mit Betrag":
            # 1. Versuch erfindet Token, 2. Versuch liefert gueltigen Text
            return _Resp("Betrag gezahlt" if strikt else "[BETRAG] gezahlt")
        if zelle == "Absatz Fallback":
            # beide Versuche erfinden Tokens -> Fallback auf Original
            return _Resp("[KMU]" if strikt else "[BETRAG]")
        if zelle == "Absatz Exception":
            # 2. Versuch wirft Exception -> Fallback auf Original
            if strikt:
                raise ConnectionError("Simulierter Verbindungsabbruch")
            return _Resp("[BETRAG]")

        # --- Standardverhalten (uebrige Tests) ---
        ergebnis = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", text)
        ergebnis = ergebnis.replace("Max Mustermann", "[NAME]")
        ergebnis = ergebnis.replace("Erika Musterfrau", "[NAME]")
        ergebnis = ergebnis.replace("Musterfirma GmbH", "[FIRMA]")
        return _Resp(ergebnis)


class _Chat:
    completions = _Completions()


class _FakeClient:
    chat = _Chat()

    class models:
        @staticmethod
        def list():
            return []


agent.client = _FakeClient()


# --- Test-Infrastruktur ---------------------------------------------------
_ergebnisse = []


def pruefe(bedingung, beschreibung):
    status = "PASS" if bedingung else "FAIL"
    _ergebnisse.append((status, beschreibung))
    print(f"  [{status}] {beschreibung}")


def lese(pfad):
    return Path(pfad).read_text(encoding="utf-8")


# --- Tests ----------------------------------------------------------------
def test_verbindung():
    print("\n# Verbindungspruefung")
    try:
        agent.pruefe_verbindung()
        pruefe(True, "pruefe_verbindung() laeuft mit erreichbarem (Stub-)Client durch")
    except Exception as e:  # noqa: BLE001
        pruefe(False, f"pruefe_verbindung() warf {e}")


def test_txt(arbeit):
    print("\n# TXT -> Volltext-Modus")
    quelle = arbeit / "input" / "kunde.txt"
    quelle.write_text("Kontakt: Max Mustermann, max@test.de", encoding="utf-8")
    agent.verarbeite_datei(quelle)
    out = arbeit / "output" / "kunde_pseudonymisiert.txt"
    pruefe(out.exists(), "TXT-Ausgabe als .txt gespeichert (natives Format)")
    inhalt = lese(out)
    pruefe("[NAME]" in inhalt and "[EMAIL]" in inhalt, "Name und E-Mail ersetzt")
    pruefe("Max Mustermann" not in inhalt, "Klarname nicht mehr im Output")
    pruefe((arbeit / "processed" / "kunde.txt").exists(), "Original nach processed/ verschoben")


def test_docx_volltext(arbeit):
    print("\n# DOCX (einfach) -> Volltext-Modus")
    from docx import Document
    quelle = arbeit / "input" / "brief.docx"
    doc = Document()
    doc.add_paragraph("Sehr geehrter Herr Max Mustermann,")
    doc.add_paragraph("wir melden uns bei max@test.de.")
    doc.save(quelle)
    agent.verarbeite_datei(quelle)
    out = arbeit / "output" / "brief_pseudonymisiert.docx"
    pruefe(out.exists(), "DOCX-Ausgabe gespeichert")
    text = "\n".join(p.text for p in Document(out).paragraphs)
    pruefe("[NAME]" in text, "Name im DOCX-Volltext ersetzt")


def test_docx_tabelle(arbeit):
    print("\n# DOCX mit Tabelle -> Tabellen-Modus")
    from docx import Document
    quelle = arbeit / "input" / "tabelle.docx"
    doc = Document()
    doc.add_paragraph("Kundenliste:")
    tab = doc.add_table(rows=2, cols=2)
    tab.cell(0, 0).text = "Name"
    tab.cell(0, 1).text = "Kontakt"
    tab.cell(1, 0).text = "Max Mustermann"
    tab.cell(1, 1).text = "max@test.de"
    doc.save(quelle)
    agent.verarbeite_datei(quelle)
    out = arbeit / "output" / "tabelle_pseudonymisiert.docx"
    pruefe(out.exists(), "DOCX-Tabellen-Ausgabe gespeichert")
    erg = Document(out)
    zellen_text = "\n".join(
        z.text for t in erg.tables for r in t.rows for z in r.cells
    )
    pruefe("[NAME]" in zellen_text, "Name in Tabellenzelle pseudonymisiert (LLM-Pfad)")
    pruefe("[EMAIL]" in zellen_text, "E-Mail in Tabellenzelle pseudonymisiert (Regex-Vorfilter)")
    pruefe("Max Mustermann" not in zellen_text, "Klarname nicht mehr in der Tabelle")


def test_xlsx(arbeit):
    print("\n# XLSX -> Tabellen-Modus")
    import openpyxl
    quelle = arbeit / "input" / "kunden.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws["A1"] = "Kunde"
    ws["B1"] = "Umsatz"
    ws["C1"] = "Doppelt"
    ws["A2"] = "Max Mustermann"
    ws["B2"] = 1000
    ws["C2"] = "=B2*2"
    ws["A3"] = "max@test.de"
    ws["B3"] = 2000
    ws["C3"] = "=B3*2"
    wb.save(quelle)
    agent.verarbeite_datei(quelle)
    out = arbeit / "output" / "kunden_pseudonymisiert.xlsx"
    pruefe(out.exists(), "XLSX-Ausgabe gespeichert")
    erg = openpyxl.load_workbook(out).active
    pruefe(erg["A2"].value == "[NAME]", "Namens-Zelle pseudonymisiert (LLM-Pfad)")
    pruefe(erg["A3"].value == "[EMAIL]", "E-Mail-Zelle pseudonymisiert (Regex-Vorfilter)")
    pruefe(erg["C2"].value == "=B2*2", "Formel C2 unveraendert erhalten")
    pruefe(erg["B2"].value == 1000, "Zahlenwert B2 unveraendert erhalten")


def test_eml(arbeit):
    print("\n# EML -> Volltext-Modus")
    quelle = arbeit / "input" / "anfrage.eml"
    quelle.write_text(
        "From: Max Mustermann <max@test.de>\n"
        "To: Erika Musterfrau <erika@test.de>\n"
        "Subject: Angebot\n"
        "\n"
        "Hallo, bitte ein Angebot fuer Musterfirma GmbH.\n",
        encoding="utf-8",
    )
    agent.verarbeite_datei(quelle)
    out = arbeit / "output" / "anfrage_pseudonymisiert.txt"
    pruefe(out.exists(), "EML-Ausgabe als .txt gespeichert")
    inhalt = lese(out)
    pruefe("[NAME]" in inhalt and "[EMAIL]" in inhalt, "Absender/Empfaenger pseudonymisiert")
    pruefe("[FIRMA]" in inhalt, "Firma im Body pseudonymisiert")
    pruefe("max@test.de" not in inhalt, "Klartext-Adresse nicht mehr im Output")


def test_beschaedigt(arbeit):
    print("\n# Beschaedigte Datei -> DateiBeschaedigt")
    quelle = arbeit / "input" / "kaputt.docx"
    quelle.write_text("das ist kein gueltiges docx", encoding="utf-8")
    try:
        agent.verarbeite_datei(quelle)
        pruefe(False, "verarbeite_datei() haette DateiBeschaedigt werfen muessen")
    except agent.DateiBeschaedigt:
        pruefe(True, "DateiBeschaedigt bei kaputter DOCX ausgeloest")
    except Exception as e:  # noqa: BLE001
        pruefe(False, f"falsche Ausnahme: {type(e).__name__}: {e}")


def test_guard_retry():
    print("\n# Guard: 1. Versuch verworfen, 2. Versuch gueltig")
    stat = agent.Statistik()
    vorher = agent.FALLBACK_ZAEHLER
    ergebnis = agent._anonymisiere_zelle("Hans Beispiel", stat)
    pruefe(ergebnis == "[NAME]", "2. Versuch liefert gueltigen Platzhalter -> uebernommen")
    pruefe(agent.FALLBACK_ZAEHLER == vorher, "kein Fallback gezaehlt (Retry erfolgreich)")


def test_guard_fallback():
    print("\n# Guard: beide Versuche verworfen -> Fallback + Log")
    stat = agent.Statistik()
    vorher = agent.FALLBACK_ZAEHLER
    ergebnis = agent._anonymisiere_zelle("Steuerberater", stat)
    pruefe(ergebnis == "Steuerberater", "Zelle auf Originalwert zurueckgesetzt")
    pruefe(agent.FALLBACK_ZAEHLER == vorher + 1, "Fallback-Zaehler erhoeht")
    log = lese(agent.FALLBACK_LOG)
    pruefe("Steuerberater" in log, "Eintrag in pseudonymisierung_fallback.txt")
    kein_fehler_eintrag = (not agent.FEHLER_LOG.exists()) or ("Steuerberater" not in lese(agent.FEHLER_LOG))
    pruefe(kein_fehler_eintrag, "kein Eintrag im technischen Fehler-Log")


def test_guard_retry_exception():
    print("\n# Guard: 2. Versuch wirft Exception -> Fallback")
    stat = agent.Statistik()
    vorher = agent.FALLBACK_ZAEHLER
    ergebnis = agent._anonymisiere_zelle("Krankenkasse", stat)
    pruefe(ergebnis == "Krankenkasse", "Zelle auf Originalwert zurueckgesetzt")
    pruefe(agent.FALLBACK_ZAEHLER == vorher + 1, "Fallback-Zaehler erhoeht")
    log = lese(agent.FALLBACK_LOG)
    pruefe("ConnectionError" in log, "Exception-Typ im Fallback-Log vermerkt")


def test_volltext_guard_retry():
    print("\n# Volltext-Guard: 1. Versuch verworfen, 2. Versuch gueltig")
    stat = agent.Statistik()
    vorher = agent.FALLBACK_ABSATZ_ZAEHLER
    ergebnis = agent._anonymisiere_absatz("Absatz mit Betrag", stat)
    pruefe(ergebnis == "Betrag gezahlt", "2. Versuch (gueltig) wird verwendet")
    pruefe(agent.FALLBACK_ABSATZ_ZAEHLER == vorher, "kein Absatz-Fallback (Retry erfolgreich)")


def test_volltext_guard_fallback():
    print("\n# Volltext-Guard: beide Versuche verworfen -> Original unveraendert")
    stat = agent.Statistik()
    vorher = agent.FALLBACK_ABSATZ_ZAEHLER
    ergebnis = agent._anonymisiere_absatz("Absatz Fallback", stat)
    pruefe(ergebnis == "Absatz Fallback", "Original-Absatz unveraendert zurueckgegeben")
    pruefe(agent.FALLBACK_ABSATZ_ZAEHLER == vorher + 1, "Absatz-Fallback-Zaehler erhoeht")
    log = lese(agent.FALLBACK_LOG)
    pruefe("Absatz Fallback" in log, "Eintrag in pseudonymisierung_fallback.txt")
    pruefe("unveraendert belassen" in log, "Hinweis 'Volltext-Absatz unveraendert belassen' geloggt")


def test_fallback_warnung(arbeit):
    print("\n# Fallback: deutliche Warnung beim Dokument")

    def verarbeite(name, text):
        quelle = arbeit / "input" / name
        quelle.write_text(text, encoding="utf-8")
        puffer = io.StringIO()
        with contextlib.redirect_stdout(puffer):
            agent.verarbeite_datei(quelle)
        return puffer.getvalue()

    ausgabe = verarbeite("fallback.txt", "Hallo Max Mustermann\n\nAbsatz Fallback")
    pruefe("ACHTUNG" in ausgabe and "1 x ORIGINALABSATZ" in ausgabe,
           "Warnung nennt den stehen gebliebenen ORIGINALABSATZ")
    pruefe("KLARTEXT" in ausgabe, "Warnung: Fallback-Datei enthaelt Klartext")
    pruefe("Tabellenzelle" not in ausgabe, "keine Zellen-Warnung ohne Zellen-Fallback")
    ausgabe = verarbeite("sauber.txt", "Hallo Max Mustermann")
    pruefe("ACHTUNG" not in ausgabe, "naechstes Dokument ohne Fallback: keine Warnung")

    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        agent._warne_fallback("x.xlsx", 0, 2)
    pruefe("2 x Tabellenzelle" in puffer.getvalue() and "ORIGINALABSATZ" not in puffer.getvalue(),
           "Zellen-Fallback: Warnung, dass Namen stehen bleiben koennen")


def test_volltext_guard_retry_exception():
    print("\n# Volltext-Guard: 2. Versuch wirft Exception -> Original unveraendert")
    stat = agent.Statistik()
    vorher = agent.FALLBACK_ABSATZ_ZAEHLER
    ergebnis = agent._anonymisiere_absatz("Absatz Exception", stat)
    pruefe(ergebnis == "Absatz Exception", "Original-Absatz unveraendert zurueckgegeben")
    pruefe(agent.FALLBACK_ABSATZ_ZAEHLER == vorher + 1, "Absatz-Fallback-Zaehler erhoeht")
    log = lese(agent.FALLBACK_LOG)
    pruefe("ConnectionError" in log, "Exception-Typ im Fallback-Log vermerkt")


class _FakeStdin(io.StringIO):
    """Simulierte Tastatureingabe, damit kein Test auf ein echtes Terminal wartet."""

    def __init__(self, eingabe="", terminal=False):
        super().__init__(eingabe)
        self._terminal = terminal

    def isatty(self):
        return self._terminal


@contextlib.contextmanager
def simulierte_eingabe(eingabe="", terminal=False):
    """Ersetzt sys.stdin; stellt das Original auch bei Fehlern wieder her."""
    original = sys.stdin
    sys.stdin = _FakeStdin(eingabe, terminal)
    try:
        yield
    finally:
        sys.stdin = original


def test_cloud_modell_erkennung():
    print("\n# Cloud-Schutz: Cloud-Modelle werden ausgeblendet")
    original = agent._verfuegbare_modelle
    agent._verfuegbare_modelle = lambda: ["google/gemma-3-4b", "gpt-4o", "claude-3-5-sonnet"]
    try:
        puffer = io.StringIO()
        with simulierte_eingabe(), contextlib.redirect_stdout(puffer):
            gewaehlt = agent.waehle_modell()  # nicht-interaktiv -> Default nach Filterung
        ausgabe = puffer.getvalue()
    finally:
        agent._verfuegbare_modelle = original
    pruefe(gewaehlt == "google/gemma-3-4b", "nur lokales Modell wird gewaehlt")
    pruefe("ausgeblendet" in ausgabe, "Hinweis-Block fuer ausgeblendete Modelle erscheint")
    pruefe("gpt-4o" in ausgabe and "claude-3-5-sonnet" in ausgabe, "Cloud-Modelle im Hinweis genannt")


def test_modellauswahl_im_terminal():
    print("\n# Modellauswahl im (simulierten) Terminal")
    orig_modelle, orig_model = agent._verfuegbare_modelle, agent.MODEL
    orig_flag = agent.MODELL_BEIM_START_WAEHLEN
    agent._verfuegbare_modelle = lambda: ["lokal-a", "gpt-4o", "lokal-b"]
    agent.MODEL = "lokal-a"
    agent.MODELL_BEIM_START_WAEHLEN = True

    def waehle(eingabe):
        with simulierte_eingabe(eingabe, terminal=True), \
                contextlib.redirect_stdout(io.StringIO()):
            return agent.waehle_modell()

    try:
        pruefe(waehle("\n") == "lokal-a", "Enter waehlt den Default")
        pruefe(waehle("2\n") == "lokal-b", "Zahl waehlt aus der Liste ohne Cloud-Modelle")
        pruefe(waehle("99\n") == "lokal-a", "ungueltige Zahl faellt auf den Default zurueck")
    finally:
        agent._verfuegbare_modelle, agent.MODEL = orig_modelle, orig_model
        agent.MODELL_BEIM_START_WAEHLEN = orig_flag


def test_keine_lokalen_modelle():
    print("\n# Cloud-Schutz: keine lokalen Modelle -> harter Stopp")
    original = agent._verfuegbare_modelle
    agent._verfuegbare_modelle = lambda: ["gpt-4o", "claude-3-5-sonnet"]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            agent.waehle_modell()
        pruefe(False, "haette mit sys.exit(1) abbrechen muessen")
    except SystemExit as e:
        pruefe(e.code == 1, "harter Stopp mit Exit-Code 1")
    finally:
        agent._verfuegbare_modelle = original


def test_config_model_ist_cloud():
    print("\n# Cloud-Schutz: hartkodiertes Cloud-MODEL -> harter Stopp")
    orig_flag = agent.MODELL_BEIM_START_WAEHLEN
    orig_model = agent.MODEL
    agent.MODELL_BEIM_START_WAEHLEN = False
    agent.MODEL = "gpt-4o"
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            agent.waehle_modell()
        pruefe(False, "haette mit sys.exit(1) abbrechen muessen")
    except SystemExit as e:
        pruefe(e.code == 1, "harter Stopp mit Exit-Code 1")
    finally:
        agent.MODELL_BEIM_START_WAEHLEN = orig_flag
        agent.MODEL = orig_model


def test_strikte_prompts():
    print("\n# Strikte Prompts enthalten ihre Zusatzregeln")
    # Sie entstehen per .replace(); passt der Suchtext nicht mehr, blieben sie
    # unbemerkt identisch zum normalen Prompt.
    for name in ("PROMPT_VOLLTEXT", "PROMPT_ANTWORT"):
        normal, strikt = getattr(agent, name), getattr(agent, name + "_STRIKT")
        pruefe("VERBOTEN" not in normal and "VERBOTEN" in strikt,
               f"{name}_STRIKT unterscheidet sich vom normalen Prompt")
        pruefe(strikt.endswith("\nText:\n"), f"{name}_STRIKT endet mit dem Text-Marker")


def test_regex_vorfilter():
    print("\n# Regex-Vorfilter")
    neu, treffer = agent._regex_vorfilter("Mail a@b.de Tel +49 170 1234567")
    pruefe("[EMAIL]" in neu and "[TELEFON]" in neu, "E-Mail und Telefon per Regex erkannt")
    pruefe(treffer == 2, f"genau 2 Regex-Treffer (war {treffer})")
    neu2, treffer2 = agent._regex_vorfilter("Jahr 2019, Wert 42")
    pruefe(treffer2 == 0, "kurze Zahlen (Jahr/Wert) nicht als Telefon erkannt")


@contextlib.contextmanager
def agent_werte(**werte):
    """Setzt Werte im Agenten-Modul und stellt sie danach wieder her."""
    alt = {name: getattr(agent, name) for name in werte}
    for name, wert in werte.items():
        setattr(agent, name, wert)
    try:
        yield
    finally:
        for name, wert in alt.items():
            setattr(agent, name, wert)


def log_ordner(wurzel, name="server-logs"):
    """Legt einen kuenstlichen LM-Studio-Log-Ordner mit drei Logdateien an."""
    basis = wurzel / name
    (basis / "2026-11").mkdir(parents=True)
    (basis / "2026-12").mkdir()
    for rel in ("alt.log", "2026-11/2026-11-30.1.log", "2026-12/2026-12-01.1.log"):
        (basis / rel).write_text("Rohtext", encoding="utf-8")
    return basis


def loesche_still():
    """Ruft das Loeschen auf; gibt (Anzahl, Ausgabe) zurueck."""
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        anzahl = agent.loesche_lmstudio_logs()
    return anzahl, puffer.getvalue()


def melde_still():
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        agent.melde_log_bereinigung()
    return puffer.getvalue()


def test_logs_loeschen(arbeit):
    print("\n# LM-Studio-Logs: nur *.log im Log-Ordner loeschen")
    basis = log_ordner(arbeit / "logs1")
    behalten = [basis / "notiz.txt", basis / "2026-12" / "notiz.txt",
                basis / "anderer-ordner" / "fremd.log",
                basis / "2026-12" / "tiefer" / "fremd.log",
                arbeit / "logs1" / "daneben.log"]
    for datei in behalten:
        datei.parent.mkdir(parents=True, exist_ok=True)
        datei.write_text("bleibt", encoding="utf-8")
    with agent_werte(LM_STUDIO_LOG_DIR=basis):
        anzahl, _ = loesche_still()
        pruefe(anzahl == 3, f"genau die 3 Logdateien geloescht (war {anzahl})")
        pruefe(all(d.exists() for d in behalten), "andere Dateien und Ordner bleiben erhalten")
        pruefe((basis / "2026-12").is_dir(), "Monatsordner bleibt bestehen")
        pruefe(loesche_still() == (0, ""), "zweiter Aufruf: nichts zu tun, keine Ausgabe")
    with agent_werte(LM_STUDIO_LOG_DIR=arbeit / "fehlt" / "server-logs"):
        pruefe(loesche_still() == (0, ""), "fehlender Log-Ordner ist kein Fehler")


def test_logs_symlinks(arbeit):
    print("\n# LM-Studio-Logs: Symlinks werden nicht verfolgt")
    basis = log_ordner(arbeit / "logs2")
    fremd = arbeit / "fremd"
    fremd.mkdir()
    (fremd / "fremd.log").write_text("bleibt", encoding="utf-8")
    try:
        (basis / "2026-10").symlink_to(fremd, target_is_directory=True)
        (basis / "link.log").symlink_to(fremd / "fremd.log")
        (arbeit / "logs2b").mkdir()
        (arbeit / "logs2b" / "server-logs").symlink_to(fremd, target_is_directory=True)
    except OSError:
        print("  (uebersprungen: Symlinks hier nicht erlaubt, z.B. Windows ohne Rechte)")
        return
    with agent_werte(LM_STUDIO_LOG_DIR=basis):
        anzahl, _ = loesche_still()
    pruefe(anzahl == 3 and (fremd / "fremd.log").exists(), "Ziel hinter Symlinks unberuehrt")
    pruefe((basis / "link.log").is_symlink(), "Symlink selbst bleibt stehen")
    with agent_werte(LM_STUDIO_LOG_DIR=arbeit / "logs2b" / "server-logs"):
        pruefe(loesche_still()[0] == 0 and (fremd / "fremd.log").exists(),
               "Symlink 'server-logs' auf einen anderen Ordner: nichts geloescht")


def test_logs_sperren(arbeit):
    print("\n# LM-Studio-Logs: falscher Ordner, abgeschaltet, anderes Geraet")
    falsch = log_ordner(arbeit / "logs3", name="Dokumente")
    with agent_werte(LM_STUDIO_LOG_DIR=falsch):
        pruefe(loesche_still()[0] == 0 and (falsch / "alt.log").exists(),
               "Ordner heisst nicht 'server-logs': nichts geloescht")
        meldung = melde_still()
        pruefe("WARNUNG" in meldung and "nichts geloescht" in meldung, "Warnung zum falschen Ordner")

    basis = log_ordner(arbeit / "logs4")
    with agent_werte(LM_STUDIO_LOG_DIR=basis, LM_STUDIO_LOGS_LOESCHEN=False):
        pruefe(loesche_still()[0] == 0 and (basis / "alt.log").exists(), "abgeschaltet: nichts geloescht")
        pruefe("abgeschaltet" in melde_still(), "Hinweis, dass das Loeschen abgeschaltet ist")
    with agent_werte(LM_STUDIO_LOG_DIR=basis, LM_STUDIO_URL="http://anderer-rechner:1234/v1"):
        pruefe(loesche_still()[0] == 0 and (basis / "alt.log").exists(), "anderes Geraet: nichts geloescht")
        meldung = melde_still()
        pruefe("anderen Geraet" in meldung and "NICHT geloescht" in meldung,
               "Warnung: Logs liegen auf dem anderen Geraet")

    for url, lokal in (("http://localhost:1234/v1", True), ("http://127.0.0.1:1234/v1", True),
                       ("http://[::1]:1234/v1", True), ("http://10.0.0.5:1234/v1", False),
                       ("http://localhost.example.com/v1", False),
                       ("http://127.0.0.1.example.com/v1", False)):
        pruefe(agent._ist_lokale_adresse(url) == lokal, f"{url} -> {'lokal' if lokal else 'nicht lokal'}")


def test_logs_gesperrte_datei(arbeit):
    print("\n# LM-Studio-Logs: gesperrte Datei -> Warnung statt Absturz")
    basis = log_ordner(arbeit / "logs5")
    original = Path.unlink

    def unlink(self, *args, **kwargs):
        if self.name == "alt.log":
            raise PermissionError("simuliert: von LM Studio geoeffnet")
        return original(self, *args, **kwargs)

    Path.unlink = unlink
    try:
        with agent_werte(LM_STUDIO_LOG_DIR=basis):
            anzahl, ausgabe = loesche_still()
    finally:
        Path.unlink = original
    pruefe(anzahl == 2, "uebrige Logs trotzdem geloescht")
    pruefe("WARNUNG" in ausgabe and "alt.log" in ausgabe, "gesperrte Datei wird genannt")


def test_logs_im_ablauf(arbeit):
    print("\n# LM-Studio-Logs: Start, nach jedem Dokument, Beenden")
    basis = log_ordner(arbeit / "logs6")
    eingang = arbeit / "input_ablauf"
    eingang.mkdir()
    for name in ("a_gut.txt", "b_kaputt.txt"):
        (eingang / name).write_text("Kontakt: Max Mustermann", encoding="utf-8")
    log = basis / "2026-12" / "neu.log"
    vorher = []                     # Log beim Beginn jedes Schritts noch vorhanden?

    def verarbeite(pfad):
        vorher.append(log.exists() or (basis / "alt.log").exists())
        log.write_text("Rohtext", encoding="utf-8")     # LM Studio schreibt mit
        if pfad.name.startswith("b_"):
            raise ValueError("simulierter Fehler")

    class Zeit:                     # Ende nach dem ersten Durchlauf, wie Strg + C
        time = staticmethod(agent.time.time)
        strftime = staticmethod(agent.time.strftime)

        @staticmethod
        def sleep(_sekunden):
            vorher.append(log.exists())
            log.write_text("Nachzuegler", encoding="utf-8")
            raise KeyboardInterrupt

    puffer = io.StringIO()
    with agent_werte(LM_STUDIO_LOG_DIR=basis, INPUT_DIR=eingang, verarbeite_datei=verarbeite,
                     time=Zeit, waehle_modell=lambda: "test-modell",
                     MODEL=agent.MODEL, FEHLER_ZAEHLER=agent.FEHLER_ZAEHLER), \
            contextlib.redirect_stdout(puffer):
        agent.main()
    ausgabe = puffer.getvalue()
    pruefe(vorher[:1] == [False], "beim Start geloescht")
    pruefe(vorher[1:] == [False, False], "nach jedem Dokument geloescht, auch nach einem Fehler")
    pruefe(not log.exists(), "beim Beenden geloescht")
    pruefe("ORIGINALABSATZ" in ausgabe and "nach der Pruefung loeschen" in ausgabe,
           "Bilanz warnt vor Originaltext und vor der Klartext-Datei")
    hinweis = ausgabe.find("auch Logs anderer LM-Studio-Nutzung")
    pruefe(0 <= hinweis < ausgabe.find("LM-Studio-Logs geloescht:"),
           "Hinweis erscheint VOR dem ersten Loeschen")

    log.write_text("Rohtext", encoding="utf-8")

    def nicht_erreichbar():
        log.write_text("Rohtext", encoding="utf-8")
        raise agent.LLMNichtErreichbar("simuliert")

    with agent_werte(LM_STUDIO_LOG_DIR=basis, INPUT_DIR=eingang,
                     pruefe_verbindung=nicht_erreichbar), \
            contextlib.redirect_stdout(io.StringIO()):
        agent.main()
    pruefe(not log.exists(), "auch geloescht, wenn der Agent vorzeitig endet")


def test_lock_erkennung(arbeit):
    print("\n# Lock-Erkennung")
    datei = arbeit / "input" / "offen.docx"
    datei.write_text("inhalt", encoding="utf-8")
    pruefe(not agent.ist_gesperrt(datei), "Datei ohne Lockdatei gilt als frei")
    lock = arbeit / "input" / "~$offen.docx"
    lock.write_text("", encoding="utf-8")
    pruefe(agent.ist_gesperrt(datei), "Datei mit '~$'-Lockdatei gilt als gesperrt")
    lock.unlink()


def main():
    arbeit = Path(tempfile.mkdtemp(prefix="anon_test_"))
    for unterordner in ("input", "output", "processed", "fehler"):
        (arbeit / unterordner).mkdir()

    # Agent auf das temporaere Arbeitsverzeichnis umlenken
    agent.OUTPUT_DIR = arbeit / "output"
    agent.PROCESSED_DIR = arbeit / "processed"
    agent.FEHLER_DIR = arbeit / "fehler"
    agent.FEHLER_LOG = arbeit / "pseudonymisierung_fehler.txt"
    agent.FALLBACK_LOG = arbeit / "pseudonymisierung_fallback.txt"

    # Nie die echten LM-Studio-Logs anfassen - unabhaengig von der lokalen .env.
    agent.LM_STUDIO_LOG_DIR = arbeit / "server-logs"
    agent.LM_STUDIO_LOGS_LOESCHEN = True
    agent.LM_STUDIO_URL = "http://localhost:1234/v1"

    print(f"Arbeitsverzeichnis: {arbeit}")

    test_verbindung()
    test_regex_vorfilter()
    test_strikte_prompts()
    test_lock_erkennung(arbeit)
    test_txt(arbeit)
    test_docx_volltext(arbeit)
    test_docx_tabelle(arbeit)
    test_xlsx(arbeit)
    test_eml(arbeit)
    test_beschaedigt(arbeit)
    test_guard_retry()
    test_guard_fallback()
    test_guard_retry_exception()
    test_volltext_guard_retry()
    test_volltext_guard_fallback()
    test_fallback_warnung(arbeit)
    test_volltext_guard_retry_exception()
    test_cloud_modell_erkennung()
    test_modellauswahl_im_terminal()
    test_keine_lokalen_modelle()
    test_logs_loeschen(arbeit)
    test_logs_symlinks(arbeit)
    test_logs_sperren(arbeit)
    test_logs_gesperrte_datei(arbeit)
    test_logs_im_ablauf(arbeit)
    test_config_model_ist_cloud()

    bestanden = sum(1 for s, _ in _ergebnisse if s == "PASS")
    gesamt = len(_ergebnisse)
    print(f"\n{'=' * 50}")
    print(f"Ergebnis: {bestanden}/{gesamt} Pruefungen bestanden")
    print(f"Session-Zaehler gesamt: {agent.SESSION_STAT.summe()} Ersetzungen")
    print("=" * 50)
    sys.exit(0 if bestanden == gesamt else 1)


if __name__ == "__main__":
    main()
