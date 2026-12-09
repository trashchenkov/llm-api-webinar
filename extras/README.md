# Шлюзы и дополнительные материалы

[К материалам занятия](../README.md)

Для прямых запросов к GigaChat и AI Studio шлюз не нужен.
В занятии он появляется, когда надо перевести формат API или выбрать площадку
по одному имени модели.

| Пример | Шлюз | Локальный адрес |
|---|---|---|
| Responses и Messages в блокноте | GPT2GIGA → GigaChat API | `http://127.0.0.1:8090` |
| Переключение AI Studio / Cloud.ru | LiteLLM → выбранная площадка | `http://127.0.0.1:4001` |
| Практика с Codex | LiteLLM → AI Studio | `http://127.0.0.1:4000` |

<a name="local-gpt2giga"></a>

## GPT2GIGA для Responses и Messages

Клиент отправляет запрос в формате OpenAI Responses или Anthropic Messages.
GPT2GIGA переводит его в GigaChat API, получает ответ модели и возвращает
его в формате клиента.

Шлюз возьмёт учётные данные GigaChat из `.env`. Дополнительный пароль
не нужен: учебная конфигурация слушает только `127.0.0.1`.
Для соединения с классическим GigaChat действуют те же [настройки TLS](../README.md#quick-start),
что и в блокноте. Если для учебного запуска выбран
`GIGACHAT_VERIFY_SSL_CERTS=False`, оставьте `GIGACHAT_CA_BUNDLE_FILE` пустым.

Запустите во втором терминале из корня материалов:

```bash
uv sync --locked
uv run --locked gpt2giga
```

Пока выполняете примеры в JupyterLab, оставьте этот терминал открытым.
Для остановки нажмите Ctrl+C. Шлюз доступен на `127.0.0.1:8090`. Префикс `/v1`
выбирает GigaChat API v1 на стороне шлюза.

Если `.env` остался от предыдущей версии, замените настройки шлюза
на следующие (ключ GigaChat оставьте как есть):

```dotenv
GPT2GIGA_MODE=DEV
GPT2GIGA_HOST=127.0.0.1
GPT2GIGA_PORT=8090
GPT2GIGA_ENABLE_API_KEY_AUTH=False
```

Не открывайте стенд без авторизации в сеть и не меняйте `127.0.0.1`
на `0.0.0.0`.

- [Документация GPT2GIGA](https://ai-forever.github.io/gpt2giga/).
- [Примеры настройки](https://github.com/trashchenkov/gigachat-skills/tree/main/gpt2giga).

<a id="litellm-providers"></a>

## LiteLLM для двух площадок

В [конфигурации](litellm-providers.yaml) два имени: `gigachat-ai-studio`
и `gigachat-cloudru`. Клиент обращается к одному локальному адресу,
а поле `model` определяет, куда шлюз отправит запрос.

Для запуска нужны Docker и настройки в `.env`:

- `OPENAI_API_KEY` — ключ AI Studio;
- `CLOUDRU_API_KEY` — ключ Cloud.ru;
- `CLOUDRU_MODEL` — идентификатор модели из каталога Cloud.ru.

Из корня материалов, в Bash:

```bash
env_value() {
  uv run --locked python -c 'import sys; from dotenv import dotenv_values; print(dotenv_values(".env", interpolate=False).get(sys.argv[1]) or "")' "$1"
}
OPENAI_API_KEY="$(env_value OPENAI_API_KEY)"
CLOUDRU_API_KEY="$(env_value CLOUDRU_API_KEY)"
CLOUDRU_MODEL="$(env_value CLOUDRU_MODEL)"
: "${OPENAI_API_KEY:?Добавьте ключ AI Studio в .env}"
: "${CLOUDRU_API_KEY:?Добавьте ключ Cloud.ru в .env}"
: "${CLOUDRU_MODEL:?Укажите ID модели Cloud.ru в .env}"
CLOUDRU_LITELLM_MODEL="openai/$CLOUDRU_MODEL"
printf 'Введите временный пароль локального шлюза: '
IFS= read -r -s LITELLM_MASTER_KEY
printf '\n'
: "${LITELLM_MASTER_KEY:?Введите пароль шлюза}"
export OPENAI_API_KEY CLOUDRU_API_KEY CLOUDRU_LITELLM_MODEL LITELLM_MASTER_KEY
docker run --rm -p 127.0.0.1:4001:4000 \
  --env OPENAI_API_KEY --env CLOUDRU_API_KEY --env CLOUDRU_LITELLM_MODEL --env LITELLM_MASTER_KEY \
  --mount "type=bind,src=$PWD/extras/litellm-providers.yaml,dst=/tmp/litellm.yaml,readonly" \
  ghcr.io/berriai/litellm:v1.111.1 --config /tmp/litellm.yaml --port 4000
unset OPENAI_API_KEY CLOUDRU_API_KEY CLOUDRU_LITELLM_MODEL LITELLM_MASTER_KEY
```

Теперь выполните пример [LiteLLM в блокноте](../llm-api.ipynb#litellm-switch).
При запросе пароля введите тот, который задали при запуске шлюза.
Ключи площадок остаются у LiteLLM.

В выводе видно, какая площадка ответила и с каким HTTP-статусом.
После занятия остановите контейнер клавишами Ctrl+C.

Для Codex используется [другая конфигурация LiteLLM](../demos/codex/README.md#codex-setup):
она также переводит Responses в Chat Completions. Оба примера можно держать
запущенными одновременно, поскольку они используют разные порты.

## Документация

- AI Studio: [запросы, поток и функции](https://aistudio.giga.chat/docs/api/chat.md),
  [модели](https://aistudio.giga.chat/docs/api/models.md),
  [ошибки и ограничения](https://aistudio.giga.chat/docs/api/errors.md).
- GigaChat: [API](https://developers.sber.ru/docs/ru/gigachat/api/main),
  [запросы v2](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/post-chat-v-2).
- [LiteLLM: поддерживаемые API](https://docs.litellm.ai/docs/supported_endpoints).
- [Настройка Pi и Codex для GigaChat](https://github.com/trashchenkov/gigachat-skills/tree/main/gigachat-harnesses).
- [Материалы МФТИ, использованные как основа подачи](https://github.com/trashchenkov/mipt_llm_api).

Чтобы посмотреть полные тела запросов и ответов в разделе инструментов,
установите `SHOW_FULL_JSON = True`. Заголовки авторизации в вывод не попадают.
