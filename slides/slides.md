---
theme: default
title: "API языковых моделей: от запроса до Codex"
author: "Сергей Тращенков · команда GigaChain"
info: "От HTTP-запроса до работы агента с кодом"
materialsQr: true
colorSchema: dark
fonts:
  sans: "SB Sans Display"
  local: "SB Sans Display"
transition: none
layout: corporate-title-bg
defaults:
  layout: corporate-default-bg
---

# API языковых моделей

От HTTP-запроса до агента, который меняет код

Сергей Тращенков · команда GigaChain

---
material: codex-demo
---

# Что сегодня починим

В Sokoban двигаем ящик на цель и нажимаем **Ctrl+Z**. Ящик должен вернуться на клетку назад.

---
material: quick-start
materialsQr: true
---

# Начинаем с GitHub

1. Клонируем репозиторий. `uv sync --locked` ставит зависимости Python для блокнота.
2. Для практики нужен Codex CLI — программа в терминале, которая может
   менять файлы и запускать тесты. Если её нет:

   ```bash
   npm install -g @openai/codex@0.172.0
   codex --version
   ```

3. Настраиваем `.env` и открываем `llm-api.ipynb` через `uv run --locked jupyter lab`.

---
material: oauth
---

# Авторизация в GigaChat API и AI Studio

| Куда идём | Что передаём в запросе |
|---|---|
| GigaChat API v1 / v2 | `Authorization: Bearer <токен доступа>` |
| AI Studio | `Authorization: Bearer <ключ API AI Studio>` |

Для GigaChat API v1 и v2 токен получаем заранее через OAuth.

---
material: api-text
---

# Один вопрос, три запроса

Один и тот же вопрос отправим через **GigaChat v1**, **v2** и **AI Studio**.

Сначала меняем только URL. Что ещё придётся изменить в коде?

---
material: tool-calls
---

# Модель просит, приложение выполняет

**Объявили инструмент → получили вызов → выполнили → вернули результат**

Имя, аргументы и связь результата с вызовом — то, что ищем в JSON.

---
material: gateways
---

# Когда нужен шлюз

| Клиент говорит на… | Как подключаем |
|---|---|
| Chat Completions | Pi → AI Studio напрямую |
| Responses | Codex CLI → LiteLLM → AI Studio |
| Responses или Anthropic Messages | Клиент → GPT2GIGA → GigaChat API |

---
material: codex-setup
---

# Подключаем Codex

**Codex CLI** → Responses → **LiteLLM** → Chat Completions → **AI Studio**

Терминал 1: запускаем LiteLLM. Терминал 2: настраиваем и запускаем Codex.

---
material: codex-verify
---

# Проверяем правку

**Чтение файла → diff → тесты → Ctrl+Z в браузере**

Результат проверяем ещё раз сами, отдельно от вывода агента.

---
material: trace
---

# Где тут модель, а где терминал?

В журнале этого запуска найдите команду, статус
и итог тестов. Сравните с тестами в своём терминале.

---
material: extras
materialsQr: true
---

# Продолжить самостоятельно

В README — вход в блокнот, демо Codex и справочные материалы.
