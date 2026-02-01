import requests
import json
import time

# Базовый URL шлюза
GATEWAY = "http://localhost:5000"

# Данные пользователя
USERNAME = "testuser5"
PASSWORD = "123456"

def print_step(step, desc):
    print(f"\n{'='*50}")
    print(f"{step}. {desc}")
    print(f"{'='*50}")

def make_request(method, url, **kwargs):
    try:
        response = requests.request(method, url, **kwargs)
        print(f"➡️  {method} {url}")
        print(f"↩️  {response.status_code}")
        try:
            data = response.json()
            print(f"✅ Ответ: {json.dumps(data, ensure_ascii=False, indent=2)}")
        except json.JSONDecodeError:
            print(f"✅ Ответ (raw): {response.text[:200]}...")
        return response
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка: Не удалось подключиться к серверу. Убедись, что все сервисы запущены.")
        return None
    except requests.exceptions.Timeout:
        print("❌ Ошибка: Таймаут соединения.")
        return None
    except Exception as e:
        print(f"❌ Непредвиденная ошибка: {e}")
        return None

def main():
    print("🚀 Запуск тестирования микросервисов форума")
    print(f"Шлюз: {GATEWAY}")

    # === Шаг 1: Health-check шлюза ===
    print_step(1, "Проверка здоровья шлюза")
    resp = make_request("GET", f"{GATEWAY}/health")
    if not resp or resp.status_code != 200:
        print("❌ Шлюз недоступен. Остановка теста.")
        return

    # === Шаг 2: Проверка статуса сервисов ===
    print_step(2, "Проверка статуса всех сервисов")
    resp = make_request("GET", f"{GATEWAY}/services/status")
    if not resp or resp.status_code != 200:
        print("⚠️  Один из сервисов может быть недоступен. Продолжаем...")
    else:
        status = resp.json().get("services", {})
        for svc, st in status.items():
            print(f"🔧 {svc}: {st['status'].upper()}")

    # === Шаг 3: Регистрация пользователя ===
    print_step(3, "Регистрация пользователя")
    resp = make_request(
        "POST",
        f"{GATEWAY}/auth/register",
        json={"username": USERNAME, "password": PASSWORD}
    )
    if not resp or resp.status_code not in [201, 400]:
        print("❌ Ошибка регистрации")
        return
    if resp.status_code == 400:
        print("ℹ️  Пользователь уже существует — продолжаем с входом")

    # === Шаг 4: Вход и получение токена ===
    print_step(4, "Вход и получение JWT-токена")
    resp = make_request(
        "POST",
        f"{GATEWAY}/auth/login",
        json={"username": USERNAME, "password": PASSWORD}
    )
    if not resp or resp.status_code != 200:
        print("❌ Не удалось войти. Проверь логин/пароль или работу auth_service.")
        return

    tokens = resp.json()
    access_token = tokens.get("access_token")
    if not access_token:
        print("❌ Не получен access_token")
        return
    print(f"🔐 access_token получен: {access_token[:20]}...")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # === Шаг 5: Создание темы ===
    print_step(5, "Создание новой темы")
    resp = make_request(
        "POST",
        f"{GATEWAY}/api/topics",
        headers=headers,
        json={
            "title": "Привет, мир! Это моя первая тема",
            "content": "Я тестирую микросервисный форум. Всё работает!"
        }
    )
    if not resp or resp.status_code != 201:
        print("❌ Не удалось создать тему")
        return

    topic = resp.json()
    topic_id = topic["id"]
    print(f"📌 Тема создана: ID = {topic_id}")

    # === Шаг 6: Добавление комментария ===
    print_step(6, f"Добавление комментария к теме {topic_id}")
    resp = make_request(
        "POST",
        f"{GATEWAY}/api/topics/{topic_id}/comments",
        headers=headers,
        json={"content": "Это мой первый комментарий!"}
    )
    if not resp or resp.status_code != 201:
        print("❌ Не удалось добавить комментарий")
        return

    comment = resp.json()
    print(f"💬 Комментарий добавлен: ID = {comment['id']}")

    # === Шаг 7: Получение всех тем ===
    print_step(7, "Получение списка всех тем")
    resp = make_request("GET", f"{GATEWAY}/api/topics")
    if not resp or resp.status_code != 200:
        print("❌ Не удалось получить темы")
        return

    topics = resp.json()
    print(f"📚 Найдено тем: {len(topics)}")

    # === Шаг 8: Получение комментариев ===
    print_step(8, f"Получение комментариев из темы {topic_id}")
    resp = make_request("GET", f"{GATEWAY}/api/topics/{topic_id}/comments")
    if not resp or resp.status_code != 200:
        print("❌ Не удалось получить комментарии")
        return

    comments = resp.json()
    print(f"💬 Найдено комментариев: {len(comments)}")

    # === Итог ===
    print("\n" + "🎉" * 20)
    print("ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
    print("Микросервисы работают корректно.")
    print("🎉" * 20)

if __name__ == "__main__":
    main()
