### Тот же вопрос в AI Studio

Сейчас меняем **сервис**, а не версию классического API. `GigaChat 4` — семейство
моделей, а `/v1` в адресе AI Studio — часть маршрута API. По одному этому
суффиксу нельзя понять, о каком сервисе и какой модели идёт речь.

| Что настраиваем | Где искать |
|---|---|
| Адрес метода | [Документация AI Studio: генерация](https://aistudio.giga.chat/docs/api/chat.md), `POST /v1/chat/completions` |
| Ключ | [AI Studio → API-ключи](https://aistudio.giga.chat/api-keys); OAuth-запрос для этого ключа не нужен |
| Идентификатор модели | [Список моделей](https://aistudio.giga.chat/docs/api/models.md): `GET /v1/models` с ключом AI Studio, поле `data[].id` |

В занятии используем `GigaChat-4-708B-A41B`. Чтобы попробовать другую доступную
модель, замените значение `STUDIO_MODEL` в ячейке настроек. Это поле запроса
`model`, поэтому отдельная переменная окружения для него не нужна.

В [быстром старте AI Studio](https://aistudio.giga.chat/docs/api/index.md)
указан заголовок `Authorization: Bearer …`, а имена переменных окружения
не заданы. В `.env` используем стандарт OpenAI Python SDK:
`OPENAI_API_KEY` — **ключ AI Studio**, `OPENAI_BASE_URL` —
`https://api.aistudio.giga.chat/v1`. Блокнот берёт эту пару только из
локального `.env`, чтобы не подхватить ключ другого сервиса из окружения.
Это делает [ячейка настроек](#oauth): `studio_key()` читает ключ,
а `STUDIO` содержит базовый URL. При ручном запросе дописываем к нему
`/chat/completions`, SDK добавляет этот путь сам.

[Инструкция для агента (скилл): прямой OpenAI-совместимый API GigaChat](https://github.com/trashchenkov/gigachat-skills/tree/main/gigachat-compatible-api)
