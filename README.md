# Durdraw ASCII Animations

Проект конвертирует видеофайлы (например, `.mp4`) в анимации формата Durdraw (`.dur`) через промежуточные ASCII-кадры.

Основной сценарий запуска - скрипт [main.sh](DurdrawImporter/main.sh).

1. Разбивает видео на PNG-кадры (`ffmpeg`).
2. Преобразует PNG в ASCII-текст (`jp2a`).
3. Собирает кадры в JSON-структуру Durdraw (Python-скрипт [txt2json.py](DurdrawImporter/txt2json.py)).
4. Упаковывает JSON в `.dur` через `gzip`.

## Зависимости

Для работы репозитория нужны:

- `bash`
- `ffmpeg`
- `jp2a`
- `python3` (рекомендуется 3.9+)
- `gzip`

Python-скрипт [txt2json.py](DurdrawImporter/txt2json.py) использует только стандартную библиотеку Python.

### Использование

```bash
./main.sh /путь/к/видео.mp4
```

После успешного запуска будет создан файл:

- [result.dur](DurdrawImporter/result.dur)

Также во временной директории `/tmp/durdraw_importer/` формируются промежуточные кадры и JSON.

## Настройки конвертации

Основные параметры задаются в [main.sh](DurdrawImporter/main.sh):

- `OUTPUT_FILE` — имя выходного `.dur` файла
- `TITLE` — заголовок анимации
- `FRAMERATE` — частота кадров
- `SCALE` — ширина ASCII-кадра

При необходимости измените эти переменные перед запуском.
