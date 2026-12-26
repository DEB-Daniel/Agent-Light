<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo/logo-dunkel.svg">
  <img alt="Agent Light · Digital Engineering · DEB" src="docs/brand/logo/logo-hell.svg" width="360">
</picture>

[![CI](https://github.com/DEB-Daniel/Agent-Light/actions/workflows/ci.yml/badge.svg)](https://github.com/DEB-Daniel/Agent-Light/actions/workflows/ci.yml)

**Die Lampe neben deinem Monitor, die zeigt, wann dein KI-Agent dich braucht.**
Lila atmet sie, wenn Claude Code auf deine Freigabe wartet. Rot blitzt sie, wenn auf GitHub ein automatischer Test deines Codes fehlschlägt (der „Build“), und eine KI auf deinem eigenen Rechner erklärt dir, warum (im Simulator).

**[▶ Im Browser ausprobieren](https://deb-daniel.github.io/Agent-Light/simulator/)** (ohne Installation) · **[Projektseite](https://deb-daniel.github.io/Agent-Light/)** · **[Bauanleitung](docs/ANLEITUNG.md)** · **[Lern-Bausatz in 3 Stufen](https://github.com/DEB-Daniel/DEB-Agent-Light)** · [Notebooks](notebooks/)

Ein Bausatz zum Selbermachen zu Hause, gebaut von Studierenden des Studiengangs **[Digital Engineering (DEB)](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng)** der Hochschule Esslingen, Campus Göppingen. Elektronik, Firmware, Web-Schnittstellen und KI in einem Projekt, das man wirklich jeden Tag benutzt.

| Was du vorhast | Kosten | Zeit |
|---|---|---|
| Nur ausprobieren (Simulator, Notebooks) | 0 € | 2 bis 30 min |
| Lokale KI-Fehleranalyse mit [Ollama](https://ollama.com) | 0 € | 15 min, ca. 2 bis 5 GB Download |
| Echtes Licht: ESP32 + LED-Ring, [im Browser flashen](https://deb-daniel.github.io/Agent-Light/flash/) | ca. 15 bis 30 € | ein Abend + Lieferzeit |
| Ein KI-Agent im Terminal: Claude Code, Gemini CLI oder Codex CLI (ChatGPT) | Claude/ChatGPT: Abo, Gemini CLI: kostenlos, **optional** | 2 min |

Ohne Claude Code funktioniert alles andere trotzdem: Demo, Builds von GitHub, KI-Analyse, und jedes eigene Skript kann das Licht über `POST /events` steuern.

Gebaut mit KI: Das Projekt entsteht zusammen mit Claude Code, sichtbar in den Commits. Wie wir es gestalten: [Richtlinien](docs/GUIDELINES.md) · [Farben und Schrift](docs/brand/BRAND.md) · [Architektur-Canvas](docs/ARCHITECTURE_CANVAS.md).

## Lichtsprache

| Licht | Muster | Bedeutung | Quelle |
|---|---|---|---|
| Lila | atmet | Agent wartet auf dich (Frage / Freigabe) | Hook des Agenten |
| Rot | blitzt doppelt | Build kaputt | GitHub + KI |
| Grün | blitzt einmal, dann ruhig | Fertig: Agent fertig oder Build grün | Hook / GitHub |
| Gelb | Lauflicht | Build läuft | GitHub Actions |
| Lila | dunkles Lauflicht | Agent arbeitet | Hook des Agenten |
| Blau | steht still, ganz schwach | Ruhe, nichts zu tun | – |
| Weiß | blinkt / atmet | Keine Verbindung: blinkt = kein WLAN, atmet = PC nicht gefunden | Lampe |

Leuchten mehrere Dinge gleichzeitig, gewinnt das oberste. Lila ist immer der Agent. Warum es genau diese Farben sind, steht im [Farbplan](docs/FARBPLAN.md). Vergessen, was eine Farbe heißt? Handy seitlich an die Lampe halten: Der NFC-Tag öffnet die [Farbübersicht](https://deb-daniel.github.io/Agent-Light/nfc/). Zum Ausprobieren gibt es die [Lichtsprache auf der Projektseite](https://deb-daniel.github.io/Agent-Light/#h-licht) und den [Simulator](https://deb-daniel.github.io/Agent-Light/simulator/). Bleibt Lila nach einem Absturz stehen: im Simulator „Licht zurücksetzen“ (Taste 0), sonst geht es nach zwei Stunden von selbst aus.

Gestaltungsregeln: Lila gehört nur dem Agenten. Bewegung heißt „läuft“, ruhiges Licht heißt „Ergebnis“. Blinken nur, wenn du handeln musst. Muster statt nur Farbe, damit es auch bei Rot-Grün-Schwäche funktioniert.

## Architektur

```
Claude Code ─(HTTP-Hook)─┐
Gemini/Codex ─(Hook)─────┤─► bridge/  (Python, läuft auf dem PC) ─WebSocket─► ESP32 + LED-Ring
GitHub Actions ─(Poll)───┘      ├─► KI-Analyse: Ollama lokal (kostenlos) / Gemini / OpenAI / Claude
                                └─► simulator/  (Browser, gleiches Protokoll, zeigt die Erklärung)
```

Der Mikrocontroller zeigt nur an. Logik, Schlüssel und KI bleiben auf dem PC: Das hält die Firmware klein und das Projekt sicher.

| Ordner | Inhalt |
|---|---|
| [`protocol/`](protocol/schema.json) | Nachrichtenformat (JSON-Schema) |
| [`bridge/`](bridge/) | Statusmaschine, Hooks, GitHub-Polling, KI-Analyse, Tests |
| [`simulator/`](simulator/index.html) | Web-Vorschau der LED, ersetzt die Hardware beim Entwickeln |
| [`firmware/`](firmware/) | PlatformIO, ESP32-C3 (Ziel) und ESP8266, WS2812-Ring (Standard) oder einzelne RGB-LED |
| [`examples/`](examples/claude-settings.json) | Hook-Konfiguration für Claude Code |

## Schnellstart

Repo herunterladen ([ZIP](https://github.com/DEB-Daniel/Agent-Light/archive/refs/heads/main.zip) oder `git clone`), dann:

- **Windows:** `start.bat` doppelklicken
- **Linux/macOS:** `sh start.sh`

Beim ersten Mal richtet das Skript alles ein (1 bis 2 Minuten), danach öffnet sich der Simulator im Browser. Nötig ist [uv](https://docs.astral.sh/uv/getting-started/installation/) (holt sich Python selbst) oder [Python 3.11+](https://www.python.org/downloads/).

Für Fortgeschrittene, von Hand mit uv (so arbeiten wir auch im Studium):

```bash
uv sync                          # Python, Bridge, Tests und Jupyter in .venv
cd bridge && uv run agent-light  # http://localhost:8787 öffnet den Simulator
uv run pytest                    # alle Tests
```

Ohne uv geht auch `pip install -r bridge/requirements.txt` und `python -m agent_light` im Ordner `bridge/`.

Claude Code verbinden: `uv run python -m agent_light.install_hooks` (ohne uv: venv aktivieren, dann `python -m …`) trägt die Hooks ein (deine Einstellungen bleiben erhalten). Ab jetzt leuchtet der Simulator, sobald Claude arbeitet oder dich fragt. Für die kostenlose [Gemini CLI](https://github.com/google-gemini/gemini-cli): `--gemini` anhängen, für [Codex CLI](https://developers.openai.com/codex/cli) (ChatGPT): `--codex`. Alle drei nutzen dieselbe Lichtsprache.

Mit Lampe im WLAN: Firmware [im Browser flashen](https://deb-daniel.github.io/Agent-Light/flash/), WLAN dort eintragen, im Simulator auf „Erlauben“ klicken. Die Lampe findet die Bridge von selbst, kein Token abtippen. Einstellungen wie Repos und KI-Anbieter stehen in `bridge/.env` (Vorlage: `.env.example`).

Bonus: Claude kann das Licht auch selbst steuern, über MCP, eine Art Steckdose, mit der KI-Assistenten Werkzeuge benutzen. Den Befehl dafür (`claude mcp add …`) gibt `install_hooks` am Ende fertig aus, dann kann Claude dich mit lila Licht rufen, wenn es eine Entscheidung braucht.

Wie gut ist die KI? `uv run python -m agent_light.eval` legt ihr 20 typische Build-Fehler vor und zählt, wie oft sie die Ursache richtig erkennt. So lassen sich Modelle ehrlich vergleichen.

Kostenlose KI: [Ollama](https://ollama.com) installieren, `ollama pull qwen2.5:3b` (stärkerer PC: `qwen2.5:7b`, meist genauer), fertig. Kein API-Key (Zugangsschlüssel für einen Online-Dienst) nötig.

Hardware mit Schaltplänen für LED-Ring (Standard) und RGB-LED: siehe [Bauanleitung](docs/ANLEITUNG.md).

## Was hat das mit einem Studium zu tun?

Wer Agent Light baut, hat ein bisschen von allem gemacht, was im Studiengang Digital Engineering vorkommt:

| Im Projekt | Im Studium |
|---|---|
| Firmware für den ESP32, LED-Ring, Schaltplan | Elektrotechnik 1 und 2, Elektronik, Technische Informatik |
| Bridge in Python, WebSocket, Tests, CI | Informatik 1 und 2, Produktentwicklung 1 |
| KI-Fehleranalyse, Eval mit echten Zahlen | KI & Data Analytics 1, KI-Systeme |
| Gehäuse in CAD, 3D-Druck | Konstruieren und Entwerfen 1 und 2 |
| Lichtsprache, Farben, Bedienung | NutzerInnenverhalten |

Du willst dein Hobby zum Beruf machen? DEB ist zulassungsfrei, du schreibst dich direkt ein, ohne NC und ohne Auswahlverfahren. Der Bausatz zeigt dir vorher, ob DEB zu dir passt. Bring deine Lampe zum [Studieninfotag](https://www.hs-esslingen.de/studium/studienorientierung/studieninfotag) mit oder schick uns den Link zu deinem Repo.

**Digital Engineering (B.Eng.)** an der Hochschule Esslingen: 7 Semester mit Praxissemester, Campus Göppingen, Vertiefung in Informatik, Robotik oder Medizintechnik. Einschreibung fürs Wintersemester ab Ende April. Alles Aktuelle, Einschreibung und Studienberatung: **[Studiengang Digital Engineering](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng)**.

Fragen zum Projekt oder zum Studium? Schreib uns ein [Issue](https://github.com/DEB-Daniel/Agent-Light/issues), das ist ein Beitrag im Fragen-Bereich auf GitHub (kostenloses Konto nötig). Wir antworten.

## Entwicklung

Issues, Branches, Pull Requests und CI: siehe [CONTRIBUTING.md](CONTRIBUTING.md). Der Fahrplan steht in den [Meilensteinen](https://github.com/DEB-Daniel/Agent-Light/milestones).

Lizenz: [MIT](LICENSE). Du darfst alles benutzen, ändern und weitergeben.
