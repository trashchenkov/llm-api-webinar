# Документация и материалы

[К материалам занятия](README.md)

Здесь собраны ссылки для повторения примеров и дальнейшего чтения.
Версии Python-библиотек занятия закреплены в `pyproject.toml` и `uv.lock`;
документация по ссылкам может описывать более новые версии.

## Материалы МФТИ

[Репозиторий курса «Разработка и внедрение AI-агентов»](https://github.com/trashchenkov/mipt_llm_api)
использован как ориентир для подачи: одна сквозная задача, разбор запросов
и ответов, затем полный обмен с пользовательской функцией.

- [От API языковой модели к LangChain](https://github.com/trashchenkov/mipt_llm_api/tree/main/llm_api_to_langchain).
- [LangChain и Deep Agents](https://github.com/trashchenkov/mipt_llm_api/tree/main/langchain_deep_agents).

## GigaChat API

| Тема | Документация |
|---|---|
| Подключение и авторизация | [Начало работы с GigaChat API](https://developers.sber.ru/docs/ru/gigachat/api/main) |
| Запрос и ответ v1 | [Сгенерировать ответ](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/post-chat) |
| Запрос и ответ v2 | [Сгенерировать ответ V2](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/post-chat-v-2) |
| Режимы выбора функции v1 | [Режимы вызова функций](https://developers.sber.ru/docs/ru/gigachat/guides/functions/function-calling-modes) |
| Несколько функций в v2 | [Пример параллельных вызовов](https://github.com/ai-forever/gigachat/blob/main/examples/tools/parallel_function_calling.py) и [возврат результатов](https://github.com/ai-forever/gigachat/blob/main/examples/tools/parallel_function_calling_roundtrip.py) |
| Потоковая выдача | [Поток текста](https://developers.sber.ru/docs/ru/gigachat/guides/response-token-streaming) и [генерация аргументов функций](https://developers.sber.ru/docs/ru/gigachat/guides/functions/generating-arguments-for-custom-functions) |
| Кэширование контекста | [Заголовок X-Session-ID](https://developers.sber.ru/docs/ru/gigachat/guides/keeping-context), [подсчёт токенов](https://developers.sber.ru/docs/ru/gigachat/guides/counting-tokens) и [поля usage в v1/v2](https://developers.sber.ru/docs/ru/gigachat/guides/structured-output) |
| Документы и изображения | [Работа с файлами](https://developers.sber.ru/docs/ru/gigachat/guides/working-with-files) |
| Встроенные инструменты | [Вызов встроенных функций](https://developers.sber.ru/docs/ru/gigachat/guides/functions/calling-builtin-functions) |
| Python SDK | [Репозиторий gigachat](https://github.com/ai-forever/gigachat) |

## AI Studio и Cloud.ru

- [AI Studio: документация API](https://aistudio.giga.chat/docs/api).
- [AI Studio: получение ключа](https://aistudio.giga.chat/api-keys).
- [Cloud.ru Foundation Models: справочник API](https://cloud.ru/docs/foundation-models/ug/topics/api-ref).
- [Cloud.ru: обзор моделей и возможностей](https://cloud.ru/docs/foundation-models/ug/topics/overview__available__models).

Адрес сервиса, ключ и идентификатор модели выбираются для своей площадки.
Идентификатор берите из примера запроса к модели в вашем проекте.

## Chat Completions, Responses и Messages

| Тема | Документация |
|---|---|
| Chat Completions и Responses: вызовы функций | [OpenAI Function calling](https://developers.openai.com/api/docs/guides/function-calling) |
| Messages: описание функции и выбор инструмента | [Anthropic: Define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) |
| Messages: выполнение функции и возврат результата | [Anthropic: Handle tool calls](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) |

В занятии эти форматы используются для обращения к GigaChat напрямую
или через шлюз. Примеры из документации поставщиков показывают устройство
формата, а возможности конкретного маршрута проверяются отдельно.

## Шлюзы и готовые агенты

- [GPT2GIGA: документация](https://ai-forever.github.io/gpt2giga/).
- [LiteLLM: Responses API](https://docs.litellm.ai/docs/response_api).
- [Codex CLI: репозиторий и начало работы](https://github.com/openai/codex).
- [Настройка Pi и Codex для GigaChat](https://github.com/trashchenkov/gigachat-skills/tree/main/gigachat-harnesses).

Команды именно для этого занятия находятся в [приложениях](extras/README.md)
и [практике с Pi и Codex](demos/codex/README.md).
