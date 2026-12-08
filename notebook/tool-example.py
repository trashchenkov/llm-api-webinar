TOOL_NAME = "get_level_stats"
TOOL_PROMPT = (
    "Вызови get_level_stats для уровня training-1. По результату скажи, "
    "сколько в уровне ящиков и включена ли отмена хода. Не угадывай."
)
TOOL_SPEC = {
    "name": TOOL_NAME,
    "description": "Вернуть число ящиков и наличие отмены хода в уровне Sokoban.",
    "parameters": {
        "type": "object",
        "properties": {"level_id": {"type": "string", "enum": ["training-1"]}},
        "required": ["level_id"],
    },
}
LEVELS = {"training-1": {"boxes": 1, "undo_enabled": False}}


def get_level_stats(level_id):
    if not isinstance(level_id, str) or level_id not in LEVELS:
        raise ValueError("Неизвестный уровень в вызове инструмента.")
    return {"level_id": level_id, **LEVELS[level_id]}


def execute_tool(name, args):
    # Никаких вызовов произвольных функций по имени из ответа модели.
    if name != TOOL_NAME or not isinstance(args, dict) or set(args) != {"level_id"}:
        raise ValueError("Ожидался get_level_stats с одним аргументом level_id.")
    return get_level_stats(args["level_id"])


def single_call(calls):
    # В этом упражнении показываем один вызов, не параллельные инструменты.
    if len(calls) != 1:
        raise ValueError(f"Ожидался один структурированный вызов, получено: {len(calls)}.")
    return calls[0]
