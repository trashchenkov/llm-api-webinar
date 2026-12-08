# Слайды вебинара

- [Презентация в браузере](https://trashchenkov.github.io/llm-api-webinar/slides/preview/index.html) — под каждым слайдом есть ссылка прямо на раздел блокнота или инструкции.
- [PDF](https://trashchenkov.github.io/llm-api-webinar/slides/llm-api-webinar.pdf) — просмотр без среды разработки.
- [Разделы вебинара](https://trashchenkov.github.io/llm-api-webinar/README.html) — блокнот, упражнения и команды из презентации.

Например, со слайда об авторизации можно перейти сразу в
[раздел OAuth](https://trashchenkov.github.io/llm-api-webinar/llm-api.html#oauth).

## Сборка презентации из исходников

Если вы хотите изменить слайды, откройте `slides.md`. Поле `material`
указывает на раздел в [карте ссылок](../route.json).

Из папки `slides/`:

```bash
pnpm install --frozen-lockfile
pnpm run dev
pnpm run export
```

После экспорта и обновления HTML блокнота из корня:

```bash
python3 tools/build_materials.py
uv run --locked python tools/render_previews.py
python3 tools/render_local_deck.py
```

Последней команде нужны PyMuPDF и Pillow для преобразования PDF в изображения. Она обновляет
картинки слайдов и ссылки локального просмотра. Слушателю установка не нужна.

## Экспорт для публикации

После появления адресов в терминале задаём две переменные: `VITE_MATERIALS_URL`
— общая страница материалов для QR, `VITE_PUBLIC_MATERIALS_BASE_URL` — корень,
по которому доступны **готовые HTML-файлы** блокнота и инструкций. Это может
быть один сайт. Ссылка на исходный файл в GitHub не заменяет адрес готового HTML.

Из корня:

```bash
export VITE_MATERIALS_URL VITE_PUBLIC_MATERIALS_BASE_URL
VITE_MATERIALS_QR="$(python3 tools/materials_qr.py "$VITE_MATERIALS_URL")"
export VITE_MATERIALS_QR
(cd slides && pnpm run export)
```

Генератор QR использует `segno`. Без отдельной установки библиотеки его можно
вызвать через `uvx --with segno python tools/materials_qr.py "$VITE_MATERIALS_URL"`.

QR для материалов виден на титуле, слайде о клонировании и финальном слайде.
Метки материалов в PDF ведут прямо к соответствующим разделам. При экспорте без публичных адресов QR-код не создаётся, а метки материалов
остаются обычным текстом.
