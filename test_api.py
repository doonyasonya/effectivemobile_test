#!/usr/bin/env python3
"""
Скрипт для тестирования API системы аутентификации и авторизации
"""

import requests

BASE_URL = "http://127.0.0.1:8000/api"


def test_registration():
    """Тест регистрации пользователя"""
    print("=== Тестирование регистрации ===")
    
    # Тест 1: Регистрация обычного пользователя
    user_data = {
        "username": "testuser1",
        "email": "testuser1@example.com",
        "first_name": "Тест",
        "last_name": "Пользователь",
        "patronymic": "Тестович",
        "password": "testpass123",
        "confirm_password": "testpass123",
        "role": 3  # user role
    }
    
    response = requests.post(f"{BASE_URL}/register/", json=user_data)
    print(f"Регистрация пользователя: {response.status_code}")
    
    if response.status_code == 201:
        data = response.json()
        print(f"Пользователь создан: {data['user']['email']}")
        print(f"Access token получен: {data['access'][:50]}...")
        return data['access']
    else:
        print(f"Ошибка регистрации: {response.text}")
        return None


def test_login():
    """Тест входа в систему"""
    print("\n=== Тестирование входа в систему ===")
    
    login_data = {
        "email": "testuser1@example.com",
        "password": "testpass123"
    }
    
    response = requests.post(f"{BASE_URL}/login/", json=login_data)
    print(f"Вход в систему: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Access token получен: {data['access'][:50]}...")
        return data['access']
    else:
        print(f"Ошибка входа: {response.text}")
        return None


def test_admin_registration():
    """Тест регистрации администратора"""
    print("\n=== Тестирование регистрации администратора ===")
    
    admin_data = {
        "username": "adminuser",
        "email": "admin@example.com",
        "first_name": "Админ",
        "last_name": "Системы",
        "patronymic": "Главный",
        "password": "admin123",
        "confirm_password": "admin123",
        "role": 1  # admin role
    }
    
    response = requests.post(f"{BASE_URL}/register/", json=admin_data)
    print(f"Регистрация админа: {response.status_code}")
    
    if response.status_code == 201:
        data = response.json()
        print(f"Админ создан: {data['user']['email']}")
        return data['access']
    else:
        print(f"Ошибка регистрации админа: {response.text}")
        return None


def test_products(token):
    """Тест работы с продуктами"""
    print("\n=== Тестирование работы с продуктами ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создание продукта
    product_data = {"name": "Тестовый товар"}
    response = requests.post(
        f"{BASE_URL}/products/", json=product_data, headers=headers
    )
    print(f"Создание продукта: {response.status_code}")
    
    if response.status_code == 201:
        product = response.json()
        print(f"Продукт создан: {product}")
        product_id = product['id']
        
        # Получение списка продуктов
        response = requests.get(f"{BASE_URL}/products/", headers=headers)
        print(f"Получение списка продуктов: {response.status_code}")
        if response.status_code == 200:
            products = response.json()
            print(f"Найдено продуктов: {len(products)}")
        
        # Обновление продукта
        update_data = {"name": "Обновленный товар"}
        response = requests.put(
            f"{BASE_URL}/products/{product_id}/",
            json=update_data, headers=headers
        )
        print(f"Обновление продукта: {response.status_code}")
        
        return product_id
    else:
        print(f"Ошибка создания продукта: {response.text}")
        return None


def test_orders(token):
    """Тест работы с заказами"""
    print("\n=== Тестирование работы с заказами ===")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создание заказа
    order_data = {"item": "Тестовый заказ"}
    response = requests.post(
        f"{BASE_URL}/orders/", json=order_data, headers=headers
    )
    print(f"Создание заказа: {response.status_code}")
    
    if response.status_code == 201:
        order = response.json()
        print(f"Заказ создан: {order}")
        
        # Получение списка заказов
        response = requests.get(f"{BASE_URL}/orders/", headers=headers)
        print(f"Получение списка заказов: {response.status_code}")
        if response.status_code == 200:
            orders = response.json()
            print(f"Найдено заказов: {len(orders)}")
        
        return order['id']
    else:
        print(f"Ошибка создания заказа: {response.text}")
        return None


def test_rules_access(admin_token, user_token):
    """Тест доступа к правилам"""
    print("\n=== Тестирование доступа к правилам ===")
    
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    user_headers = {"Authorization": f"Bearer {user_token}"}
    
    # Админ получает правила
    response = requests.get(f"{BASE_URL}/rules/", headers=admin_headers)
    print(f"Получение правил администратором: {response.status_code}")
    
    if response.status_code == 200:
        rules = response.json()
        print(f"Найдено правил: {len(rules)}")
    
    # Пользователь пытается получить правила
    response = requests.get(f"{BASE_URL}/rules/", headers=user_headers)
    print(f"Попытка пользователя получить правила: {response.status_code}")
    
    if response.status_code == 403:
        print("Доступ корректно запрещен для обычного пользователя")
    elif response.status_code == 401:
        print("Пользователь не аутентифицирован")


def test_unauthorized_access():
    """Тест неавторизованного доступа"""
    print("\n=== Тестирование неавторизованного доступа ===")
    
    # Попытка доступа к продуктам без токена
    response = requests.get(f"{BASE_URL}/products/")
    print(f"Доступ к продуктам без токена: {response.status_code}")
    
    if response.status_code == 401:
        print("Доступ корректно запрещен для неавторизованных пользователей")


def main():
    """Основная функция тестирования"""
    print("Начинаем тестирование API системы аутентификации и авторизации\n")
    
    try:
        # Тестирование неавторизованного доступа
        test_unauthorized_access()
        
        # Регистрация и вход пользователя
        user_token = test_registration()
        if not user_token:
            user_token = test_login()
        
        # Регистрация администратора
        admin_token = test_admin_registration()
        
        if user_token:
            # Тестирование работы с ресурсами
            test_products(user_token)
            test_orders(user_token)
        
        if admin_token and user_token:
            # Тестирование доступа к правилам
            test_rules_access(admin_token, user_token)
        
        print("\n=== Тестирование завершено ===")
        
    except requests.exceptions.ConnectionError:
        print(
            "Ошибка: Сервер недоступен. Убедитесь, что Django сервер "
            "запущен на http://127.0.0.1:8000"
        )
    except Exception as e:
        print(f"Ошибка во время тестирования: {e}")


if __name__ == "__main__":
    main()