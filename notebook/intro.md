# API языковых моделей: от HTTP-запроса до Codex CLI

[Материалы вебинара](README.md) · [Презентация](https://trashchenkov.github.io/llm-api-webinar/slides/preview/index.html) · [PDF](slides/llm-api-webinar.pdf) · [Демо Codex](demos/codex/README.md) · [Глоссарий](GLOSSARY.md)

**Маршрут:** [Быстрый старт](README.md#quick-start) → [OAuth](#oauth) →
[Текстовые запросы](#api-text) → [Python SDK](#python-sdk) →
[Вызовы инструментов](#tool-calls) → [Шлюзы](#gateways) →
[Подключение Codex](#codex-setup) → [Трасса выполнения](#trace) →
[Приложения](#extras).

В блокноте разберём, как клиент общается с моделью по HTTP. Затем подключим
GigaChat к Codex CLI и проверим, что агент смог исправить игру.

Если хотите увидеть исходную ошибку заранее, [откройте игру в браузере](https://trashchenkov.github.io/llm-api-webinar/demos/codex/start/index.html)
или запустите файл `demos/codex/start/index.html` из скачанной папки. Сдвиньте ящик и нажмите **Ctrl+Z**: отмена ещё не работает.
Для запуска блокнота этот шаг необязателен.

### Как работать с блокнотом

1. Начните с [быстрого старта](README.md#quick-start): там подготовка
   окружения, шаблон `.env` и установка Codex CLI. Для запросов понадобятся
   ключ авторизации GigaChat API и отдельный ключ AI Studio.
2. Выполняйте ячейки раздела по порядку. Сравнивая два запроса, смотрите
   на адрес, тело и статус. В разделе инструментов отдельно проверяйте,
   что вернула модель и что выполнило приложение.
3. Для двух примеров в конце блока инструментов понадобится запущенный
   [локальный GPT2GIGA](extras/README.md#local-gpt2giga). Сетевые ячейки
   расходуют токены. Не добавляйте `.env` в Git и не выводите его на экран.

### Кабинеты, документация и скиллы

| API | Где получить ключ | Что открыть при работе |
|---|---|---|
| Классический GigaChat API v1/v2 | [Личный кабинет GigaChat API на Sber Developers](https://developers.sber.ru/studio/workspaces/my-space/get/gigachat-api) | [Справка GigaChat API: OAuth, REST и SDK](https://developers.sber.ru/docs/ru/gigachat/api/main) |
| GigaChat 4 через AI Studio | [AI Studio](https://aistudio.giga.chat/) → [API-ключи](https://aistudio.giga.chat/api-keys) | [Документация AI Studio](https://aistudio.giga.chat/docs/api) · [Быстрый старт с запросами](https://aistudio.giga.chat/docs/api/index.md) |

[Скиллы Сергея Тращенкова по работе с GigaChat](https://github.com/trashchenkov/gigachat-skills)
можно дать своему агенту как инструкции для подключения API. Начните со
[скилла по выбору интеграции](https://github.com/trashchenkov/gigachat-skills/tree/main/gigachat-navigation).
Дальше в блокноте ссылки ведут к скиллу для конкретного шага.
