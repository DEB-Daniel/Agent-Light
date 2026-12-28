# Lernpfad: Quellen für das Lern-Repo DEB-Agent-Light

> **Umgezogen (28.12.2026).** Das Lern-Repo steht jetzt auf eigenen Füßen. Bitte hier nichts mehr ändern und `starter_bauen.py` nicht mehr ausführen, sonst geht der neuere Stand dort verloren.
>
> - Notebooks: Branch [`loesungen`](https://github.com/DEB-Daniel/DEB-Agent-Light/tree/loesungen), Ordner `quelle/`, Anleitung in `PFLEGE.md`
> - Code, Anleitungen und Seiten: direkt in [DEB-Agent-Light](https://github.com/DEB-Daniel/DEB-Agent-Light) per Pull Request
>
> Der Rest dieser Seite beschreibt den alten Weg.

Aus diesem Ordner entsteht das Lern-Repo [DEB-Agent-Light](https://github.com/DEB-Daniel/DEB-Agent-Light) zum Forken: Notebooks mit Lücken in drei Stufen, Anleitungen und der Code aus diesem Repo.

| Ordner | Inhalt |
|---|---|
| `quelle/` | Ein Python-Text pro Notebook. Daraus werden alle Stufen und die Musterlösung erzeugt. |
| `starter/` | README, Anleitungen und Workflows, die nur im Lern-Repo stehen |
| `werkzeug/` | `bauen.py` (Notebooks), `starter_bauen.py` (ganzes Lern-Repo), `pruefen.py` (✓ zählen) |

**Marker in `quelle/`:** Zeilen mit `# LÖSUNG` stehen nur in der Lösung. `#? ` steht in allen Aufgaben, `#12? ` nur in Stufe 1 und 2, `#3? ` nur in Stufe 3. In Textzellen: `TIPP:` (Stufe 1 offen, sonst eingeklappt), `ANTWORT:` (nur Lösung), `[1] `, `[23] `, `[L] ` für Zeilen einzelner Stufen.

**Neu bauen und prüfen:**

```bash
uv run --with nbformat --with nbclient --with ipykernel python lernpfad/werkzeug/starter_bauen.py ../DEB-Agent-Light ../loesungen
cd ../DEB-Agent-Light && uv run pytest -q
uv run python werkzeug/fortschritt.py ../loesungen/loesungen --streng
```

Die Lernfassung kennt nur einen Agenten (`starter_bauen.py` patcht `source_id`). Mehrere Agenten sind die Abschlussaufgabe in Notebook 8, dieses Repo ist die Musterlösung dafür.
