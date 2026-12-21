import logging
from fastapi import FastAPI, Request
from contextlib import asynccontextmanager
from recommendations import Recommendations
from utils import utils
import httpx


features_store_url = "http://features-app:8000"
events_store_url = "http://events-app:8000"

logger = logging.getLogger("uvicorn.error")

rec_store = Recommendations()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting")

    # Загружаем офлайн-рекомендации
    rec_store.load(
        "personal",
        '/recs_data/test_predictions.parquet',
        columns=["user_id", "track_id", "score"],
    )
    rec_store.load(
        "default",
        '/recs_data/top_popular.parquet',
        columns=["track_id", "score"],
    )
    logger.info("Personal and default recs data loaded successfully")

    # Создаём HTTP-клиент для онлайн-запросов
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(5.0)
    ) as client:
        app.state.http_client = client
        yield

    rec_store.stats()
    logger.info("Stopping")
    
app = FastAPI(title="recommendations", lifespan=lifespan)


@app.post("/recommendations")
async def recommendations(request: Request, user_id: int, k: int = 100):
    """
    Возвращает список рекомендаций длиной k для пользователя user_id
    """

    recs_online = await recommendations_online(request, user_id, k)
    recs_offline = recommendations_offline(user_id, k)

    recs_offline = recs_offline["recs"]
    recs_online = recs_online["recs"]

    recs_blended = []

    # чередуем элементы из списков, пока позволяет минимальная длина
    min_length = min(len(recs_offline), len(recs_online))
    for i in range(min_length):
        recs_blended.append(recs_online[i])   # нечётное место (1-е, 3-е, ...)
        recs_blended.append(recs_offline[i])  # чётное место (2-е, 4-е, ...)

    # добавляем оставшиеся элементы в конец
    if len(recs_offline) > min_length:
        recs_blended.extend(recs_offline[min_length:])
    elif len(recs_online) > min_length:
        recs_blended.extend(recs_online[min_length:])

    # удаляем дубликаты
    recs_blended = utils.dedup_list(recs_blended)

    # оставляем только первые k рекомендаций
    recs_blended = recs_blended[:k]

    return {"recs": recs_blended}


@app.post("/recommendations_offline")
def recommendations_offline(user_id: int, k: int = 100):
    """
    Возвращает список рекомендаций длиной k для пользователя user_id
    """

    recs = rec_store.get(user_id, k)

    return {"recs": recs}


@app.post("/recommendations_online")
async def recommendations_online(request: Request, user_id: int, k: int = 100):
    """
    Возвращает список онлайн-рекомендаций длиной k для пользователя user_id
    """

    client = request.app.state.http_client
    headers = {"Accept": "application/json"}

    # получаем последние события пользователя
    params = {"user_id": user_id}
    resp = await client.post(
        events_store_url + "/get",
        params=params,
        headers=headers
    )
    events = resp.json()
    events = events["events"]

    # получаем список айтемов, похожих на последние, с которыми взаимодействовал пользователь
    items = []
    scores = []
    for item_id in events:
        params = {"item_id": item_id, "k": 10}
        resp = await client.post(
            features_store_url + "/similar_items",
            params=params,
            headers=headers
        )
        
        if resp.status_code == 200:
            item_similar_items = resp.json()
            items += item_similar_items.get("neighbor_track_id", [])
            scores += item_similar_items.get("similarity", [])
        else:
            logger.error(f"similar_items for item {item_id} failed: {resp.status_code}")

    # сортируем похожие объекты по scores в убывающем порядке
    recs = list(zip(items, scores))
    recs = sorted(recs, key=lambda x: x[1], reverse=True)
    recs = [item for item, _ in recs]

    # удаляем дубликаты, чтобы не выдавать одинаковые рекомендации
    recs = utils.dedup_list(recs)[:k]

    return {"recs": recs}