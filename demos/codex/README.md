# Практика: Pi пишет тест, Codex добавляет Undo

[К материалам занятия](../../README.md)

В мини-Sokoban уже можно двигать ящик и выигрывать, но ещё нельзя отменять
ходы. Добавим Ctrl+Z и Cmd+Z. Pi сначала напишет тест на отмену победного
хода, затем Codex реализует нужное поведение. Оба агента используют
GigaChat 4 708B в AI Studio.

Здесь хорошо видно устройство агента: модель выбирает действие, программа
читает или меняет файл, результат возвращается модели. В конце проверим
результат обычным тестом и в браузере.

## Подготовка

Нужны ключ AI Studio в `.env`, окружение Python из [быстрого старта](../../README.md#быстрый-старт),
Git, Node.js, npm и Docker. Команды ниже рассчитаны на **Bash** в macOS/Linux
или WSL. Для одного блокнота Node.js и Docker не требуются.

В исходном стенде использовались **Node.js 22.19+**, **Pi 1.7.0**,
**Codex CLI 0.172.0** и **LiteLLM 1.111.1**. Эти версии сохранены в командах.
Если Codex ещё не установлен, для учебного окружения:

```bash
npm install -g @openai/codex@0.172.0
```

Проверьте программы. Первый вызов `npx` скачает Pi в кэш npm, поэтому
выполните его до занятия:

```bash
node --version
npx --yes --package @earendil-works/pi-coding-agent@1.7.0 pi --version
codex --version
```

Создайте рабочую копию игры из корня материалов. Все изменения агентов
будут происходить в этой временной папке:

```bash
DEMO="$PWD/demos/codex"
CASE_DIR="$(mktemp -d)"
cp "$DEMO/start/game.js" "$DEMO/start/index.html" "$DEMO/start/browser-harness.cjs" "$CASE_DIR/"
cd "$CASE_DIR"

git init -q
git add -- game.js index.html browser-harness.cjs
git -c user.name=Demo -c user.email=demo@example.invalid \
  -c commit.gpgsign=false commit -qm 'Стартовая игра'
```

Откройте `index.html` из рабочей папки в браузере. Три нажатия вправо дают
победу, Ctrl+Z пока ничего не делает. После добавления Undo он должен
вернуть состояние после второго хода.

Оставьте этот терминал открытым: переменные `DEMO` и `CASE_DIR`
понадобятся в следующих командах.

<a name="pi-test"></a>

## 1. Тест в Pi

Pi отправляет Chat Completions прямо в AI Studio. В [настройках](pi.models.json)
видны адрес сервиса, модель и ссылка на переменную с ключом.
Создадим отдельную папку настроек Pi:

```bash
PI_CONFIG="$(mktemp -d)"
cp "$DEMO/pi.models.json" "$PI_CONFIG/models.json"
AI_STUDIO_KEY="$(uv run --locked --project "$DEMO/../.." python -c '
import sys
from dotenv import dotenv_values
print(dotenv_values(sys.argv[1], interpolate=False).get("OPENAI_API_KEY") or "")
' "$DEMO/../../.env")"
: "${AI_STUDIO_KEY:?Добавьте ключ AI Studio в OPENAI_API_KEY файла .env}"
```

В [задании](undo-test-prompt.txt) просим проверить конкретное поведение:
два хода вправо, снимок состояния, победный ход, Ctrl+Z, сравнение со снимком.
`browser-harness.cjs` позволяет выполнить этот сценарий в Node.js:
он запускает настоящий обработчик клавиатуры игры с небольшой заменой DOM.

На этом шаге Pi доступны чтение файлов упражнения и запись только
`undo.test.cjs`. Это ограничение задано [расширением](pi-test-only.ts).

```bash
PI_TRACE="$(mktemp)"
OPENAI_API_KEY="$AI_STUDIO_KEY" npm_config_ignore_scripts=true \
  npx --yes --package @earendil-works/pi-coding-agent@1.7.0 pi \
  --agent-dir "$PI_CONFIG" -p --mode json --no-session \
  --no-mcp --no-extensions --no-skills --no-context-files --tools read,write \
  --extension "$DEMO/pi-test-only.ts" \
  --provider gigachat-studio --model GigaChat-4-708B-A41B \
  -- "$(cat "$DEMO/undo-test-prompt.txt")" > "$PI_TRACE"
unset AI_STUDIO_KEY
```

Откройте созданный тест, затем запустите его:

```bash
git status --short
git diff HEAD --exit-code -- game.js index.html browser-harness.cjs
node --test --test-reporter=tap undo.test.cjs
```

Сейчас ожидаем падение на сравнении состояний после Ctrl+Z.
Ошибка синтаксиса или импорта означает, что сначала нужно поправить тест.

Сохраните падающий тест в Git. На следующем шаге его содержание останется
тем же — меняться будет игра:

```bash
git add -- undo.test.cjs
git -c user.name=Demo -c user.email=demo@example.invalid \
  -c commit.gpgsign=false commit -qm 'Тест на отмену хода'
TEST_COMMIT="$(git rev-parse HEAD)"
```

<a name="codex-setup"></a>

## 2. Подключение Codex

Codex использует Responses API. В нашем стенде LiteLLM принимает Responses
и преобразует его в Chat Completions для AI Studio.

В **новом терминале** перейдите в `demos/codex` внутри материалов и запустите
шлюз. Ключ AI Studio читается из `.env`. Для обращения к локальному шлюзу
задайте отдельный временный пароль:

```bash
OPENAI_API_KEY="$(uv run --locked --project ../.. python -c '
from dotenv import dotenv_values
print(dotenv_values("../../.env", interpolate=False).get("OPENAI_API_KEY") or "")
')"
: "${OPENAI_API_KEY:?Добавьте ключ AI Studio в OPENAI_API_KEY файла .env}"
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

Оставьте этот терминал работать. Вернитесь в первый терминал с игрой
и введите тот же пароль. Команды создадут отдельный профиль Codex:

```bash
printf 'Повторите временный ключ шлюза: '
IFS= read -r -s LITELLM_CLIENT_KEY
printf '\n'
: "${LITELLM_CLIENT_KEY:?Введите ключ шлюза}"
export LITELLM_CLIENT_KEY

DEMO_CODEX_HOME="$(mktemp -d)"
uv run --locked --project "$DEMO/../.." python "$DEMO/catalog.py" \
  > "$DEMO_CODEX_HOME/catalog.json"
sed "s|__CATALOG__|$DEMO_CODEX_HOME/catalog.json|" \
  "$DEMO/codex.config.toml" > "$DEMO_CODEX_HOME/config.toml"
```

В [конфигурации Codex](codex.config.toml) адрес `127.0.0.1:4000` ведёт
в LiteLLM, а в [конфигурации LiteLLM](litellm.yaml) указан адрес AI Studio.
`catalog.py` добавляет учебное имя модели в каталог установленного Codex;
его поля зависят от версии CLI.

<a name="codex-demo"></a>

## 3. Codex добавляет отмену хода

Передаём агенту [задание](undo-fix-prompt.txt): прочитать тест, изменить
`game.js`, выполнить тест и сообщить результат. Журнал JSONL сохраняется
в `$TRACE`, а `trace.py` показывает короткую сводку действий:

```bash
TRACE="$(mktemp)"
set -o pipefail
CODEX_HOME="$DEMO_CODEX_HOME" codex exec --sandbox workspace-write --ephemeral --json -- \
  "$(cat "$DEMO/undo-fix-prompt.txt")" \
  | tee "$TRACE" \
  | uv run --locked --project "$DEMO/../.." python -u "$DEMO/trace.py"
```

Во время работы обращайте внимание на чтение файлов, правку кода
и запуск теста. Если запрос прервался, сначала посмотрите, что агент
уже успел изменить.

<a name="codex-verify"></a>

## 4. Проверка результата

Сравните игру с коммитом, где сохранён тест, и запустите этот тест сами:

```bash
git status --short
git diff "$TEST_COMMIT" --exit-code -- undo.test.cjs index.html browser-harness.cjs
git diff "$TEST_COMMIT" -- game.js
node --test --test-reporter=tap undo.test.cjs
```

Обновите страницу игры и проверьте три сценария:

1. **Отмена после победы.** Трижды вправо, затем Ctrl+Z. Ящик сходит с цели,
   счётчик становится равен двум, надпись «Победа!» исчезает. На macOS
   повторите с Cmd+Z.
2. **Попытка пройти в стену.** Начните заново, нажмите вправо, вниз,
   затем Ctrl+Z. Игрок должен вернуться на старт, счётчик — на ноль.
3. **Сброс игры.** Сделайте ход, нажмите «Заново», затем Ctrl+Z.
   Игра должна остаться в начальном состоянии.

В разделе «Трасса выполнения» [блокнота](../../llm-api.ipynb) можно разобрать
полный журнал из `$TRACE`. Сопоставьте события с тем, что видели в терминале.

<a id="offline-demo"></a>

## Если сеть или модель подвели

В папке [solutions](solutions/) есть подготовленные тест и реализация Undo.
С ними можно показать тот же переход от падающего теста к работающей игре
без обращений к модели. Это **готовое решение**, а не запись запуска агента.

В первом терминале создайте ещё одну копию игры, чтобы сохранить результат
живой попытки:

```bash
OFFLINE_CASE="$(mktemp -d)"
cp "$DEMO/start/"* "$OFFLINE_CASE/"
cp "$DEMO/solutions/undo.test.cjs" "$OFFLINE_CASE/"
cd "$OFFLINE_CASE"
node --test --test-reporter=tap undo.test.cjs
```

Тест должен упасть: в исходной игре нет Undo. Теперь скопируйте готовую
реализацию и повторите **тот же тест**:

```bash
cp "$DEMO/solutions/game.js" game.js
node --test --test-reporter=tap undo.test.cjs
```

Второй запуск должен пройти. Откройте `index.html` и повторите отмену
победного хода. Дополнительные проверки Cmd+Z, стены и сброса:

```bash
cp "$DEMO/solutions/undo-edge.test.cjs" .
node --test --test-reporter=tap undo.test.cjs undo-edge.test.cjs
```

Если переходите сразу к резервному показу, сначала задайте `DEMO` абсолютным
путём к `demos/codex` в распакованных материалах.
