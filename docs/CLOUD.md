# Cloud-Sitzungen (optional)

Für alle, die Claude auch auf claude.ai/code arbeiten lassen. Für Sitzungen auf deinem PC brauchst du das nicht, dafür reicht [Schritt 2 der Bauanleitung](ANLEITUNG.md#2-einen-agenten-verbinden-optional).

> **Noch ein Versuch:** Der Weg über ntfy bis zur Lampe ist getestet. Ob Claude die Hooks in jeder Cloud-Sitzung ausführt, sagt die Doku nicht eindeutig.

Claude-Sitzungen auf claude.ai/code laufen nicht auf deinem PC. Sie melden sich deshalb über den kostenlosen Dienst [ntfy.sh](https://ntfy.sh), und deine Bridge holt die Meldungen dort ab. Von außen greift dabei niemand auf deinen PC zu.

**Was dabei nach draußen geht:** nur ein Wort und eine Zufallsnummer, zum Beispiel `wartet 3fa9c1d2`. Keine Texte, keine Titel, keine Projektnamen. ntfy speichert die Meldungen etwa 12 Stunden und sieht wie jeder Server die IP-Adressen. Wer deinen Kanalnamen kennt, kann mitlesen und falsche Zustände schicken. Er ist deshalb lang und zufällig und gehört nicht in ein Repo.

1. Im Ordner `bridge/` den geheimen Kanal anlegen:
   ```bash
   uv run python -m agent_light.sources.cloud
   ```
2. Bridge neu starten.
3. `bridge/cloud-einrichtung.txt` öffnen. Dort stehen die drei Einträge für deine Cloud-Umgebung auf claude.ai/code: eine Umgebungsvariable, die erlaubte Domain `ntfy.sh` und eine Zeile fürs Setup-Skript. Sie gelten für neue Sitzungen.

Das Licht atmet lila, wenn Claude in der Cloud um Erlaubnis fragt oder dir eine Auswahl zeigt. Stellt es eine Frage nur im Text, blitzt es grün wie bei „fertig“. ntfy erlaubt 250 Meldungen am Tag pro IP-Adresse, deshalb wird nur gemeldet, wenn sich etwas ändert. Vermutlich teilen sich viele Cloud-Sitzungen eine Adresse, dann kann ntfy auch früher ablehnen. Abgelehnte Meldungen werden mit immer längeren Pausen nachgeholt (30 Sekunden bis 15 Minuten), solange die Cloud-Sitzung läuft.

Abschalten: die drei Einträge in der Cloud löschen und `AGENT_LIGHT_NTFY_TOPIC` in `bridge/.env` leeren.
