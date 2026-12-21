import requests

recommendations_url = "http://127.0.0.1:8081"
events_url = "http://127.0.0.1:8082"

headers = {"Accept": "application/json"}

NO_PERSONAL_USER = 10**9       # пользователь без персональных рекомендаций
PERSONAL_USER = 21254          # пользователь с персональными рекомендациями, но без онлайн-истории
PERSONAL_ONLINE_USER = 21256   # пользователь с персональными рекомендациями и онлайн-историей
ONLINE_ITEMS = [26, 38]        # у этих треков есть похожие


def post(url, params):
    resp = requests.post(url, headers=headers, params=params)
    print(f"POST {url} {params} -> {resp.status_code}")
    if resp.status_code == 200:
        return resp.json()
    print(resp.text)
    return None


print("\n=== 1. Пользователь без персональных рекомендаций ===")
print(post(recommendations_url + "/recommendations", {"user_id": NO_PERSONAL_USER}))

print("\n=== 2. Пользователь с персональными рекомендациями, но без онлайн-истории ===")
print("online:", post(recommendations_url + "/recommendations_online", {"user_id": PERSONAL_USER}))
print("all:", post(recommendations_url + "/recommendations", {"user_id": PERSONAL_USER}))

print("\n=== 3. Пользователь с персональными рекомендациями и онлайн-историей ===")
for item_id in ONLINE_ITEMS:
    post(events_url + "/put", {"user_id": PERSONAL_ONLINE_USER, "item_id": item_id})
print("online:", post(recommendations_url + "/recommendations_online", {"user_id": PERSONAL_ONLINE_USER}))
print("all:", post(recommendations_url + "/recommendations", {"user_id": PERSONAL_ONLINE_USER}))