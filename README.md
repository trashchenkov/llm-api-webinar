# API языковых моделей: от HTTP-запроса до Codex CLI

Материалы дополнительного вебинара «Разработка ИИ-агентов». Сравним три
способа отправить запрос к GigaChat, разберём вызов инструмента и подключим
GigaChat 4 к Codex CLI, чтобы исправить отмену хода в Sokoban.

- [Блокнот Jupyter](llm-api.ipynb)
- [Слайды (PDF)](slides/llm-api-webinar.pdf)
- [Быстрый старт](#быстрый-старт) · [Демо Codex](demos/codex/README.md#демо-codex)

## Разделы вебинара

<a name="quick-start"></a>

### Быстрый старт

**Для блокнота нужны Git и [uv](https://docs.astral.sh/uv/).**

```bash
git clone https://github.com/trashchenkov/llm-api-webinar.git
cd llm-api-webinar
uv sync --locked
```

Если материалы уже скачаны, откройте терминал в их папке и выполните
только `uv sync --locked`. Эта команда ставит зависимости Python, но не Codex CLI.

**Для практики с Codex** дополнительно нужны Node.js с npm и запущенный
Docker. Codex CLI — программа для терминала: она передаёт задачу модели,
читает и редактирует файлы в рабочей папке, запускает команды и тесты.
Для одного только блокнота Codex, Node.js и Docker не нужны.

Для запросов к API заведите локальный `.env` из шаблона, не перезаписывая уже
настроенный файл.

```bash
test -f .env || cp .env.example .env
```

Где взять ключи для повторения дома:

- GigaChat API v1/v2: [личный кабинет Sber Developers](https://developers.sber.ru/studio/workspaces/my-space/get/gigachat-api)
  и [документация](https://developers.sber.ru/docs/ru/gigachat/api/main). Настройки в `.env` — `GIGACHAT_*`.
- [AI Studio](https://aistudio.giga.chat/): [API-ключи](https://aistudio.giga.chat/api-keys)
  и [документация](https://aistudio.giga.chat/docs/api). В `OPENAI_API_KEY` записываем
  **ключ AI Studio**, не ключ OpenAI. Эти два имени (`OPENAI_API_KEY` и `OPENAI_BASE_URL`)
  предусмотрены Python SDK OpenAI.

Для чтения блокнота ключи не нужны.
[Скиллы по работе с GigaChat](https://github.com/trashchenkov/gigachat-skills)
можно использовать со своим агентом, чтобы подключить нужный API.

Codex CLI для демо: если он уже установлен, сначала проверьте версию. Для
воспроизведения стенда использовали **0.172.0**; не меняйте рабочую установку
только ради занятия. Для чистого учебного окружения с Node.js и npm:

```bash
npm install -g @openai/codex@0.172.0
codex --version
```

[Официальные способы установки Codex CLI](https://github.com/openai/codex#quickstart).
Эта команда только устанавливает программу. Как выбрать модель и запустить
её с Codex, описано в разделе [«Подключение Codex»](#подключение-codex).

```bash
uv run --locked jupyter lab llm-api.ipynb
```

Начните с раздела **OAuth**. Первая ячейка читает настройки, следующая запрашивает
токен. HTTP-примеры и примеры с SDK выполняются в том же окружении Jupyter.
Прямые запросы к AI Studio используют ключ AI Studio; OAuth нужен классическим v1/v2.

### OAuth

В блокноте: получение токена для GigaChat API v1/v2 и отличие от ключа AI Studio.

<a name="api-text"></a>

### Текстовые запросы

В блокноте: один вопрос через GigaChat API v1/v2 и GigaChat 4 в AI Studio,
затем тот же запрос через Python SDK.

<a name="tool-calls"></a>

### Вызовы инструментов

В блокноте: один вопрос и одна функция в пяти форматах. Для
Responses и Messages [запустите локальный GPT2GIGA](extras/README.md) в отдельном
терминале из того же окружения Python.

<a name="gateways"></a>

### Шлюзы

В блокноте: прямое подключение, LiteLLM и GPT2GIGA — какой запрос куда передаётся.

<a name="codex-setup"></a>

### Подключение Codex

[Запуск LiteLLM и отдельного профиля Codex CLI](demos/codex/README.md#подключение-codex).

<a name="codex-demo"></a>

### Демо Codex

[Стартовая игра, задание и команда запуска](demos/codex/README.md#демо-codex).

<a name="codex-verify"></a>

### Проверка результата

[Как посмотреть изменения, прогнать тесты и проверить отмену хода](demos/codex/README.md#проверка-результата).

<a name="trace"></a>

### Трасса выполнения

В блокноте: как разобрать журнал своего запуска Codex.

<a name="extras"></a>

### Приложения

[Приложения](extras/README.md). Дополнительные примеры, документация и инструкции по запуску.
