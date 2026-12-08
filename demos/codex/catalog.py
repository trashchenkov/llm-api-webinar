"""Создать запись модели GigaChat для учебного профиля Codex CLI 0.172.0.

Скрипт читает встроенный каталог установленного Codex и печатает JSON.
Он не обращается к модели и не читает ключи API.
"""

import json
import subprocess

ALIAS = "gigachat4-studio"


def main() -> None:
    catalog = json.loads(
        subprocess.check_output(["codex", "debug", "models"], text=True, timeout=15)
    )
    models = catalog["models"]
    template = next((m for m in models if m["slug"] == "gpt-6.2-sol"), None)
    if template is None:
        raise SystemExit("В каталоге Codex нет шаблона gpt-6.2-sol. Проверьте версию CLI: стенд рассчитан на 0.172.0.")
    entry = {
        **template,
        "slug": ALIAS,
        "display_name": "GigaChat 4 708B (AI Studio)",
        "description": "AI Studio Chat Completions via LiteLLM",
        "context_window": 32768,
        "max_context_window": 32768,
        "default_reasoning_level": None,
        "default_reasoning_summary": "none",
        "support_verbosity": False,
        "input_modalities": ["text"],
        "use_responses_lite": False,
        "supports_search_tool": False,
        "apply_patch_tool_type": "freeform",
        "tool_mode": "direct",
        "experimental_supported_tools": [],
        "node_repl_disabled": True,
    }
    catalog["models"] = [m for m in models if m["slug"] != ALIAS] + [entry]
    print(json.dumps(catalog))


if __name__ == "__main__":
    main()
