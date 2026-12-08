### Сравниваем форматы

Порядок действий остаётся тем же. Смотрите, где искать запрос на вызов и как
добавлять результат в историю.

| Контракт | Где искать вызов в ответе | Как возвращаем результат |
|---|---|---|
| GigaChat API v1 | `choices[0].message.function_call` | Сообщение с ролью `function` и именем функции |
| GigaChat API v2 | Часть `function_call` в сообщении модели | Часть `function_result` в сообщении с ролью `tool` |
| Chat Completions | `choices[0].message.tool_calls[]` | Сообщение с ролью `tool`, связь по `tool_call_id` |
| OpenAI Responses | Элемент `function_call` в `output[]` | Элемент `function_call_output`, связь по `call_id` |
| Anthropic Messages | Блок `tool_use` в `content[]` | Блок `tool_result` в сообщении с ролью `user`, связь по `tool_use_id` |

В следующих ячейках оба запроса выполняются для каждого контракта.
GigaChat API v1/v2 и Chat Completions идут напрямую. Перед двумя последними
ячейками запустите [локальный GPT2GIGA](extras/README.md#local-gpt2giga):
он принимает Responses и Anthropic Messages и обращается к классическому
GigaChat API. Эти две ячейки не обращаются в AI Studio.

<details><summary>Самопроверка: что перенести при смене формата?</summary>

**Задание.** Найдите в каждом примере, где находится вопрос, где результат
функции и по какому полю он связан с вызовом. Почему нельзя просто
переименовать `tools` в `functions`?

**Разбор.** Меняется не только поле со схемой. В Chat Completions результат
идёт отдельным сообщением `tool`, а в Anthropic Messages вложен в
`content` сообщения `user`. В Responses связь строится по `call_id`, не по
`id` объекта ответа. В GigaChat v1/v2 примеры сохраняют ответ модели целиком,
в том числе поля состояния вызова. Смотрите полный обмен, а не только
первый запрос.

</details>

[Инструкция для агента: вызовы функций в GigaChat SDK](https://github.com/trashchenkov/gigachat-skills/tree/main/gigachat-sdk-functions)
