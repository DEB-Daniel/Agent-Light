# %% md
# 8 · Dein Projekt: Mehrere Agenten, ein Licht

Bis hierhin war alles vorgegeben: Aufgabe, Prüfzelle, grüner Haken. Jetzt kommt **eine** größere Aufgabe, und der letzte Teil davon ist offen. So läuft es auch im Studium: Erst gibt es ein festes Projekt, gegen Ende heißt es „Jetzt entwickelt ihr es in eure Richtung weiter.“ In DEB sind das sogar eigene Module, **Digitales Projekt A** (5. Semester) und **B** (6. Semester).

## Das Problem

Deine Lampe kennt im Moment nur **einen** Agenten (Notebook 6). Linus arbeitet aber gern mit zwei Claude-Fenstern: eins schreibt Tests, das andere baut ein Feature. Fragt Fenster B nach einer Erlaubnis und meldet Fenster A danach „arbeite“, hört das Lila auf zu atmen. Linus merkt nichts, und B wartet für immer.

**Deine Aufgabe:** Bring Agent Light bei, mehrere Agenten gleichzeitig zu verstehen. Danach entscheidest du selbst, wie die Lampe zeigt, dass mehrere arbeiten.

**Fertig ist es, wenn:**

1. die Lampe weiter lila atmet, solange **irgendein** Fenster auf dich wartet, egal was die anderen melden,
2. ein Test in `bridge/tests/` genau das prüft und in der CI grün ist,
3. du eine eigene Idee umgesetzt hast, wie man mehrere Agenten auf einen Blick erkennt (Schritt 3),
4. `PROJEKT.md` erklärt, was du gebaut hast, mit einem kurzen Video oder GIF vom Simulator oder der echten Lampe,
5. alles per Pull Request in deinem Fork gelandet ist.

[1] Du bist in Stufe 1. Für dich ist jeder Schritt unten genau beschrieben, inklusive fertigem Test zum Abtippen. Schritt 3 darfst du klein halten.
[2] Du bist in Stufe 2. Schritt 1 und 2 sind beschrieben, den Test schreibst du mit Vorlage selbst.
[3] Du bist in Stufe 3. Die Schritte sind nur grob beschrieben. Wie du es baust, entscheidest du.

# %% code
import json

from helfer import LOOKS, pruefe, zeige

# %% md
## Schritt 1: Jedes Fenster bekommt eine eigene Quelle

Die Bridge merkt sich pro **Quelle** einen Zustand und zeigt den wichtigsten. Das hast du in Notebook 1 mit `wichtigster()` selbst gebaut. Im Moment heißt die Quelle immer `agent:claude`. Mach daraus pro Fenster eine eigene, zum Beispiel `agent:claude:3f9a1c2e` aus den ersten 8 Zeichen der `session_id`.

TIPP: `text[:8]` sind die ersten 8 Zeichen. Fehlt die `session_id`, nimm `"default"`: `str(nachricht.get("session_id") or "default")`.

# %% code
def quelle(nachricht):
    sid = str(nachricht.get("session_id") or "default")  # LÖSUNG
    return f"agent:claude:{sid[:8]}"                     # LÖSUNG
    #12? sid = str(nachricht.get("session_id") or "default")
    #12? return f"agent:claude:{...}"   # TODO: die ersten 8 Zeichen von sid
    #3? ...   # TODO: pro Fenster eine eigene Quelle

# %% code
from agent_light.engine import Engine
from agent_light.sources import claude_hooks

ablauf = [
    {"hook_event_name": "UserPromptSubmit", "session_id": "aaaa1111-tests"},
    {"hook_event_name": "UserPromptSubmit", "session_id": "bbbb2222-feature"},
    {"hook_event_name": "PermissionRequest", "session_id": "bbbb2222-feature"},
    {"hook_event_name": "PostToolUse", "session_id": "aaaa1111-tests"},   # Fenster A arbeitet weiter
]

licht = Engine()
for n in ablauf:
    z, bekannt = claude_hooks.to_state(n)
    if bekannt and z:
        licht.set(quelle(n), z)
    elif bekannt:
        licht.clear(quelle(n))
    print(f"{n['session_id'][:8]} {n['hook_event_name']:18} → Licht: {licht.frame()['light']['state']}")

pruefe("Zwei Quellen", len(licht.snapshot()) == 2, "Beide Fenster landen noch in derselben Quelle.")
pruefe("Lila atmet weiter", licht.frame()["light"]["state"] == "agent_waiting",
       "Fenster A hat die Frage von Fenster B überschrieben.")
zeige([licht.frame()["light"]["state"]])

# %% md
## Schritt 2: In die echte Bridge einbauen

Jetzt dieselbe Änderung im echten Code. Arbeite wie im Team: **Issue → Branch → Pull Request** (siehe [So arbeiten wir](../../docs/03_SO_ARBEITEN_WIR.md)).

[12] 1. Mach in deinem Fork auf GitHub ein Issue auf: „Mehrere Agenten gleichzeitig anzeigen“. Schreib die fünf Punkte von oben als Checkliste hinein.
[12] 2. Leg im Terminal einen Branch an: `git switch -c mehrere-agenten`
[12] 3. Öffne `bridge/agent_light/sources/claude_hooks.py` und such die Funktion `source_id`. Ändere sie so, wie du oben `quelle` gebaut hast. Den Werkzeugnamen gibt es dort als `tool`, also `f"agent:{tool}:{sid[:8]}"`.
[12] 4. Schreib einen Test (unten), dann im Terminal: `uv run pytest`
[12] 5. Committen und hochladen: `git add -A`, `git commit -m "Mehrere Agenten: eigene Quelle pro Fenster"`, `git push -u origin mehrere-agenten`
[12] 6. Auf GitHub den Pull Request öffnen, in die Beschreibung `Closes #1` (deine Issue-Nummer). Wird die CI grün, mergen.
[3] Ändere `source_id` in `bridge/agent_light/sources/claude_hooks.py`, schreib einen Test, der den Ablauf von oben nachspielt, und bring beides per Issue, Branch und Pull Request nach `main`.

[1] Der Test kommt in eine neue Datei `bridge/tests/test_mehrere_agenten.py`. Tipp ihn genau so ab:
[1]
[1] ```python
[1] from fastapi.testclient import TestClient
[1]
[1] from agent_light.engine import Engine
[1] from agent_light.server import create_app
[1]
[1]
[1] def test_frage_bleibt_sichtbar():
[1]     c = TestClient(create_app(Engine(), token="", tick_s=0, provider=None, repos=[]))
[1]     def hook(ev, sid):
[1]         c.post("/hooks/claude", json={"hook_event_name": ev, "session_id": sid})
[1]     hook("UserPromptSubmit", "aaaa1111")
[1]     hook("PermissionRequest", "bbbb2222")
[1]     hook("PostToolUse", "aaaa1111")
[1]     licht = c.get("/state").json()["frame"]["light"]["state"]
[1]     assert licht == "agent_waiting"
[1] ```
[2] Für den Test: Schau dir `bridge/tests/test_server.py` an. Dort zeigt `client()`, wie man die Bridge im Test startet, und `hook()`, wie man eine Hook-Nachricht schickt. Spiel damit den Ablauf von oben nach und prüf am Ende mit `assert`, dass das Licht `agent_waiting` zeigt.

Läuft der Test **vor** deiner Änderung rot und **danach** grün, hast du richtig getestet. Probier es aus: So arbeiten auch Profis (testgetriebene Entwicklung).

## Schritt 3: Dein Dreh

Jetzt weiß die Bridge von mehreren Agenten, aber die Lampe zeigt immer noch nur den wichtigsten. Wie sieht Linus auf einen Blick, **wie viele** Agenten laufen und **welcher** ihn braucht? Hier gibt es keine Musterlösung. Ein paar Richtungen, damit du einen Startpunkt hast:

- **Ring teilen:** Jeder Agent bekommt ein eigenes Stück vom Ring, der wartende atmet, die anderen laufen leise.
- **Zählen:** Kurz aufblitzen, einmal pro laufendem Agenten, alle paar Sekunden.
- **Mehrere Werkzeuge:** Neben Claude auch ein anderes Werkzeug mit Hooks anbinden, zum Beispiel die Gemini CLI.
- **Etwas ganz anderes:** Es muss nur zur Frage passen.

Denk dabei an Notebook 1 und 5: Ein Signal ist nur gut, wenn man es sofort versteht und sich nicht daran gewöhnt. Teste deine Idee an einer anderen Person: Versteht sie ohne Erklärung, was die Lampe zeigt?

[1] Wenn du nicht weißt, wo du anfangen sollst: Nimm „Zählen“ und bau es erst nur im Simulator (`simulator/index.html`). Welche Agenten gerade da sind, liefert die Bridge unter http://127.0.0.1:8787/state im Feld `sources`. Der Simulator kann das regelmäßig abfragen.
[12] Wo was passiert: Die Bridge baut die Bilder in `bridge/agent_light/engine.py` (Funktion `frame`, die Liste aller Quellen liefert `snapshot`), der Simulator zeichnet sie in `simulator/index.html`, die Lampe in `firmware/src/main.cpp` und `firmware/src/anim.h`.

## Frage: Was ist deine Idee, und woran misst du, ob sie funktioniert?

ANTWORT: Hier gibt es keine Musterlösung. Ein Beispiel: „Ring teilen. Fertig, wenn drei Testpersonen ohne Erklärung richtig sagen, welcher von zwei Agenten wartet, und wenn ein Test prüft, dass jeder Agent sein eigenes Ringstück bekommt.“

# %% code
from pathlib import Path

from helfer import REPO

projekt = REPO / "PROJEKT.md"
print(projekt.read_text(encoding="utf-8")[:800] if projekt.exists() else "PROJEKT.md fehlt im Hauptordner.")

# %% md
## Zeig, was du gebaut hast

Dein Fork ist öffentlich und gehört dir. Er zeigt, dass du ein Projekt durchgezogen und selbstständig weiterentwickelt hast.

- **Bewerbung:** Dein Fork darf in die Bewerbung, zum Beispiel als Link im Lebenslauf oder Motivationsschreiben. Einen Vorteil bei der Zulassung gibt es dafür aber nicht, darüber entscheidet allein die Hochschule. Als Gesprächsstoff ist ein eigenes Projekt trotzdem gut.
- **Fragen zum Studium?** Komm zum [Studieninfotag](https://www.hs-esslingen.de/studium/studienorientierung/studieninfotag) oder zu einer [Schnuppervorlesung](https://www.hs-esslingen.de/netzwerke/schuelerinnen-und-schueler/schnuppervorlesung) und bring deine Lampe mit. Infos zum Studiengang: [Digital Engineering (B.Eng.) in Göppingen](https://www.hs-esslingen.de/wirtschaft-und-technik/studienangebot/bachelorstudiengaenge/digital-engineering-b-eng).
- **Bewerben:** über die [Online-Bewerbung der Hochschule Esslingen](https://www.hs-esslingen.de/studium/bewerbung-und-studienbeginn/online-bewerben).

Du hast in diesen Notebooks Elektrotechnik, Physik, Elektronik, Technische Informatik, Produktentwicklung und KI angefasst. Im Studium wird aus jedem davon ein ganzes Modul. Wenn dir das Spaß gemacht hat, ist DEB wahrscheinlich dein Ding.
