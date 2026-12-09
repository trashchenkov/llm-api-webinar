# API языковых моделей: GigaChat, OpenAI и Anthropic

Один пример — игра Sokoban — проходит через всё занятие. Сначала отправим
модели вопрос, затем дадим ей функцию для чтения данных об уровне.
Посмотрим, как эти же действия записываются в разных API. В конце подключим
GigaChat к Pi и Codex: первый напишет тест, второй добавит в игру отмену хода.

## Материалы

- [Блокнот занятия](llm-api.ipynb).
- [Слайды (PDF)](slides/llm-api-webinar.pdf).
- [Практика с Pi и Codex](demos/codex/README.md).
- [Шлюзы и дополнительные ссылки](extras/README.md).
- [Документация и источники](SOURCES.md).

Во всех сетевых примерах используется GigaChat. Названия OpenAI и Anthropic
здесь обозначают форматы API и библиотеки-клиенты. Ключи этих компаний
для занятия не нужны.

<a name="quick-start"></a>

## Быстрый старт

Откройте терминал в папке `llm-api-webinar` из архива. Если берёте материалы
с GitHub, сначала клонируйте репозиторий:

```bash
git clone https://github.com/trashchenkov/llm-api-webinar.git
cd llm-api-webinar
```

Нужен [uv](https://docs.astral.sh/uv/getting-started/installation/): он установит
Python и закреплённые версии библиотек.

```bash
uv sync --locked
```

Создайте `.env` из шаблона и откройте его для редактирования:

```bash
test -f .env || cp .env.example .env
nano .env
```

Команда не перезапишет существующий `.env`. Впишите значения для нужных
площадок по таблице ниже. В `nano`: Ctrl+O, Enter, Ctrl+X. Для чтения
блокнота ключи не нужны. Не добавляйте `.env` в Git.

| Что запускаем | Настройки в `.env` | Где получить ключ |
|---|---|---|
| GigaChat API v1/v2 | `GIGACHAT_CREDENTIALS`, `GIGACHAT_SCOPE`, `GIGACHAT_MODEL` | [Sber Developers](https://developers.sber.ru/studio/workspaces/my-space/get/gigachat-api) |
| AI Studio | `OPENAI_API_KEY` | [AI Studio](https://aistudio.giga.chat/api-keys) |
| Сравнение с Cloud.ru | `CLOUDRU_API_KEY`, `CLOUDRU_MODEL` | Проект Cloud.ru Foundation Models |

`OPENAI_API_KEY` в этом проекте содержит **ключ AI Studio**. Такое имя
использует библиотека OpenAI; адрес сервиса задаётся отдельно в `OPENAI_BASE_URL`.
Ключ Cloud.ru нужен только для примеров сравнения площадок.

Модели у площадок разные: классическую выбирает `GIGACHAT_MODEL`, у AI Studio
и Cloud.ru свои идентификаторы. Так и задумано — сравниваем форматы API,
а не поколения моделей.

Если при OAuth для классического GigaChat получите `CERTIFICATE_VERIFY_FAILED`
и не хотите настраивать сертификат для локального учебного запуска, поменяйте
в `.env` одну строку:

```dotenv
GIGACHAT_VERIFY_SSL_CERTS=False
```

Устанавливать сертификат для занятия не нужно. Настройка относится только
к классическому GigaChat, не к AI Studio или Cloud.ru. Для рабочих ключей
оставьте проверку включённой. Если блокнот уже запущен, перезапустите ядро.

```bash
uv run --locked jupyter lab llm-api.ipynb
```

Выполняйте ячейки сверху вниз. Перед примерами Responses и Messages запустите
[GPT2GIGA](extras/README.md#local-gpt2giga) в отдельном терминале. Он использует классический ключ GigaChat;
отдельный пароль не нужен.

## Ход занятия

<a name="oauth"></a>

### 1. OAuth

Получаем токен для GigaChat API v1/v2. Разбираемся, чем ключ авторизации
отличается от токена доступа и почему AI Studio использует другой ключ.

<a name="api-text"></a>

### 2. Текстовые запросы

Отправляем один вопрос через v1, v2, AI Studio и Cloud.ru. Находим текст
в ответе, повторяем запрос через Python SDK и добавляем историю диалога.
В блокноте есть отдельный опыт по кэшированию для классического GigaChat API.

<a name="tool-calls"></a>

### 3. Вызовы инструментов

Объявляем функцию, получаем её имя и аргументы от модели, выполняем код
и возвращаем результат. Сравниваем GigaChat, Chat Completions, Responses
и Messages. Затем проверяем выбор инструмента, потоковые ответы и связь
результатов с ID вызовов.

<a name="gateways"></a>

### 4. Шлюзы

GPT2GIGA переводит Responses и Messages в GigaChat API.
LiteLLM позволяет переключать площадки, а в агентном демо соединяет
Codex с AI Studio.

<a name="pi-test"></a>

### 5. Тест в Pi

[Pi пишет тест](demos/codex/README.md#pi-test), который проверяет отмену
победного хода в Sokoban. В исходной игре отмена ещё не реализована,
поэтому тест должен упасть на сравнении состояний.

<a name="codex-setup"></a>

### 6. Подключение Codex

[Запускаем LiteLLM и настраиваем Codex](demos/codex/README.md#codex-setup)
для работы с той же моделью GigaChat в AI Studio.

<a name="codex-demo"></a>

### 7. Демо Codex

[Codex читает тест и реализует Undo](demos/codex/README.md#codex-demo).
Смотрим, какие файлы он читает и меняет, какие команды выполняет.

<a name="codex-verify"></a>

### 8. Проверка результата

[Запускаем тест самостоятельно](demos/codex/README.md#codex-verify)
и проверяем игру в браузере. Отчёт агента сопоставляем с изменениями файлов
и фактическим поведением игры.

<a name="trace"></a>

### 9. Трасса выполнения

Разбираем сохранённые события запуска Codex: запросы инструментов,
результаты команд и завершение работы.

## Если что-то не работает

| Симптом | Что проверить |
|---|---|
| `401` или `403` | Ключ относится к нужной площадке; для v1/v2 верен `scope` |
| `Connection refused` | Нужный шлюз запущен в отдельном терминале |
| `429` | Лимит запросов или квоту площадки; повторить позже |
| Нет вызова функции | Структуру ответа и поддержку выбранного режима у модели |
| Не удаётся провести агентное демо | [Готовый тест и решение для показа](demos/codex/README.md#offline-demo) |

Зависимости Python сохранены из исходного стенда. Версии Pi, Codex и LiteLLM
и команды их установки приведены в [практике](demos/codex/README.md).
