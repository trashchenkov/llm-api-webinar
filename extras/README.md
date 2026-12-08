# Приложения

<a name="local-gpt2giga"></a>

## GPT2GIGA для GigaChat API

Для примеров **Responses** и **Anthropic Messages** блокнот обращается к
локальному GPT2GIGA. Шлюз переводит запрос в формат классического GigaChat
API и передаёт полученный ответ клиенту. Настройка LiteLLM для AI Studio
и Codex описана [отдельно](../demos/codex/README.md#codex-setup).

Заполните в `.env` параметры классического GigaChat API из
[шаблона](../.env.example). `GPT2GIGA_API_KEY` — отдельный пароль для
обращений к локальному шлюзу: придумайте его сами или сгенерируйте.
При необходимости укажите файл уже доверенного CA в
`GIGACHAT_CA_BUNDLE_FILE`, как и для блокнота. Не отправляйте `.env` в Git.

В отдельном терминале из корня репозитория:

```bash
uv sync --locked
uv run --locked gpt2giga --env-path "$PWD/.env"
```

Веб-сервер слушает `http://127.0.0.1:8090`. Оставьте его работать,
пока выполняете ячейки Responses и Messages в JupyterLab. Оба примера
передают историю явно; в выбранной версии шлюза префикс `/v1` также
выбирает классический GigaChat API v1 для этих маршрутов.

[Документация GPT2GIGA](https://ai-forever.github.io/gpt2giga/) ·
[скилл GPT2GIGA](https://github.com/trashchenkov/gigachat-skills/tree/main/gpt2giga).

## Остальные материалы

- [LiteLLM и Codex](../demos/codex/README.md#codex-setup): шлюз для AI Studio и отдельный профиль CLI.
- Полные тела сетевых запросов и ответов можно посмотреть в блокноте:
  в разделе вызовов инструментов установите `SHOW_FULL_JSON = True`.
  Заголовки авторизации не выводятся.
- AI Studio: [генерация, потоковые ответы и вызов функций](https://aistudio.giga.chat/docs/api/chat.md),
  [модели и эмбеддинги](https://aistudio.giga.chat/docs/api/models.md),
  [лимиты и ошибки](https://aistudio.giga.chat/docs/api/errors.md).
- [Подключение агентских клиентов, в том числе Pi](https://github.com/trashchenkov/gigachat-skills/tree/main/gigachat-harnesses).

[К указателям вебинара](../README.md).
