# Codex CLI · отмена хода в Sokoban

[К материалам вебинара](../../README.md). LiteLLM запускается локально и
переводит запросы Responses в Chat Completions. Модель отвечает в AI Studio;
файлы читает и меняет Codex на вашем компьютере.

<a name="codex-setup"></a>

## Подключение Codex

Пример проверен на чистой копии игры через Codex CLI 0.172.0 и LiteLLM 1.111.1
с GigaChat 4 708B в AI Studio. Перед запуском проверьте, что Docker работает и
[Codex CLI установлен](../../README.md#quick-start).

Для шлюза придумайте отдельный временный ключ. Он нужен только для связи
между Codex и LiteLLM. Не используйте в этой роли ключ AI Studio.

**Терминал 1: LiteLLM.** Запишите ключ AI Studio в `.env` в корне
репозитория по [быстрому старту](../../README.md#quick-start). Откройте
папку `demos/codex/`: команда прочитает ключ AI Studio из файла сама,
а ввести попросит только временный ключ шлюза. Не включайте `set -x`.

```bash
OPENAI_API_KEY="$(uv run --locked --project ../.. python -c '
from dotenv import dotenv_values
key = dotenv_values("../../.env", interpolate=False).get("OPENAI_API_KEY")
if not key:
    raise SystemExit("Добавьте ключ AI Studio в OPENAI_API_KEY файла .env в корне.")
print(key)
')"
: "${OPENAI_API_KEY:?В .env нужен ключ AI Studio}"
printf 'Введите временный ключ шлюза: '
IFS= read -r -s LITELLM_MASTER_KEY
printf '\n'
: "${LITELLM_MASTER_KEY:?Введите ключ шлюза}"
{
  printf '%s\n' "$OPENAI_API_KEY" "$LITELLM_MASTER_KEY"
} | docker run -i --rm -p 127.0.0.1:4000:4000 \
    --mount "type=bind,src=$PWD/litellm.yaml,dst=/tmp/litellm.yaml,readonly" \
    --entrypoint /bin/sh ghcr.io/berriai/litellm:v1.111.1 -c '
      set -eu
      IFS= read -r OPENAI_API_KEY
      IFS= read -r LITELLM_MASTER_KEY
      export OPENAI_API_KEY LITELLM_MASTER_KEY
      exec litellm --host 0.0.0.0 --port 4000 --config /tmp/litellm.yaml
    '
```

Оставьте этот терминал открытым: в нём работает шлюз.

**Терминал 2: Codex.** Откройте ту же папку `demos/codex/` и введите
**тот же временный ключ шлюза**. Ключ AI Studio сюда вводить не нужно.
Команды ниже создают отдельный `CODEX_HOME` и не меняют ваш обычный профиль.

```bash
printf 'Повторите временный ключ шлюза: '
IFS= read -r -s LITELLM_CLIENT_KEY
printf '\n'
: "${LITELLM_CLIENT_KEY:?Введите ключ шлюза}"
export LITELLM_CLIENT_KEY

DEMO="$PWD"
DEMO_CODEX_HOME="$(mktemp -d)"
uv run --locked --project "$DEMO/../.." python "$DEMO/catalog.py" \
  > "$DEMO_CODEX_HOME/catalog.json"
sed "s|__CATALOG__|$DEMO_CODEX_HOME/catalog.json|" \
  "$DEMO/codex.config.toml" > "$DEMO_CODEX_HOME/config.toml"
```

В [настройках LiteLLM](litellm.yaml) видно, куда шлюз отправляет запрос.
В [настройках Codex](codex.config.toml) — адрес шлюза и
`wire_api = "responses"`. Codex работает в песочнице `workspace-write`.
После настройки [откройте команды запуска Codex в копии игры](#codex-demo).

<a name="codex-demo"></a>

## Демо Codex

Из того же терминала сделайте одноразовую копию игры. Git нужен для видимого
и проверяемого diff; временный коммит никуда не отправляется.

```bash
DEMO="${DEMO:-$PWD}"   # если переменная еще не задана, находимся в demos/codex/
CASE_DIR="$(mktemp -d)"
cp "$DEMO/start/"* "$CASE_DIR/"
cd "$CASE_DIR"
git init -q
git add -- index.html game.js game.test.cjs
git -c user.name=Demo -c user.email=demo@example.invalid \
  -c commit.gpgsign=false commit -qm 'Стартовая версия игры'
```

Откройте `index.html` из копии. Три раза нажмите стрелку вправо, чтобы
довести ящик до цели. Нажмите **Ctrl+Z**: ящик и надпись «Победа!»
останутся на месте. Один из автоматических тестов повторяет эти действия
и проверяет, что после отмены ящик вернулся на предыдущую клетку и
надпись исчезла.

Запустите шесть заранее написанных тестов: два из `game.test.cjs`
рядом с игрой и четыре из `verify_offline.cjs` вне рабочей папки агента.
В исходной игре проходит только проверка обычного хода. Остальные пять
проверяют отмену и пока не проходят.

```bash
CASE_DIR="$PWD" node --test --test-reporter=tap game.test.cjs "$DEMO/verify_offline.cjs"
```

После подготовки профиля запустите из **той же** копии игры. `--json`
выводит события Codex по одному на строку. `tee` сохраняет их во
временный файл вне папки игры, а `trace.py` показывает в терминале
сводку команд, правок и тестов. В блокноте будем разбирать события из
этого же запуска.

```bash
TRACE="$(mktemp)"
set -o pipefail
CODEX_HOME="$DEMO_CODEX_HOME" codex exec --sandbox workspace-write --ephemeral --json -- \
  'Добавь в Sokoban отмену хода по Ctrl+Z и Cmd+Z. Восстанавливай игрока, ящик, счётчик и состояние победы. Заблокированное движение не должно попадать в историю; сброс игры очищает историю. Измени только game.js. Тесты не меняй. Запусти node --test --test-reporter=tap game.test.cjs после правки.' \
  | tee "$TRACE" \
  | uv run --locked --project "$DEMO/../.." python -u "$DEMO/trace.py"
```

Если запрос прервётся, терминал покажет ошибку. Например, HTTP 429
означает ограничение частоты запросов. Это ещё не результат задачи:
посмотрите состояние файлов и тестов, прежде чем запускать снова.

<a name="codex-verify"></a>

## Проверка результата

Сами смотрим изменения, запускаем оба набора тестов и проверяем отмену в игре:

```bash
git diff --stat
git diff -- game.js
git diff --exit-code -- index.html game.test.cjs
CASE_DIR="$PWD" node --test --test-reporter=tap game.test.cjs "$DEMO/verify_offline.cjs"
```

Успешный результат тестов: `# tests 6`, `# pass 6`, `# fail 0`.
Откройте `index.html` из папки копии как обычный файл в браузере
(или обновите уже открытую вкладку). Локальный веб-сервер не нужен.
Сдвиньте ящик и нажмите **Ctrl+Z** или **Command+Z**: положение игрока
и ящика, счётчик и состояние победы должны вернуться к предыдущему ходу.

Покажите события **своего запуска** в разделе
[«Трасса выполнения»](https://trashchenkov.github.io/llm-api-webinar/llm-api.html#trace). Чтобы узнать путь к журналу,
выполните `printf '%s\n' "$TRACE"` в терминале, где запускали Codex.
В журнал могут попасть локальные пути и вывод команд. Оставьте его на компьютере.
