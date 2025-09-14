#!/bin/bash
# Скрипт для быстрого тестирования API

echo "=== Тестирование API системы аутентификации ==="
echo ""

BASE_URL="http://127.0.0.1:8000/api"

echo "1. Регистрация пользователя..."
RESPONSE=$(curl -s -X POST $BASE_URL/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser1",
    "email": "test1@example.com",
    "first_name": "Тест",
    "last_name": "Пользователь",
    "patronymic": "Тестович", 
    "password": "testpass123",
    "confirm_password": "testpass123",
    "role": 3
  }')

echo "Ответ регистрации: $RESPONSE"
echo ""

echo "2. Вход в систему..."
LOGIN_RESPONSE=$(curl -s -X POST $BASE_URL/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test1@example.com",
    "password": "testpass123"
  }')

echo "Ответ входа: $LOGIN_RESPONSE"
echo ""

# Извлечение токена (требует jq)
if command -v jq &> /dev/null; then
    ACCESS_TOKEN=$(echo $LOGIN_RESPONSE | jq -r '.access')
    echo "Извлеченный токен: ${ACCESS_TOKEN:0:50}..."
    echo ""
    
    echo "3. Тестирование доступа к продуктам..."
    PRODUCTS_RESPONSE=$(curl -s -X GET $BASE_URL/products/ \
      -H "Authorization: Bearer $ACCESS_TOKEN")
    
    echo "Ответ продуктов: $PRODUCTS_RESPONSE"
    echo ""
    
    echo "4. Создание продукта..."
    CREATE_RESPONSE=$(curl -s -X POST $BASE_URL/products/ \
      -H "Authorization: Bearer $ACCESS_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{"name": "Тестовый товар"}')
    
    echo "Ответ создания: $CREATE_RESPONSE"
else
    echo "jq не установлен. Установите его для автоматического извлечения токена:"
    echo "Скопируйте токен из ответа входа и используйте его вручную."
fi

echo ""
echo "=== Тестирование завершено ==="