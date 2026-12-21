def dedup_list(a: list):
    """
    Дедублицирует список, оставляя только первое вхождение
    """

    seen = set()
    a = [item for item in a if not (item in seen or seen.add(item))]

    return a