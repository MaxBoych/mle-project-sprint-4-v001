import logging as logger
import pandas as pd


class SimilarItems:

    def __init__(self):
        self._similar_items = None

    def load(self, path, **kwargs):
        """
        Загружаем данные из файла
        """

        logger.info(f"Loading features")
        self._similar_items = pd.read_parquet(path, **kwargs).set_index("track_id")
        logger.info(f"Loaded successfully")

    def get(self, item_id: int, k: int = 100):
        """
        Возвращает список похожих объектов
        """

        try:
            i2i = self._similar_items.loc[item_id].head(k)
            i2i = i2i[["neighbor_track_id", "similarity"]].to_dict(orient="list")
        except KeyError:
            logger.info("No recommendations found")
            i2i = {"neighbor_track_id": [], "similarity": []}

        return i2i
