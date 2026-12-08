<a name="python-sdk"></a>

### Тот же запрос через Python SDK

SDK — библиотека-клиент: собирает HTTP-запрос и превращает JSON ответа
в Python-объекты. Здесь уже установлены оба SDK; команды запуска и настройки
из [быстрого старта](README.md#quick-start) остаются теми же.

**Классический GigaChat API.** `GigaChat()` читает настройки из окружения,
которое мы заполнили в начале блокнота. SDK сам получает токен по OAuth.
Передаём тот же вопрос, что и в примерах на HTTP. Для v1 используем
`client.chat(...)` и строку, для v2 — `client.chat.create(...)` и список
частей. Изменение метода клиента связано с изменением формата запроса.

[Документация SDK GigaChat](https://github.com/ai-forever/gigachat) ·
[Скилл: текстовые запросы через GigaChat SDK](https://github.com/trashchenkov/gigachat-skills/tree/main/gigachat-sdk-chat)
