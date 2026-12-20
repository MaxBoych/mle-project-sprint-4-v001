import logging
from contextlib import asynccontextmanager
import pandas as pd
from fastapi import FastAPI
from features import SimilarItems

logger = logging.getLogger("uvicorn.error")

sim_items_store = SimilarItems()

@asynccontextmanager
async def lifespan(app: FastAPI):
    sim_items_store.load(
        '../recs_data/similar.parquet',
        columns=['track_id', 'neighbor_track_id', 'similarity'],
    )
    logger.info("Similarity recs data loaded successfully")

    yield

    logger.info("Stopping")

app = FastAPI(title="features", lifespan=lifespan)

@app.post("/similar_items")
async def recommendations(item_id: int, k: int = 10):
    """
    Возвращает список похожих объектов длиной k для item_id
    """

    i2i = sim_items_store.get(item_id, k)

    return i2i