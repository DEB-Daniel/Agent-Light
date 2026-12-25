"""Hooks für Claude Code eintragen, ohne JSON von Hand zusammenzuführen.

    python -m agent_light.install_hooks              # global: ~/.claude/settings.json
    python -m agent_light.install_hooks --project .  # nur dieses Projekt: .claude/settings.local.json
    python -m agent_light.install_hooks --remove     # wieder austragen
    python -m agent_light.install_hooks --dry-run    # nur zeigen, nichts schreiben

Vorhandene Einstellungen und fremde Hooks bleiben erhalten. Vor dem Schreiben
wird eine Sicherung (.bak) angelegt. Mehrmals ausführen schadet nicht.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

from .sources.claude_hooks import MAP

URL = "http://127.0.0.1:8787/hooks/claude"


def hook(url: str = URL, event: str = "") -> dict:
    """curl im Hintergrund statt HTTP-Hook: Läuft die Bridge nicht, wartet Windows bei jedem
    Verbindungsversuch etwa 2 s. Ein HTTP-Hook würde damit jeden Schritt von Claude ausbremsen
    und eine Fehlermeldung zeigen. So merkt man eine ausgeschaltete Bridge gar nicht."""
    h = {"type": "command", "shell": "bash", "timeout": 3,
         "command": "curl -s --connect-timeout 0.3 -m 2 -H 'Content-Type: application/json' "
                    f"--data-binary @- {url} >/dev/null 2>&1 || true"}
    if event != "SessionEnd":   # beim Beenden würde ein Hintergrund-Hook mit abgebrochen
        h["async"] = True
    return h


# Alle Events, die die Bridge versteht: die Tabelle MAP plus Notification (wird extra ausgewertet)
EVENTS = ["UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure",
          "SubagentStart", "SubagentStop", "PermissionRequest", "PermissionDenied", "Notification",
          "Elicitation", "ElicitationResult", "Stop", "StopFailure", "Interrupt", "SessionEnd"]
assert set(EVENTS) == set(MAP) | {"Notification"}, "EVENTS und MAP passen nicht zusammen"


def events() -> list[str]:
    return EVENTS


def example(url: str = URL) -> dict:
    """Inhalt von examples/claude-settings.json (ein Test hält beides gleich)."""
    return {"hooks": {ev: [{"hooks": [hook(url, ev)]}] for ev in events()}}


def _ours(h: dict, url: str) -> bool:
    """Unser Hook, auch in der alten Form (type "http")."""
    target = h.get("url", "") if h.get("type") == "http" else h.get("command", "")
    own = (url, URL, URL.replace("127.0.0.1", "localhost"))
    return any(re.search(re.escape(u) + r"(?![\w/-])", target) for u in own)


def install(settings: dict, url: str = URL) -> tuple[dict, int]:
    """Trägt fehlende Hooks ein. Gibt (neue Einstellungen, Anzahl neu) zurück."""
    s = json.loads(json.dumps(settings))  # tiefe Kopie
    hooks = s.setdefault("hooks", {})
    want = {ev: hook(url, ev) for ev in events()}
    present = {ev: [h for g in groups for h in g.get("hooks", []) if _ours(h, url)] for ev, groups in hooks.items()}
    if {ev: hs for ev, hs in present.items() if hs} == {ev: [h] for ev, h in want.items()}:
        return s, 0
    s, _ = remove(s, url)      # veraltete Einträge ersetzen
    hooks = s.setdefault("hooks", {})
    for ev, h in want.items():
        hooks.setdefault(ev, []).append({"hooks": [h]})
    return s, len(want)


def remove(settings: dict, url: str = URL) -> tuple[dict, int]:
    s = json.loads(json.dumps(settings))
    hooks, removed = s.get("hooks", {}), 0
    for ev in list(hooks):
        for g in hooks[ev]:
            before = len(g.get("hooks", []))
            g["hooks"] = [h for h in g.get("hooks", []) if not _ours(h, url)]
            removed += before - len(g["hooks"])
        hooks[ev] = [g for g in hooks[ev] if g.get("hooks")]
        if not hooks[ev]:
            del hooks[ev]
    if "hooks" in s and not s["hooks"]:
        del s["hooks"]
    return s, removed


def read_settings(path: Path) -> dict:
    """Vorhandene Einstellungen lesen. Ist die Datei nicht lesbar, abbrechen statt überschreiben."""
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8-sig")   # Windows-Editoren setzen gern ein BOM davor
    if not text.strip():
        return {}
    try:
        s = json.loads(text)
    except ValueError as e:
        sys.exit(f"{path} ist kein gültiges JSON ({e}). Nichts geändert, bitte die Datei zuerst reparieren.")
    if not isinstance(s, dict) or not isinstance(s.get("hooks") or {}, dict):
        sys.exit(f"{path} ist anders aufgebaut als erwartet. Nichts geändert.")
    if "hooks" in s and not s["hooks"]:
        del s["hooks"]
    return s


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Agent-Light-Hooks in Claude Code eintragen")
    ap.add_argument("--project", metavar="ORDNER", help="nur für dieses Projekt (.claude/settings.local.json)")
    ap.add_argument("--remove", action="store_true", help="Hooks wieder austragen")
    ap.add_argument("--dry-run", action="store_true", help="nichts schreiben, nur zeigen")
    ap.add_argument("--url", default=URL, help=f"Adresse der Bridge (Standard: {URL})")
    a = ap.parse_args(argv)

    path = (Path(a.project) / ".claude" / "settings.local.json" if a.project
            else Path.home() / ".claude" / "settings.json")
    old = read_settings(path)
    new, n = remove(old, a.url) if a.remove else install(old, a.url)
    verb = "entfernt" if a.remove else "eingetragen"
    if n == 0:
        print(f"Nichts zu tun: {path} ist schon aktuell.")
        return
    if a.dry_run:
        print(json.dumps(new, indent=2, ensure_ascii=False))
        print(f"\n(Probelauf) {n} Hooks würden in {path} {verb}.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
    path.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{n} Hooks {verb}: {path}")
    if not a.remove:
        print("Reagiert das Licht nicht sofort: die Claude-Sitzung einmal neu starten.")
        print("\nBonus: Claude darf dich selbst rufen (MCP), in allen Projekten:")
        print(f'  claude mcp add --scope user agent-light -- "{sys.executable}" -m agent_light.mcp_server')


if __name__ == "__main__":
    main()
