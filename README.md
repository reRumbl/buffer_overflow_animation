# Buffer Overflow Animation

Образовательная анимация на Python (Manim), демонстрирующая **переполнение буфера в стеке с доставкой shellcode** — классическую уязвимость безопасности ПО.

## Что показывает анимация

### Часть 1: Штатная работа с буфером

- Исходный код жертвы в секции `.text`: функция `vulnerable(char *input)` с буфером `char buf[8]`
- Корректный ввод `"AAAA"` (4 байта) — полностью помещается в `buf[0..3]`
- Адрес возврата (`Return Addr`) остается нетронутым (`0x401152`) → штатный возврат в `main()`
- Перед затемнением экрана буфер остается заполненным, а при переходе ко второй части сбрасывается в новый нулевой кадр стека

### Часть 2: Переполнение буфера (доставка shellcode)

- В исходнике жертвы **нет** вредоносной функции — вместо этого показана отдельная карточка входного буфера злоумышленника (`input`):
  - **Shellcode** (8 байт): `90 90 31 c0 50 68 2f 73`
  - **Padding** (8 байт): `41 41 41 41 41 41 41 41`
  - **Адрес `buf`** (8 байт): `0x7ff...e010` (в little-endian порядке байт)
- Наглядный поэтапный «перелёт» байтов из красного буфера ввода в этажи стека (`buf[0..3]` → `buf[4..7]` → `Saved RBP` → `Return Addr`), иллюстрирующий работу `strcpy()` без проверки длины
- При выполнении `ret` процессор считывает перезаписанный `Return Addr` и передает управление (`RIP`) прямо на shellcode внутри `buf`

> **Примечание о современных защитах:** классический запуск shellcode со стека работает при выключенном `NX`/`DEP` и предсказуемом адресе стека. В современных системах от него защищают `NX`/`DEP`, `ASLR`, `Stack Canary (SSP)` и использование безопасных функций (`strncpy`, `fgets` и т. п.).

## Установка

```bash
# Клонирование
git clone https://github.com/<your-username>/buffer-overflow-animation.git
cd buffer-overflow-animation

# Виртуальное окружение + зависимости
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
```

## Запуск

### Быстрый старт (через скрипт)

```bash
# Низкое качество (480p) — для тестов
python -m buffer_overflow_animation.render -l

# Среднее качество (720p)
python -m buffer_overflow_animation.render -m

# Высокое качество (1080p) — по умолчанию
python -m buffer_overflow_animation.render

# 4K (2160p60)
python -m buffer_overflow_animation.render --fourk

# Без автозапуска плеера
python -m buffer_overflow_animation.render --no-preview

# Сохранить промежуточные кадры
python -m buffer_overflow_animation.render -k
```

### Прямой запуск через Manim

```bash
# Низкое качество
manim -ql animation.py BufferOverflowScene

# Высокое качество + предпросмотр
manim -pqh animation.py BufferOverflowScene
```

## Структура проекта

```text
buffer_overflow_animation/
├── src/
│   └── buffer_overflow_animation/
│       ├── __init__.py
│       ├── animation.py    # Основная сцена Manim
│       └── render.py       # Скрипт запуска рендеринга
├── media/                  # Генерируется при рендеринге (в .gitignore)
├── tests/
├── pyproject.toml
├── poetry.lock
└── README.md
```

## Требования

- Python 3.12+
- [Manim](https://www.manim.community/) 0.22.x
- FFmpeg (для рендеринга видео)
- LaTeX (опционально, для формул)

## Настройка качества

| Флаг | Качество | Разрешение | FPS | Назначение |
| --- | --- | --- | --- | --- |
| `-ql` | Low | 854×480 | 15 | Быстрые тесты |
| `-qm` | Medium | 1280×720 | 30 | Предпросмотр |
| `-qh` | High | 1920×1080 | 60 | Продакшн (по умолчанию) |
| `-qk` | 4K | 3840×2160 | 60 | Высокое качество |

## Лицензия

MIT License — свободное использование в образовательных целях.

## Авторы

**Балашов Игорь Геннадьевич**
**Чеботков Дмитрий максимович**
