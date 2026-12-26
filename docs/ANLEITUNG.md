# Bauanleitung

In vier Schritten von „nichts“ zu „mein KI-Agent ruft mich mit Licht“, allein zu Hause. Schritt 1 bis 3 gehen ohne Hardware und ohne Geld.

| Schritt | Was | Zeit |
|---|---|---|
| 1 | Simulator ausprobieren | 2 min |
| 2 | Claude Code verbinden (optional) | 5 min |
| 3 | KI-Fehleranalyse mit Ollama | 15 min |
| 4 | Hardware: LED-Ring anschließen und flashen | ein Abend |

---

## 1. Simulator ausprobieren

Ohne Installation: die [Live-Demo](https://deb-daniel.github.io/Agent-Light/simulator/) öffnen und auf „Demo abspielen“ klicken.

Lokal mit Bridge: [uv](https://docs.astral.sh/uv/getting-started/installation/) installieren (Windows: `winget install astral-sh.uv`), es holt sich Python selbst. Alternativ [Python 3.11 oder neuer](https://www.python.org/downloads/) (Windows: „Add python.exe to PATH“ anhaken). Dann das Repo herunterladen, als [ZIP](https://github.com/DEB-Daniel/Agent-Light/archive/refs/heads/main.zip) oder mit `git clone https://github.com/DEB-Daniel/Agent-Light`, und starten:

- **Windows:** im entpackten Ordner auf `start.bat` doppelklicken
- **Linux/macOS:** im Terminal im Ordner `sh start.sh`

Beim ersten Mal wird eine Python-Umgebung eingerichtet (1 bis 2 Minuten), danach öffnet sich der Browser von selbst.

<details><summary>Lieber von Hand?</summary>

Mit uv:

```bash
cd Agent-Light
uv sync
cd bridge
uv run agent-light
```

Ohne uv:

```bash
cd Agent-Light/bridge
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m agent_light
```

Unter Windows heißt der Befehl manchmal `py` statt `python`.
</details>

Dann http://localhost:8787 öffnen. Oben rechts steht „mit Bridge verbunden“.

## 2. Claude Code verbinden (optional)

[Claude Code](https://claude.com/claude-code) braucht ein kostenpflichtiges Claude-Abo. Hast du keins, überspring diesen Schritt: Alles andere funktioniert trotzdem, und unten steht, wie du das Licht aus eigenen Skripten steuerst.

Claude Code kann bei jedem Schritt eine kleine Nachricht an die Bridge schicken (*Hooks*). Ein Befehl trägt sie ein (im Ordner `bridge/`; ohne uv: venv aktivieren und `uv run` weglassen):

```bash
uv run python -m agent_light.install_hooks
```

Das gilt für alle deine Projekte. Nur für eins: `--project "C:\Pfad\zu\deinem\Projekt"` anhängen. Unter Windows braucht es dafür [Git for Windows](https://git-scm.com/download/win), denn die Nachricht verschickt dessen Git Bash.

Deine bisherigen Einstellungen bleiben erhalten, vorher wird eine Sicherung `.bak` angelegt. Austragen geht mit `--remove`. Wer lieber selbst schaut: [`examples/claude-settings.json`](../examples/claude-settings.json) zeigt, was eingetragen wird.

Danach zählt jede Claude-Code-Sitzung auf diesem PC, im Terminal und in der Desktop-App. Sitzungen in der Cloud brauchen einen Umweg, siehe [Cloud-Sitzungen](#cloud-sitzungen-optional). Andere Rechner kommen nicht an. Läuft die Bridge nicht, arbeitet Claude Code normal weiter.

Test: Claude Code eine Aufgabe geben. Das Licht läuft gedimmt lila. Fragt Claude nach einer Erlaubnis, atmet es hell lila, und am Ende blitzt es grün. Alle Farben stehen im [Farbplan](FARBPLAN.md).

Hast du etwas erlaubt, atmet das Licht weiter, bis dieser Schritt fertig ist: Claude Code meldet das Erlauben selbst nicht.

**Gemini CLI statt Claude?** Geht auch, und [Gemini CLI](https://github.com/google-gemini/gemini-cli) ist mit Google-Konto kostenlos:

```bash
uv run python -m agent_light.install_hooks --gemini
```

Lila atmet dann, wenn Gemini um Erlaubnis für ein Werkzeug fragt. Brichst du die Frage mit Esc ab, meldet Gemini das nicht: Dann atmet das Licht weiter, bis du die nächste Aufgabe gibst oder im Simulator auf „Licht zurücksetzen“ klickst (Taste 0, für Skripte: `POST /reset`). Mehrere Agenten gleichzeitig sind kein Problem, jeder bekommt eine eigene Quelle.

**Codex CLI (ChatGPT)?** Geht genauso, [Codex CLI](https://developers.openai.com/codex/cli) läuft mit einem ChatGPT-Konto:

```bash
uv run python -m agent_light.install_hooks --codex
```

Danach Codex neu starten und einmal `/hooks` eingeben: Codex führt neue Hooks erst aus, wenn du sie dort freigibst. Lila atmet, wenn Codex um Erlaubnis fragt, Grün heißt fertig. Getestet ist das bisher nur mit nachgebauten Meldungen laut Codex-Doku, nicht mit der echten Codex CLI.

**Bonus:** Claude soll dich selbst rufen können, wenn es eine Entscheidung braucht:

```bash
claude mcp add --scope user agent-light -- "<Pfad zu Python>" -m agent_light.mcp_server
```

Den fertigen Befehl mit dem richtigen Python-Pfad gibt `install_hooks` am Ende aus: einfach kopieren. `--scope user` macht das Werkzeug in allen deinen Projekten verfügbar.

**Ohne Claude Code:** Jedes Programm kann das Licht steuern, zum Beispiel ein eigenes Skript, ein anderer Agent oder ein zeitgesteuerter Auftrag (Cronjob):

```bash
curl -X POST localhost:8787/events -H "Content-Type: application/json" \
     -d '{"source":"mein-skript","state":"agent_waiting","detail":"Kaffee ist fertig"}'
```

Unter Windows (PowerShell):

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8787/events -ContentType application/json `
  -Body '{"source":"mein-skript","state":"agent_waiting","detail":"Kaffee ist fertig"}'
```

Mit `"state":"idle"` geht es wieder aus. Alle Zustände stehen in [`states.py`](../bridge/agent_light/states.py).

### Cloud-Sitzungen (optional)

> **Getestet:** „arbeitet“, „wartet“ und „fertig“ kommen aus einem Cloud-Thread eines Projekts an der Lampe an.

Claude-Sitzungen auf claude.ai/code laufen nicht auf deinem PC. Sie melden sich deshalb über den kostenlosen Dienst [ntfy.sh](https://ntfy.sh), und deine Bridge holt die Meldungen dort ab. Von außen greift dabei niemand auf deinen PC zu.

**Was dabei nach draußen geht:** nur ein Wort und eine Zufallsnummer, zum Beispiel `wartet 3fa9c1d2`. Keine Texte, keine Titel, keine Projektnamen. ntfy speichert die Meldungen etwa 12 Stunden und sieht wie jeder Server die IP-Adressen. Wer deinen Kanalnamen kennt, kann mitlesen und falsche Zustände schicken. Er ist deshalb lang und zufällig und gehört nicht in ein Repo.

1. Im Ordner `bridge/` den geheimen Kanal und das Plugin anlegen:
   ```bash
   uv run python -m agent_light.sources.cloud
   ```
2. Bridge neu starten.
3. `bridge/cloud-einrichtung.txt` öffnen. Dort stehen die Einträge für deine Cloud-Umgebung auf claude.ai/code: eine Umgebungsvariable und, falls nötig, die erlaubte Domain `ntfy.sh`.
4. Auf [claude.ai/customize/plugins](https://claude.ai/customize/plugins) „Add“ und „Upload plugin“ wählen und `bridge/agent-light-cloud.zip` hochladen. Der Kanalname steht nicht in der Datei.

Beides gilt für neue Sitzungen. Das Plugin ist nötig, weil Projekt-Threads die Hooks aus Repos und vom eigenen PC nicht laden. Es landet auch in Claude Code auf deinem PC, tut dort ohne die Variable aber nichts.

Das Licht atmet lila, wenn Claude in der Cloud um Erlaubnis fragt oder dir eine Auswahl zeigt. Stellt es eine Frage nur im Text, blitzt es grün wie bei „fertig“. Grün kommt etwa 30 Sekunden später, damit kurze Zwischenschritte keine Meldungen verbrauchen. ntfy erlaubt 250 Meldungen am Tag pro IP-Adresse, deshalb wird nur gemeldet, wenn sich etwas ändert. Vermutlich teilen sich viele Cloud-Sitzungen eine Adresse, dann kann ntfy auch früher ablehnen. Abgelehnte Meldungen werden mit immer längeren Pausen nachgeholt (30 Sekunden bis 15 Minuten), solange die Cloud-Sitzung läuft.

Abschalten: das Plugin entfernen, die Einträge in der Cloud löschen und `AGENT_LIGHT_NTFY_TOPIC` in `bridge/.env` leeren.

## 3. KI-Fehleranalyse mit Ollama (kostenlos, lokal)

1. [Ollama](https://ollama.com) installieren, dann `ollama pull qwen2.5:3b` (ca. 2 GB).
2. In `bridge/` die Datei `.env.example` nach `.env` kopieren und eintragen:
   ```
   AGENT_LIGHT_REPOS=dein-name/dein-repo
   OLLAMA_MODEL=qwen2.5:3b
   ```
3. Bridge neu starten. Wird ein Build rot, holt die Bridge das Log, lässt es von der KI erklären und zeigt die Erklärung im Simulator.
4. Wie gut ist dein Modell? `uv run python -m agent_light.eval` prüft typische CI-Fehler und zeigt die Trefferquote.
   Zum Vergleich: `qwen2.5:7b` hat auf einem Laptop mit 4-GB-Grafikkarte 19 von 20 Fällen richtig erkannt (Dezember 2026) und braucht etwa 20 Sekunden pro Log, beim ersten Mal rund eine Minute. Für das kleinere `qwen2.5:3b` haben wir noch keine Messung.

> **Stärkerer PC?** `qwen2.5:7b` braucht ca. 5 GB, ist langsamer und sollte dafür öfter treffen. In `.env` `OLLAMA_MODEL=qwen2.5:7b` eintragen.
>
> **Laptop zu schwach oder zu wenig Platz?** Nimm das kostenlose Kontingent von Google Gemini: Schlüssel bei [Google AI Studio](https://aistudio.google.com/apikey) holen und in `.env` `AGENT_LIGHT_LLM=gemini` und `GEMINI_API_KEY=...` eintragen. Standard ist `gemini-3.5-flash-lite`, stärker und ebenfalls gratis ist `GEMINI_MODEL=gemini-helium`. Die Logs gehen dann allerdings an Google, und im kostenlosen Kontingent darf Google sie zum Verbessern seiner Produkte nutzen.
>
> **Kein eigenes Repo mit roten Builds?** Leg dir ein Test-Repo mit einem absichtlich kaputten Test an, oder probier die KI direkt mit `uv run python -m agent_light.eval` aus.

## 4. Hardware

### Teile

Standard ist der **Grove-LED-Ring** mit 20 LEDs: ein Stecker, kein Löten, er passt ins gedruckte Gehäuse. Die einzelne RGB-LED ist die Minimal-Variante ohne Gehäuse.

Hast du etwas schon zu Hause, musst du es nicht kaufen. Ein Board reicht, das Gehäuse hat für jedes eine Kassette.

| Teil | Anzahl | Amazon | Sonst | Achte auf |
|---|---|---|---|---|
| **Board A (empfohlen):** ESP32 30-Pin, USB-C | 1 | [ESP32 USB-C](https://www.amazon.de/dp/B0DB8CYQBS) | | ESP-WROOM-32, CH340C. Kein 38-Pin-Board, das passt nicht in die Kassette |
| **Board B:** Bambu Lab Multi-Function Controller Core (ESP32-C3) | 1 | | [Bambu Store](https://eu.store.bambulab.com/de/products/multi-function-controller-core-1pcs) | |
| **Board C:** D1 mini ESP8266, USB-C | 1 | [AZDelivery D1 Mini V4](https://www.amazon.de/-/en/AZDelivery-D1-Mini-Connection-Compatible/dp/B0D8WHG48C) | [BerryBase](https://www.berrybase.de/en/d1-mini-esp8266-development-board-usb-c) | Stiftleisten müssen gelötet werden |
| Seeed Grove RGB LED Ring, 20× WS2813 Mini | 1 | | [BerryBase](https://www.berrybase.de/en/seeed-grove-rgb-led-ring-20x-ws2813) | Grove-Kabel liegt bei |
| *alternativ zum Ring:* LED-Band WS2812B, 60 LED/m, 10 mm breit | 1 m | [BTF-Lighting IP30](https://www.amazon.de/BTF-LIGHTING-WS2812B-adressierbare-Streifen-NichtWasserdicht/dp/B01CDTED80) | | für den Band-Träger, 10 LEDs abschneiden. Kabel selbst anlöten oder Jumperkabel nehmen (hat man meist zu Hause) |
| Adapterkabel Grove → 4× Dupont-Buchse | 1 (5er-Pack) | [Seeed 5er-Pack](https://www.amazon.de/Bluetooth-Grove-4-polige-Buchse-Konvertierungskabel/dp/B01AD62W56) | [BerryBase](https://www.berrybase.de/seeed-grove-adapterkabel-4-pin-dupont-female-4-pin-grove-stecker-5er-pack) | verbindet Ring und Board ohne Löten |
| USB-C-Kabel | 1 | hast du wahrscheinlich | | muss **Daten** übertragen, nicht nur laden |
| *optional:* NFC-Sticker NTAG215, Ø 25 mm | 1 | [11er-Pack](https://amazon.de/NFC-Tag-NFC-Tag-Aufkleber-Speicher-kompatibel-NFC-Telefonen/dp/B07Q3763MT) | [BerryBase](https://www.berrybase.de/en/rfid/nfc-tags-ntag215-25mm-selbstklebend-weiss-10-stueck?c=88) | klebt innen an der Sockelwand |
| Gummifüße, rund, selbstklebend, Ø 10 × 3 mm | 4 | [Delock 50er-Pack](https://www.amazon.de/Delock-Gummif%C3%BC%C3%9Fe-selbstklebend-St%C3%BCck-schwarz/dp/B084K36TCJ) | | statt gedruckter TPU-Füße, passen in die Mulden im Boden |

**Minimal-Variante ohne Gehäuse:** RGB-LED mit gemeinsamer Kathode, 3 Widerstände 220 Ω, Steckbrett und Jumper-Kabel.

> Der 20er-Ring ist für alle drei Boards fertig eingestellt, auch auf der Flash-Seite im Browser. Ein kleinerer Ring leuchtet auch, für saubere Bewegungen trägst du seine LED-Anzahl in `lampe.ini` ein.

### Standard: LED-Ring

![Schaltplan LED-Ring](img/schaltplan-streifen.svg)

| Signal | ESP32 (30-Pin) | ESP32-C3 | ESP8266 (D1 mini) |
|---|---|---|---|
| Daten (DIN) | GPIO 4 (D4) | GPIO 7 | D2 (GPIO 4) |
| 5 V | VIN (5 V vom USB) | 5V / VBUS | 5V |
| GND | GND | GND | GND |

Auf die Beschriftung achten: Daten gehen in **DIN** (oder IN), nicht in DOUT. Bei 8 bis 12 LEDs über USB brauchst du keinen Kondensator. Die Firmware begrenzt den Strom der LEDs auf 700 mA (`strom_ma` in `lampe.ini`), damit reicht ein USB-3-Anschluss für den 20er-Ring. Startet das Board bei hellem Licht neu, liefert der Anschluss zu wenig Strom: anderen Anschluss nehmen oder in `lampe.ini` `strom_ma = 350` eintragen.

> Der ESP liefert 3,3 V auf der Datenleitung, der Ring erwartet eigentlich mehr. Mit kurzen Kabeln klappt das fast immer. Flackert es, hilft der 330-Ω-Widerstand vor DIN oder ein Pegelwandler (74AHCT125).

### Minimal-Variante: eine RGB-LED

![Schaltplan RGB-LED](img/schaltplan-rgb-led.svg)

| Signal | ESP32 (30-Pin) | ESP32-C3 | ESP8266 (D1 mini) |
|---|---|---|---|
| Rot | GPIO 25 | GPIO 3 | D6 (GPIO 12) |
| Grün | GPIO 26 | GPIO 4 | D7 (GPIO 13) |
| Blau | GPIO 27 | GPIO 5 | D5 (GPIO 14) |

Das längste Bein der LED ist die gemeinsame Kathode und kommt an GND. Hast du eine LED mit gemeinsamer Anode (längstes Bein an 3,3 V), in `firmware/lampe.ini` `langes_bein = plus` eintragen.

### Flashen

**Am einfachsten: im Browser.** Auf der [Flash-Seite](https://deb-daniel.github.io/Agent-Light/flash/) Board einstecken, Variante wählen, auf „Auf das Board spielen“ klicken und danach WLAN-Name und Passwort eingeben. Dann die Bridge starten und im Simulator das neue Gerät **erlauben**. Keine Installation, kein `config.h`, keine IP.

**Selbst bauen** (wenn du die Firmware ändern willst):

1. Du brauchst nur [uv](https://docs.astral.sh/uv/getting-started/installation/), es holt PlatformIO beim ersten Aufruf selbst. Wer lieber klickt, nimmt die [VS-Code-Erweiterung von PlatformIO](https://platformio.org/install/ide?install=vscode).
2. In [`firmware/lampe.ini`](../firmware/lampe.ini) eintragen, was du gebaut hast. Nur diese eine Datei, jede Zeile ist dort erklärt:

   | Einstellung | Werte | Standard (`auto`) |
   |---|---|---|
   | `board` | `esp32`, `esp32c3`, `esp8266` | voreingestellt: `esp32` |
   | `licht` | `ring`, `band`, `rgb` | voreingestellt: `ring` |
   | `led_anzahl` | 1 bis 300 | Ring 20, Band 10 |
   | `pin_daten` | GPIO-Nummer | ESP32 DevKit 4, ESP32-C3 7, ESP8266 4 (D2) |
   | `farbfolge` | `GRB`, `RGB` | voreingestellt: `GRB` |
   | `helligkeit` | 1 bis 255 | ESP32 DevKit 255, andere 128 |
   | `strom_ma` | Milliampere für alle LEDs | ESP32 DevKit 700, andere 350 |
   | `pin_rot`, `pin_gruen`, `pin_blau` | GPIO-Nummern, nur für `rgb` | siehe Tabelle zur RGB-LED |
   | `langes_bein` | `minus`, `plus`, nur für `rgb` | voreingestellt: `minus` |

   Geht ein Pin auf deinem Board nicht, sagt dir das schon der Build.
3. *Nur für WLAN, am USB-Kabel überspringen:* `firmware/src/config.example.h` nach `config.h` kopieren und WLAN-Name und Passwort eintragen.
4. *Nur für WLAN:* IP und Token des PCs. Beides zeigt die Bridge beim Start im Terminal an (`Im WLAN unter 192.168.… Lampe mit config.h: BRIDGE_TOKEN "…"`). Das Token erzeugt sie beim ersten Start selbst und merkt es sich in `bridge/.env`.
5. Hochladen:
   ```bash
   cd firmware
   uvx platformio run -t upload
   ```
   Ein anderes Board als in `lampe.ini` geht einmalig mit `-e esp32`, `-e esp32c3` oder `-e esp8266`.
6. `uvx platformio device monitor` zeigt, ob das WLAN verbunden ist. Ohne WLAN blinkt die LED weiß, mit WLAN aber ohne Bridge atmet sie weiß.

### Am USB-Kabel betreiben (ohne WLAN)

Steckt die Lampe am PC, auf dem die Bridge läuft, brauchst du kein WLAN, kein Token und kein „Erlauben“. Bridge starten (`start.bat` bzw. `start.sh`), nach ein paar Sekunden findet sie die Lampe selbst. Ohne Bridge blinkt oder atmet das Licht weiß.

- Solange die Bridge läuft, ist der USB-Anschluss belegt. Vor dem Flashen und vor `uvx platformio device monitor` die Bridge beenden, unter Windows zum Beispiel mit `stop.bat`.
- Mit `AGENT_LIGHT_SERIAL` in `bridge/.env` legst du den Anschluss fest (z. B. `COM6`), `off` schaltet das Kabel ab.

**Von selbst starten (Windows):** Ein Befehl im Ordner `bridge/`, dann startet die Bridge direkt bei jeder Anmeldung, ohne Fenster im Hintergrund:

```bash
uv run python -m agent_light.autostart
```

- Beenden: `stop.bat` doppelklicken. Wieder starten: `start.bat`, oder neu anmelden.
- Simulator öffnen: `start.bat` erkennt die laufende Bridge und öffnet nur die Seite.
- Autostart ausschalten: denselben Befehl mit `--remove`, oder die Aufgabe „Agent Light“ in der Windows-Aufgabenplanung deaktivieren.
- Beim Hochfahren atmet oder blinkt die Lampe kurz weiß, bis du angemeldet bist und die Bridge läuft.
- Früher eingerichtet? Den Befehl einmal neu ausführen, dann startet die Bridge schneller.
- Meldungen stehen in `bridge/agent_light.log`.

Wird das Board nicht gefunden:
- **Windows:** Beim ESP32 (Board A) und beim D1 mini (ESP8266) fehlt oft der CH340-Treiber. Beim ESP32-C3 reicht der eingebaute Treiber.
- **Linux:** Dich zur Gruppe `dialout` hinzufügen (`sudo usermod -aG dialout $USER`, dann neu anmelden).
- **Upload hängt:** BOOT-Taste gedrückt halten, kurz RESET drücken, BOOT loslassen, nochmal hochladen.
- Manche USB-Kabel laden nur und übertragen keine Daten. Anderes Kabel probieren.

### Helligkeit und Nachtmodus einstellen

Öffne bei laufender Bridge [localhost:8787/einstellen](http://localhost:8787/einstellen) (im Simulator unten: „Helligkeit & Handy“). Dort stellst du die Helligkeit ein und einen Nachtmodus, der die Lampe zu einer Uhrzeit automatisch dimmt. Die Lampe übernimmt es sofort, gespeichert wird in `bridge/settings.json`.

**Am Handy:** Auf derselben Seite steht am PC ein QR-Code. Mit der Handy-Kamera scannen, fertig. Keine App, kein Konto.

- Handy und PC müssen im selben WLAN sein. Aus dem Internet ist die Seite nicht erreichbar.
- Der QR-Code enthält einen Schlüssel, der **nur** Helligkeit und Nachtmodus ändern darf, nicht das Licht steuern. Neues `AGENT_LIGHT_TOKEN` in `bridge/.env` macht alte QR-Codes ungültig.
- Windows fragt beim ersten Mal nach der Firewall: „Private Netzwerke“ erlauben.

## Geschafft, und jetzt?

Du hast gerade Elektronik, Firmware, eine Web-Schnittstelle, CI und KI zu einem Gerät verbunden. Genau das ist **Digital Engineering**.

- Eigene Animation bauen: [Notebook 2](../notebooks/02_animation.ipynb)
- Etwas verbessern: [Issues](https://github.com/DEB-Daniel/Agent-Light/issues); wie das geht, steht in [CONTRIBUTING](../CONTRIBUTING.md)
- Weiterlernen in drei Stufen: [Lern-Bausatz](https://github.com/DEB-Daniel/DEB-Agent-Light)
- Neugierig aufs Studium? [Digital Engineering an der Hochschule Esslingen](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng), Campus Göppingen

## Häufige Probleme

| Problem | Lösung |
|---|---|
| Lampe am USB-Kabel blinkt oder atmet weiß | Die Bridge läuft nicht: `start.bat` bzw. `start.sh` starten und bis zu einer Minute warten. Läuft sie, steht im Fenster der Bridge, ob der Anschluss belegt ist, zum Beispiel durch einen seriellen Monitor. |
| LED blinkt dauerhaft weiß (Betrieb im WLAN) | Kein WLAN. Name und Passwort nochmal über die Flash-Seite (oder `config.h`) eingeben. Der ESP kann nur 2,4-GHz-WLAN. |
| LED atmet dauerhaft weiß (Betrieb im WLAN) | WLAN ok, aber keine Bridge. Läuft die Bridge (`start.bat`)? Windows fragt beim ersten Start nach der Firewall: „Private Netzwerke“ erlauben. Mit fester IP in `config.h`: PC-IP prüfen (sie kann sich nach einem Router-Neustart ändern). |
| „Erlauben“ erscheint nicht im Simulator | Simulator unter `http://localhost:8787` öffnen. Findet der ESP die Bridge nicht (mDNS wird von manchen Routern blockiert), die PC-IP als `BRIDGE_HOST` in `config.h` eintragen. |
| Nach dem Neu-Flashen kommt die Lampe nicht mehr rein | Normal: Sie hat einen neuen Schlüssel. Im Simulator erscheint sie wieder mit „Erlauben“. Vergleiche den Code mit dem im seriellen Monitor. |
| Lampe hängt auf einer Farbe fest | Im Simulator „Licht zurücksetzen“ (Taste 0). Die Bridge vergisst dann alle Zustände. |
| Simulator bleibt im „Browser-Modus“ | Bridge läuft nicht oder unter anderem Port. `start.bat` bzw. `start.sh` starten. |
| Claude Code ändert das Licht nicht | Läuft die Bridge überhaupt? Sonst Claude Code nach `install_hooks` neu starten. Läuft sie auf einem anderen Port? Dann `--url` angeben. |
| Farben vertauscht | RGB-LED anders belegt: Pins in `config.h` tauschen. Ring: `NEO_GRB` in `led_driver.h` auf `NEO_RGB` ändern. |
| LED leuchtet gar nicht | Gemeinsame Anode statt Kathode? In `lampe.ini` `langes_bein = plus` eintragen und neu hochladen. |
| KI-Analyse sehr langsam | Mit `qwen2.5:7b` in `.env` auf `qwen2.5:3b` wechseln oder Gemini-Gratiskontingent nutzen (`AGENT_LIGHT_LLM=gemini`). |
