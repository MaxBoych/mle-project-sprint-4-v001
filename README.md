# Подготовка виртуальной машины

## Склонируйте репозиторий

Склонируйте репозиторий проекта:

```bash
git clone https://github.com/yandex-praktikum/mle-project-sprint-4-v001.git
```

## Активируйте виртуальное окружение

Используйте окружение, созданное для работы с уроками. Если его нет:

```bash
python3 -m venv .env_recsys
source .env_recsys/bin/activate
pip install -r requirements.txt
```

### Скачайте файлы с данными

Для расчёта рекомендаций понадобятся:

- [tracks.parquet](https://storage.yandexcloud.net/mle-data/ym/tracks.parquet)
- [catalog_names.parquet](https://storage.yandexcloud.net/mle-data/ym/catalog_names.parquet)
- [interactions.parquet](https://storage.yandexcloud.net/mle-data/ym/interactions.parquet)

```bash
wget https://storage.yandexcloud.net/mle-data/ym/tracks.parquet
wget https://storage.yandexcloud.net/mle-data/ym/catalog_names.parquet
wget https://storage.yandexcloud.net/mle-data/ym/interactions.parquet
```

## Запустите Jupyter Lab

```bash
jupyter lab --ip=0.0.0.0 --no-browser
```

# Расчёт рекомендаций

Код для расчёта рекомендаций находится в файле `recommendations.ipynb`.

В результате должны быть подготовлены три файла в папке `recs_data/`:

```text
recs_data/
├── test_predictions.parquet   # персональные офлайн-рекомендации
├── top_popular.parquet        # популярные треки для пользователей без персональных рекомендаций
└── similar.parquet            # похожие треки для онлайн-рекомендаций
```

- `test_predictions.parquet` — колонки `user_id`, `track_id`, `score`;
- `top_popular.parquet` — колонки `track_id`, `score`;
- `similar.parquet` — колонки `track_id`, `neighbor_track_id`, `similarity`.

# Сервис рекомендаций

Код сервиса находится в файле `recommendations/recommendation_service.py`.

Сервис состоит из трёх контейнеров:

- `recommendations-app` — выдача рекомендаций, порт `8081`;
- `events-app` — хранение последних событий пользователя, порт `8082`;
- `features-app` — поиск похожих треков, доступен внутри Docker-сети по адресу `http://features-app:8000`.

## Запуск

Убедитесь, что Docker Desktop запущен. Из корня проекта выполните:

```bash
docker compose up --build -d
```

Проверить состояние контейнеров:

```bash
docker compose ps
```

Посмотреть логи:

```bash
docker compose logs -f recommendations-app
docker compose logs -f features-app
docker compose logs -f events-app
```

Остановить сервисы:

```bash
docker compose down
```

## Стратегия смешивания онлайн- и офлайн-рекомендаций

Итоговый список формируется из двух источников.

### Офлайн-рекомендации

- Для пользователя берутся персональные рекомендации из `recs_data/test_predictions.parquet`.
- Если пользователя нет в файле персональных рекомендаций, используются популярные треки из `recs_data/top_popular.parquet`.

### Онлайн-рекомендации

1. Из `events-app` запрашиваются последние события пользователя.
2. Для каждого трека из истории запрашиваются похожие треки в `features-app` (`/similar_items`, `k=10`).
3. Похожие треки сортируются по убыванию `similarity`, дубликаты удаляются, остаётся не более `k` треков.

### Смешивание

- Офлайн- и онлайн-списки объединяются поочерёдно, начиная с онлайн-рекомендаций.
- Если один список закончился, оставшиеся элементы второго списка добавляются в конец.
- После смешивания дубликаты удаляются с сохранением первого вхождения.
- Возвращаются первые `k` рекомендаций.

Если у пользователя нет онлайн-истории, результат совпадает с офлайн-рекомендациями. Если у пользователя нет персональных офлайн-рекомендаций, используется список популярных треков.

# Инструкции для тестирования сервиса

Код тестирования находится в файле `scripts/test_service.py`.

Скрипт проверяет три сценария:

1. Пользователь без персональных рекомендаций — должен получить популярные треки.
2. Пользователь с персональными рекомендациями, но без онлайн-истории — онлайн-список пустой, итоговый ответ содержит офлайн-рекомендации.
3. Пользователь с персональными рекомендациями и онлайн-историей — в `events-app` добавляются события, после чего возвращается смешанный список.

### Запуск тестирования

Контейнеры должны быть запущены. Из корня проекта выполните:

```bash
python scripts/test_service.py | tee test_service.log
```

После выполнения все три сценария должны вернуть код `200`. В логе будут видны:

- для пользователя без персональных рекомендаций — список популярных треков;
- для пользователя с персональными рекомендациями без истории — пустой онлайн-список и офлайн-рекомендации в общем ответе;
- для пользователя с онлайн-историей — непустой онлайн-список и смешанный итоговый список.

Если порты отличаются от указанных в `.env` (`8081` и `8082`), измените `recommendations_url` и `events_url` в начале `scripts/test_service.py`.
