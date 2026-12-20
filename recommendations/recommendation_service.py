import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager
from recommendations import Recommendations

logger = logging.getLogger("uvicorn.error")

rec_store = Recommendations()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting")
    rec_store.load(
        "personal",
        '../recs_data/test_predictions.parquet',
        columns=["user_id", "track_id", "score"],
    )
    rec_store.load(
        "default",
        '../recs_data/top_popular.parquet',
        columns=["track_id", "score"],
    )
    logger.info("Personal and default recs data loaded successfully")

    yield

    rec_store.stats()
    logger.info("Stopping")
    
app = FastAPI(title="recommendations", lifespan=lifespan)

@app.post("/recommendations")
async def recommendations(user_id: int, k: int = 100):
    """
    Возвращает список рекомендаций длиной k для пользователя user_id
    """

    recs = []

    return {"recs": recs}