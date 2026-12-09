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
Git, Node.js, npm и `uv`. Практика с Pi и Codex рассчитана на **Bash** в macOS/Linux
или **WSL2**. Нативный Windows без WSL не подходит: в PowerShell не выполнятся
`mktemp`, `VAR=… команда` и `set -o pipefail`. Через PowerShell запускают только
шлюз LiteLLM. Для одного блокнота Node.js не требуется.

Сначала убедитесь, что доступны `node` и `curl` из того же терминала, где
будете показывать: Codex запускает тест в своём окружении, и Node должен
находиться по `PATH`. Если Node поставлен через nvm, `volta` или `asdf`,
запустите терминал с уже активированной версией.

Дальше понадобятся два разных терминала, не перепутайте их:

- **терминал с игрой** — в нём вы создаёте рабочую копию и запускаете обоих
  агентов. Все команды шагов 1 и 3 выполняются здесь.
- **терминал шлюза** — отдельное окно только для LiteLLM. Оно открывается
  один раз на шаге 2 и остаётся работать до конца показа.

Новый терминал открывается в той же папке, что и текущий. Переменные `DEMO`
и `CASE_DIR` между окнами не передаются, поэтому в окне шлюза сначала
переходят в папку репозитория.

В исходном стенде использовались **Node.js 22.19+**, **Pi 1.7.0**,
**Codex CLI 0.172.0** и **LiteLLM 1.111.1**. Версии Pi, Codex и LiteLLM зафиксированы.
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

Оставьте терминал с игрой открытым: переменные `DEMO` и `CASE_DIR`
понадобятся в следующих командах.

<a name="pi-test"></a>

## 1. Тест в Pi

**Терминал с игрой.** Pi отправляет Chat Completions прямо в AI Studio.
В [настройках](pi.models.json) видны адрес сервиса, модель и ссылка
на переменную с ключом.

Запустите Pi из рабочей копии игры. Вставьте блок целиком: он создаст
настройки в отдельной папке, откроет интерактивный Pi и передаст ему
[задание](undo-test-prompt.txt) — написать тест отмены победного хода.

```bash
(
  set -eu
  PI_CONFIG="$(mktemp -d)"
  cp "$DEMO/pi.models.json" "$PI_CONFIG/models.json"
  AI_STUDIO_KEY="$(uv run --locked --project "$DEMO/../.." python -c '
import sys
from dotenv import dotenv_values
print(dotenv_values(sys.argv[1], interpolate=False).get("OPENAI_API_KEY") or "")
' "$DEMO/../../.env")"
  : "${AI_STUDIO_KEY:?Добавьте ключ AI Studio в OPENAI_API_KEY файла .env}"

  OPENAI_API_KEY="$AI_STUDIO_KEY" npm_config_ignore_scripts=true \
    npx --yes --package @earendil-works/pi-coding-agent@1.7.0 pi \
    --agent-dir "$PI_CONFIG" --no-session \
    --no-mcp --no-extensions --no-skills --no-context-files --tools read,write \
    --extension "$DEMO/pi-test-only.ts" \
    --provider gigachat-studio --model GigaChat-4-708B-A41B \
    -- "$(cat "$DEMO/undo-test-prompt.txt")"
)
```

В окне Pi видно, как он читает `game.js` и `browser-harness.cjs`, затем
создаёт `undo.test.cjs`. [Расширение](pi-test-only.ts) разрешает Pi менять
только этот тест: игру пока исправлять не нужно.

Дождитесь ответа Pi и выйдите из него (Ctrl+D при пустом поле ввода).
Откройте `undo.test.cjs`: тест запоминает состояние после двух ходов,
делает третий, нажимает Ctrl+Z и сравнивает состояние со снимком. Снимок —
это позиции, счётчик и надпись, не картинка. Браузер для теста не открывается:
`browser-harness.cjs` вызывает тот же обработчик клавиатуры в Node.js.

Запустите тест сами из той же папки:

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

**Терминал шлюза.** Откройте **новое окно**. Сначала перейдите в папку,
куда склонирован репозиторий (в ней лежит `extras/`), затем запустите LiteLLM:

```bash
cd "$HOME/llm-api-webinar"        # ← ваш путь к репозиторию
test -f extras/run_litellm.py || { echo "Это не корень репозитория"; false; }
uv run --locked extras/run_litellm.py codex
```

Строка `test -f` ловит запуск не из той папки. При первом запуске `uv` скачает
зависимости в отдельное окружение. Ключ AI Studio берётся из `.env`. Шлюз
доступен только на `127.0.0.1:4000`, пароль ему не нужен.
Дождитесь строки `Uvicorn running on http://127.0.0.1:4000` и оставьте это окно
работать. Не выполняйте в нём остальные команды.

**Терминал с игрой.** Вернитесь в окно с игрой и создайте отдельный профиль
Codex. Строка с `: "${DEMO:?…}"` останавливает подготовку, если переменная
потеряна: иначе `catalog.json` и `config.toml` создадутся пустыми, и Codex
уйдёт на `api.openai.com` с ошибкой 401.

```bash
: "${DEMO:?Перейдите в терминал с рабочей копией игры, где задан DEMO}"
DEMO_CODEX_HOME="$(mktemp -d)"
uv run --locked --project "$DEMO/../.." python "$DEMO/catalog.py" \
  > "$DEMO_CODEX_HOME/catalog.json"
sed "s|__CATALOG__|$DEMO_CODEX_HOME/catalog.json|" \
  "$DEMO/codex.config.toml" > "$DEMO_CODEX_HOME/config.toml"
test -s "$DEMO_CODEX_HOME/catalog.json" && test -s "$DEMO_CODEX_HOME/config.toml" \
  || { echo "Профиль Codex пуст: проверьте DEMO и вывод catalog.py" >&2; }
curl -fsS -o /dev/null http://127.0.0.1:4000/v1/models \
  || echo "LiteLLM не отвечает: запустите extras/run_litellm.py codex" >&2
```

В [конфигурации Codex](codex.config.toml) адрес `127.0.0.1:4000` ведёт
в LiteLLM, а в [конфигурации LiteLLM](litellm.yaml) указан адрес AI Studio.
`catalog.py` добавляет учебное имя модели в каталог установленного Codex;
его поля зависят от версии CLI.

<a name="codex-demo"></a>

## 3. Codex добавляет отмену хода

**Терминал с игрой.** В том же окне, где остались `DEMO` и `DEMO_CODEX_HOME`,
запустите интерактивный Codex.
[Задание](undo-fix-prompt.txt) подставится в качестве первого сообщения.

```bash
CODEX_HOME="$DEMO_CODEX_HOME" codex --sandbox workspace-write --no-alt-screen \
  -- "$(cat "$DEMO/undo-fix-prompt.txt")"
```

Если Codex спросит, доверяете ли вы этой папке, подтвердите для только что
созданной копии игры. На экране покажите, как Codex читает тест, меняет
`game.js` и запускает проверку. Дождитесь результата и выйдите командой `/exit`.
Если агент не закончил, посмотрите, что он успел изменить, прежде чем повторять
запуск.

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

<a id="offline-demo"></a>

## Если сеть или модель подвели

Сначала две быстрые проверки. Если Codex отвечает ошибкой с адресом
`api.openai.com`, профиль пуст или `CODEX_HOME` указывает не туда: повторите
подготовку из шага 2. Если команда внутри Codex падает с
`node: command not found`, Node не виден по `PATH` — перезапустите терминал
с активированной версией Node и новой `CODEX_HOME`.

Ошибка `429` с текстом «Превышен лимит запросов в минуту» приходит от AI Studio:
один ход агента — это десятки запросов подряд. Шлюз сам выдерживает паузу
и повторяет такой запрос до четырёх раз, но помогает и темп: подождите
полминуты и не запускайте Pi и Codex одновременно.

В папке [solutions](solutions/) есть подготовленные тест и реализация Undo.
С ними можно показать тот же переход от падающего теста к работающей игре
без обращений к модели. Это **готовое решение**, а не запись запуска агента.

В терминале с игрой создайте ещё одну копию игры, чтобы сохранить результат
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
