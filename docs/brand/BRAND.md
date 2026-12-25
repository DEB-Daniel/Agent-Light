# Farben und Schrift

Agent Light sieht aus wie die Lampe selbst: schwarzer Sockel, weißer Diffusor, und Farbe kommt nur vom Licht. Alles, was wir zeigen (Simulator, Projektseite, Flash-Seite, Folien, Videos), nutzt nur die Werte auf dieser Seite. Die Werte selbst stehen in [`tokens.css`](tokens.css).

## Grundsatz

- Schwarz und Weiß tragen alles. Lila ist das Licht des Agenten und kommt sparsam dazu.
- Lila bedeutet immer „Agent“. Nichts anderes bekommt Lila.
- Grün, Rot, Gelb, Orange, Pink und Blau gibt es nur als Licht: auf der Lampe und im LED-Ring des Simulators. Nie als Deko oder Textfarbe.
- Dunkel ist Standard. Hell nehmen wir für Druck und Flyer.
- Keine Verläufe und keine Schatten. Das Leuchten der LED ist das einzige Glühen.

## Bildschirm

| Name | Dunkel | Hell | Wofür |
| --- | --- | --- | --- |
| `--bg` | `#141316` | `#ffffff` | Fläche |
| `--pan` | `#1d1b21` | `#f4f3f6` | Kästen, Konsole |
| `--line` | `#2b2832` | `#e2e0e6` | Haarlinien |
| `--ink` | `#f2f1f4` | `#141316` | Text |
| `--mut` | `#a29fae` | `#5f5b69` | leiser Text |
| `--lila` | `#8B2BE2` | `#8B2BE2` | Knöpfe, Licht (weißer Text darauf) |
| `--l2` | `#b57cf2` | `#8B2BE2` | Lila als Text oder Link |

Kontrast geprüft (WCAG AA): Text und leiser Text liegen auf beiden Flächen über 4,5 : 1. Lila als Text ist auf Dunkel `#b57cf2` (6,4 : 1), auf Weiß `#8B2BE2` (5,9 : 1).

## Licht

Die Farben kommen aus [`bridge/agent_light/states.py`](../../bridge/agent_light/states.py) und werden hier nicht geändert.

| Zustand | Farbe | Muster |
| --- | --- | --- |
| Agent arbeitet | Lila `#8B2BE2` | Lauflicht, gedimmt |
| Agent wartet auf dich | Lila `#8B2BE2` | atmet |
| Fertig / Build grün | Grün `#00E676` | einmal blitzen, dann ruhig |
| Build läuft | Gelb `#FFB000` | Lauflicht |
| Build wackelt | Orange `#FF7A00` | atmet |
| Build kaputt | Rot `#FF1E1E` | doppelt blitzen |
| Agent-Fehler | Pink `#E0218A` | blinken |
| Ruhe | Blau `#2F6FD6` | ganz schwach |

Farbe und Muster gehören zusammen, damit man die Zustände auch mit Rot-Grün-Schwäche unterscheiden kann.

## Druck

Gedruckt wird mit Bambu Lab PLA Basic. Die Hex-Werte sind die Angaben aus dem Bambu-Store und gelten auch für Renderings und Videos.

| Teil | Filament | Hex |
| --- | --- | --- |
| Sockel, Boden, Kassetten | Black 10101 | `#000000` |
| Diffusor, Einlagen (Typenschild, NFC-Logo) | Jade White 10100 | `#ffffff` |

## Schrift

Wir nutzen nur D-DIN (frei, SIL Open Font License, Dateien in [`docs/site/fonts`](../site/fonts)). Die Schrift ist von der DIN 1451 abgeleitet, also der Schrift von Verkehrsschildern und technischen Zeichnungen, und passt deshalb gut zu Digital Engineering. Dieselbe Schrift steht auch auf dem Typenschild der Lampe.

| Rolle | Schrift | Hinweis |
| --- | --- | --- |
| Titel | D-DIN Condensed Bold | VERSALIEN, leicht gesperrt |
| Überschrift | D-DIN Bold | |
| Text | D-DIN Regular | mindestens 14 px |
| Code, Konsole | Systemschrift mit fester Breite | `ui-monospace` |

Ohne D-DIN (z. B. Office) nehmen wir Arial.
