# Средняя температура по России

Программа запрашивает **текущую температуру** в ряде городов России через открытый API [Open-Meteo](https://open-meteo.com/), **самостоятельно вычисляет среднее арифметическое** по полученным значениям и сохраняет результат в **S3-совместимое облачное хранилище**.

## Требования

- Python 3.10+
- Доступ в интернет (Open-Meteo)
- [Yandex Object Storage](https://yandex.cloud/ru/services/storage)

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# отредактируйте .env — имя бакета и ключи из Yandex Cloud
```

## Настройка Yandex Object Storage

1. Зарегистрируйтесь в [Yandex Cloud](https://console.yandex.cloud/) и создайте каталог.
2. **Object Storage** → **Создать бакет** (например, `weather-results`). Имя должно быть уникальным глобально.
3. **Сервисные аккаунты** → создайте аккаунт → роль `storage.editor` (или `storage.admin`).
4. У аккаунта: **Создать статический ключ доступа** — сохраните ID и секрет (секрет показывается один раз).
5. В `.env` подставьте:
   - `S3_BUCKET` — имя бакета;
   - `AWS_ACCESS_KEY_ID` и `AWS_SECRET_ACCESS_KEY` — из шага 4;
   - `AWS_ENDPOINT_URL=https://storage.yandexcloud.net` — уже в примере.


## Запуск

```bash
python main.py
```

Пример вывода:

```
Температура по городам (°C):
  Москва                         12.3
  ...
Средняя температура по России: 8.45 °C
(по 100 точкам, среднее вычислено программой)

Результат сохранён в S3: s3://weather-results/russia-weather/20260516T191530Z.json
```

## Переменные окружения

| Переменная | Описание |
|------------|----------|
| `S3_BUCKET` | Имя бакета (обязательно) |
| `S3_KEY_PREFIX` | Префикс ключей (по умолчанию `russia-weather/`) |
| `AWS_ACCESS_KEY_ID` | Ключ доступа |
| `AWS_SECRET_ACCESS_KEY` | Секретный ключ |
| `AWS_REGION` | Регион (для Yandex: `ru-central1`) |
| `AWS_ENDPOINT_URL` | Endpoint Yandex: `https://storage.yandexcloud.net` |

## Структура проекта

```
├── main.py              # точка входа
├── src/
│   ├── cities.py        # координаты городов России
│   ├── weather.py       # запрос Open-Meteo и расчёт среднего
│   └── s3_storage.py    # загрузка JSON в Yandex Object Storage
└── requirements.txt
```

## Формат файла в хранилище

JSON с метаданными, средним значением и списком температур по каждому городу.
