from fastapi import FastAPI
from events import EventStore


events_store = EventStore()

app = FastAPI(title="events")

@app.post("/put")
async def put(user_id: int, item_id: int):
    """
    Сохраняет событие для user_id, item_id
    """

    events_store.put(user_id, item_id)

    return {"result": "ok"}

@app.post("/get")
async def get(user_id: int):
    """
    Возвращает список последних событий для пользователя user_id
    """

    events = events_store.get(user_id)

    return {"events": events}