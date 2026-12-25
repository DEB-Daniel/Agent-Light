"""Baut das Lern-Repo DEB-Agent-Light aus dem fertigen Projekt.

    python lernpfad/werkzeug/starter_bauen.py ZIEL [LOESUNGEN_ZIEL]

ZIEL bekommt: Code der fertigen Lösung (Bridge, Firmware, Simulator …), die Notebooks
in drei Stufen, Anleitungen und Workflows aus lernpfad/starter/. LOESUNGEN_ZIEL bekommt
die Lösungs-Notebooks (für den Branch "loesungen").

Alle Links auf andere Repos stehen nur hier in LINKS.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import bauen

LERNPFAD = Path(__file__).resolve().parents[1]
QUELLE = LERNPFAD.parent

LINKS = {
    "{{HAUPTREPO}}": "https://github.com/DEB-Daniel/Agent-Light",
    "{{SEITE}}": "https://deb-daniel.github.io/Agent-Light",
    "{{LERNREPO}}": "https://github.com/DEB-Daniel/DEB-Agent-Light",
}

UEBERNEHMEN = ["bridge", "firmware", "simulator", "protocol", "examples", "docs/brand", "docs/img",
               "docs/site", "docs/FARBPLAN.md", "docs/farbplan",
               "start.bat", "start.sh", "pyproject.toml", "uv.lock", "LICENSE", ".gitattributes", ".gitignore",
               ".github/pull_request_template.md"]
# Dateien der fertigen Lösung, die es im Lern-Repo nicht geben soll
WEGLASSEN: list[str] = []

# Die Lernfassung kennt nur EINEN Agenten. Mehrere Agenten sind die Abschlussaufgabe (Notebook 8),
# die fertige Lösung im Hauptrepo ist die Musterlösung dafür.
EIN_AGENT = [
    ("bridge/agent_light/sources/claude_hooks.py",
     '''    """Unteragenten teilen sich die session_id. Jeder bekommt eine eigene Quelle, sonst
    überschreibt die Arbeit des einen die offene Frage des anderen."""
    sid = str(payload.get("session_id") or "default")
    sub = str(payload.get("agent_id") or "")
    return f"agent:{tool}:{sid[:8]}" + (f"/{sub[:12]}" if sub else "")''',
     '''    """Lernfassung: ein Agent, eine Quelle. Mehrere Fenster überschreiben sich gegenseitig.
    Das zu lösen ist deine Abschlussaufgabe in Notebook 8 (08_dein_projekt.ipynb)."""
    return f"agent:{tool}"'''),
    ("bridge/tests/test_gemini.py", '["source"] == "agent:gemini:g1234567"', '["source"].startswith("agent:gemini")'),
]
# Alte Adressen des Hauptrepos, die im übernommenen Code noch stehen können
ALTE_ADRESSEN = {
    "https://deb-daniel.github.io/agent-tower": LINKS["{{SEITE}}"],
    "https://github.com/DEB-Daniel/agent-tower": LINKS["{{HAUPTREPO}}"],
    "https://github.com/deb-daniel/agent-tower": LINKS["{{HAUPTREPO}}"],
}
TEXT_ENDUNGEN = {".html", ".md", ".py", ".json", ".ini", ".h", ".cpp", ".toml"}
IGNORIEREN = shutil.ignore_patterns("__pycache__", ".pio", ".venv", "*.pyc", ".env", "devices.json", "*.db")


def links(text: str) -> str:
    for k, v in LINKS.items():
        text = text.replace(k, v)
    return text


def kopieren(von: Path, nach: Path) -> None:
    if von.is_dir():
        shutil.copytree(von, nach, ignore=IGNORIEREN, dirs_exist_ok=True)
    else:
        nach.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(von, nach)


def bauen_starter(ziel: Path, loesungen: Path | None) -> None:
    for alt in ["notebooks", "docs", "werkzeug", "bridge", "firmware", "simulator"]:
        shutil.rmtree(ziel / alt, ignore_errors=True)
    for teil in UEBERNEHMEN:
        if (QUELLE / teil).exists():
            kopieren(QUELLE / teil, ziel / teil)
    for teil in WEGLASSEN:
        (ziel / teil).unlink(missing_ok=True)
    for datei in ziel.rglob("*"):
        if datei.is_file() and ".git" not in datei.parts and datei.suffix in TEXT_ENDUNGEN:
            text = datei.read_text(encoding="utf-8")
            neu_text = text
            for alt, neu in ALTE_ADRESSEN.items():
                neu_text = neu_text.replace(alt, neu)
            if neu_text != text:
                datei.write_text(neu_text, encoding="utf-8")
    for datei, alt, neu in EIN_AGENT:
        text = (ziel / datei).read_text(encoding="utf-8")
        if alt not in text:
            sys.exit(f"{datei} hat sich geändert, EIN_AGENT in starter_bauen.py anpassen.")
        (ziel / datei).write_text(text.replace(alt, neu), encoding="utf-8")
    for datei in (LERNPFAD / "starter").rglob("*"):
        if datei.is_file():
            nach = ziel / datei.relative_to(LERNPFAD / "starter")
            nach.parent.mkdir(parents=True, exist_ok=True)
            if datei.suffix in {".md", ".yml", ".txt"}:
                nach.write_text(links(datei.read_text(encoding="utf-8")), encoding="utf-8")
            else:
                shutil.copy2(datei, nach)
    kopieren(LERNPFAD / "werkzeug" / "pruefen.py", ziel / "werkzeug" / "fortschritt.py")
    tmp = ziel / ".bau"
    bauen.bauen(tmp)
    shutil.move(str(tmp / "notebooks"), str(ziel / "notebooks_neu"))
    for stufe in bauen.STUFEN.values():
        shutil.move(str(ziel / "notebooks_neu" / stufe), str(ziel / "notebooks" / stufe))
    shutil.rmtree(ziel / "notebooks_neu")
    if loesungen:
        shutil.rmtree(loesungen / "loesungen", ignore_errors=True)
        shutil.move(str(tmp / "loesungen"), str(loesungen / "loesungen"))
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    bauen_starter(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
    print("fertig")
