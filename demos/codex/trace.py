"""Показать ход запуска Codex из JSONL, не печатая полный журнал."""

import json
import re
import sys
from pathlib import Path

FILES = ("game.js", "undo.test.cjs", "browser-harness.cjs", "index.html")


def describe(event):
    if not isinstance(event, dict):
        return None
    kind = event.get("type")
    if kind == "turn.started":
        return "Codex начал работу."
    if kind == "turn.completed":
        return "Codex завершил работу. Проверяем изменения и тесты."
    if kind == "turn.failed":
        error = event.get("error") or {}
        status = re.search(r"\blast status: ([45]\d\d)\b", error.get("message", ""))
        if status:
            return f"Codex не завершил работу: HTTP {status[1]}. Проверьте журнал шлюза."
        return "Codex не завершил работу. Проверьте локальный журнал."
    if kind != "item.completed":
        return None
    item = event.get("item") or {}
    label = item.get("type")
    item_id = item.get("id", "")
    prefix = f"{item_id} · " if re.fullmatch(r"item_\d+", item_id) else ""
    if label == "command_execution":
        command = item.get("command", "")
        exit_code = item.get("exit_code")
        if "node --test" in command:
            counts = re.findall(r"^# (?:tests|pass|fail) \d+$",
                                item.get("aggregated_output", ""), re.M)
            return "\n".join([f"{prefix}Терминал · запуск тестов · код выхода команды {exit_code}", *counts])
        files = [name for name in FILES if name in command]
        detail = f" · в команде: {', '.join(files)}" if files else ""
        return f"{prefix}Терминал · код выхода {exit_code}{detail}"
    if label == "file_change":
        names = [Path(change["path"]).name for change in item["changes"]]
        files = ", ".join(n for n in names if n in FILES)
        extra = sum(n not in FILES for n in names)
        detail = "; ".join(p for p in (files, f"другие файлы: {extra}" if extra else "") if p)
        return f"{prefix}Правка файлов: {detail} · {item.get('status', 'статус не указан')}"
    if label == "error":
        if item.get("message", "").startswith("Exceeded skills context budget."):
            return f"{prefix}Предупреждение: Codex сократил список доступных навыков."
        return "Codex сообщил об ошибке. Подробности в локальном журнале."
    return None


def main():
    for line in sys.stdin:
        if line.strip():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                print("Пропущена строка вне формата JSON. Полная запись осталась в журнале.",
                      file=sys.stderr)
                continue
            description = describe(event)
            if description:
                print(description, flush=True)


if __name__ == "__main__":
    main()
