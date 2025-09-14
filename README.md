# Система аутентификации и авторизации

Полнофункциональная система аутентификации и авторизации на Django REST Framework с собственной реализацией разграничения прав доступа.

## 🎯 Основные возможности

✅ **Аутентификация**
- Регистрация пользователей с ролями
- Вход/выход из системы
- JWT токены для stateless аутентификации
- Bcrypt для хеширования паролей
- Мягкое удаление аккаунтов

✅ **Авторизация**
- Система ролей (admin, manager, user, guest)
- Детализированные права доступа по действиям
- Разделение прав для собственных и всех объектов
- Управление правилами доступа

✅ **Бизнес-объекты**
- CRUD операции для Products и Orders
- Проверка принадлежности объектов
- Mock данные для демонстрации

✅ **Администрирование**
- Управление правилами доступа (только админы)
- API для создания/изменения ролей и разрешений

## 🚀 Установка и запуск

### Предварительные требования

- Python 3.8+
- pip

### Установка

1. **Установите зависимости:**
```bash
cd auth_system
pip install -r requirements.txt
```

2. **Примените миграции:**
```bash
python manage.py migrate
```

3. **Загрузите тестовые данные:**
```bash
python manage.py loaddata auth_app/fixtures/test_data.json
```

4. **Запустите сервер:**
```bash
python manage.py runserver
```

Сервер будет доступен по адресу: `http://127.0.0.1:8000`

## 📡 API Documentation

**Базовый URL:** `http://127.0.0.1:8000/api`

⚠️ **Важно:** Все API endpoints используют префикс `/api/`

### Аутентификация

#### Регистрация пользователя
```bash
POST /api/register/
Content-Type: application/json

{
  "username": "testuser",
  "email": "test@example.com",
  "first_name": "Иван",
  "last_name": "Иванов",
  "patronymic": "Иванович",
  "password": "testpass123",
  "confirm_password": "testpass123",
  "role": 3
}
```

**Ответ:**
```json
{
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "Иван",
    "last_name": "Иванов",
    "patronymic": "Иванович",
    "role": 3
  },
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### Вход в систему
```bash
POST /api/login/
Content-Type: application/json

{
  "email": "test@example.com",
  "password": "testpass123"
}
```

#### Выход
```bash
POST /api/logout/
Authorization: Bearer <token>
```

### Управление профилем

#### Обновление профиля
```bash
PUT /api/user/
Authorization: Bearer <token>
Content-Type: application/json

{
  "first_name": "Новое имя",
  "last_name": "Новая фамилия"
}
```

#### Мягкое удаление аккаунта
```bash
DELETE /api/user/
Authorization: Bearer <token>
```

### Работа с продуктами

#### Получить все продукты
```bash
GET /api/products/
Authorization: Bearer <token>
```

#### Создать продукт
```bash
POST /api/products/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Новый товар"
}
```

#### Обновить продукт
```bash
PUT /api/products/{id}/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Обновленный товар"
}
```

#### Удалить продукт
```bash
DELETE /api/products/{id}/
Authorization: Bearer <token>
```

### Работа с заказами

Аналогично продуктам, но endpoints `/api/orders/`

### Управление правилами доступа (только админы)

#### Получить все правила
```bash
GET /api/rules/
Authorization: Bearer <admin_token>
```

#### Создать правило
```bash
POST /api/rules/
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "role": 3,
  "element": 1,
  "read_permission": true,
  "read_all_permission": false,
  "create_permission": true,
  "update_permission": true,
  "update_all_permission": false,
  "delete_permission": false,
  "delete_all_permission": false
}
```

### Обновление токенов

```bash
POST /api/token/refresh/
Content-Type: application/json

{
  "refresh": "your_refresh_token"
}
```

## 🧪 Тестирование

### Автоматическое тестирование

**Python скрипт:**
```bash
python test_api.py
```

**Bash скрипт (Linux/Mac/Git Bash):**
```bash
chmod +x quick_test.sh
./quick_test.sh
```

### Ручное тестирование

1. **Быстрый старт:**
   - Зарегистрируйте пользователя
   - Войдите в систему и скопируйте токен
   - Используйте токен во всех защищенных запросах

2. **Получение токена:**
```bash
curl -X POST http://127.0.0.1:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "testpass123"}'
```

3. **Использование токена:**
```bash
curl -X GET http://127.0.0.1:8000/api/products/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Сценарии тестирования

**Сценарий 1: Обычный пользователь (role=3)**
- Может создавать свои продукты и заказы
- Может читать только свои объекты
- Не может управлять правилами доступа

**Сценарий 2: Менеджер (role=2)**
- Может читать все продукты и заказы
- Может создавать/изменять/удалять только свои объекты
- Не может управлять правилами доступа

**Сценарий 3: Администратор (role=1)**
- Полные права на все ресурсы
- Может управлять правилами доступа
- Может читать/создавать/изменять/удалять любые объекты

**Сценарий 4: Гость (role=4)**
- Может только читать свои продукты и заказы
- Не может создавать/изменять/удалять

## 🔐 Роли и права

### Предустановленные роли

| Роль | ID | Описание | Права |
|------|----|-----------|----|
| **admin** | 1 | Администратор | Полные права на все |
| **manager** | 2 | Менеджер | Чтение всех, управление своими |
| **user** | 3 | Пользователь | Только свои объекты |
| **guest** | 4 | Гость | Только чтение своих |

### Бизнес-элементы

- **products** - управление товарами
- **orders** - управление заказами  
- **users** - управление пользователями
- **rules** - управление правилами доступа (только админы)

### Типы разрешений

Для каждого действия есть два уровня:
- **Собственные объекты** - `*_permission`
- **Все объекты** - `*_all_permission`

Действия:
- `read` - чтение
- `create` - создание
- `update` - изменение
- `delete` - удаление

## 🔍 Коды ошибок

| Код | Описание |
|-----|----------|
| **401** | Пользователь не аутентифицирован |
| **403** | Недостаточно прав доступа |
| **404** | Ресурс не найден |
| **400** | Неверные данные запроса |