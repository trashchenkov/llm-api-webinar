# Слайды вебинара

[Слайды (PDF)](llm-api-webinar.pdf) · [Материалы вебинара](../README.md)

Ссылки со слайдов ведут в соответствующие разделы README или инструкции к демо.
QR-коды открывают репозиторий.

## Сборка PDF

Установите зависимости командой `pnpm install --frozen-lockfile` в папке
`slides/`. Из корня репозитория выполните:

```bash
python3 tools/build_materials.py
export VITE_MATERIALS_URL=https://github.com/trashchenkov/llm-api-webinar
VITE_MATERIALS_QR="$(uvx --with segno python tools/materials_qr.py "$VITE_MATERIALS_URL")"
export VITE_MATERIALS_QR
(cd slides && pnpm run export)
```
