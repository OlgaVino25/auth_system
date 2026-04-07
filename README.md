# Система аутентификации и авторизации

Система аутентификации и авторизации на Django + DRF с кастомными сессиями и гибкой системой прав доступа (роли, бизнес‑элементы, правила).

## Требования

- `Python 3.13`
- `uv` (рекомендуется) или `pip`
- `PostgreSQL` (опционально, по умолчанию `SQLite`)

## Запуск проекта

1. Клонируйте репозиторий
2. Установка зависимостей через `uv`

```bash
# Создать виртуальное окружение в папке .venv
uv venv

# Активация виртуального окружения
.\.venv\Scripts\Activate.ps1    # Активировать (Windows PowerShell)
source .venv/bin/activate       # Linux/macOS

# Установить все зависимости из pyproject.toml (аналог pip install -e .)
uv sync
```

3. Переменные окружения

Создайте файл `.env` в корне проекта:

```env
SECRET_KEY=your_secret_key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=auth_system_db
DB_USER=auth_user
DB_PASSWORD=your_strong_password
DB_HOST=localhost
DB_PORT=5432
```

4. Миграции и инициализация БД

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py init_permissions   # создаёт роли admin, user, guest и правила доступа
python manage.py runserver          # запуск
```

## Полное ручное тестирование системы

Этот сценарий проверяет все обязательные требования задания: регистрацию, аутентификацию, обновление профиля, мягкое удаление, разграничение доступа (свои/чужие объекты, `_all_permission`), администрирование правил, а также корректную работу кодов 401 и 403. Все команды готовы к копированию и выполнению в PowerShell.

1. Откройте Django shell в новом терминале:

```bash
python manage.py shell
```

Выполните следующий код (создаст администратора, двух обычных пользователей и гостя):

```python
from users.models import User
from access.models import Role

# Администратор
admin, _ = User.objects.get_or_create(email='admin@example.com', defaults={'first_name':'Admin','last_name':'User'})
admin.set_password('admin123')
admin.role = Role.objects.get(name='admin')
admin.save()

# Обычный пользователь №1
user1, _ = User.objects.get_or_create(email='user1@example.com', defaults={'first_name':'User1','last_name':'Test'})
user1.set_password('user123')
user1.role = Role.objects.get(name='user')
user1.save()

# Обычный пользователь №2
user2, _ = User.objects.get_or_create(email='user2@example.com', defaults={'first_name':'User2','last_name':'Test'})
user2.set_password('user123')
user2.role = Role.objects.get(name='user')
user2.save()

# Гость (имеет read_all_permission)
guest, _ = User.objects.get_or_create(email='guest@example.com', defaults={'first_name':'Guest','last_name':'Test'})
guest.set_password('guest123')
guest.role = Role.objects.get(name='guest')
guest.save()

print("Все пользователи созданы")
exit()
```

2. Тестирование регистрации нового пользователя

```powershell
$registerBody = @{
    email = "newuser@example.com"
    password = "pass123"
    confirm_password = "pass123"
    first_name = "New"
    last_name = "User"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/register/" -Method Post -ContentType "application/json" -Body $registerBody
```

Ожидаемый результат: статус `201 Created`, данные пользователя (без пароля).

3. Тестирование логина и получения профиля (пользователь `user1`)

```powershell
# Логин user1
$loginBody = @{ email = "user1@example.com"; password = "user123" } | ConvertTo-Json
$loginResp = Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/login/" -Method Post -ContentType "application/json" -Body $loginBody -SessionVariable userSess
$loginResp.Content   # должно быть {"message":"Вход выполнен","user_id":...,"email":"user1@example.com"}

# Получение профиля (используем сессию userSess)
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/profile/" -Method Get -WebSession $userSess
```

Ожидаемый результат: `200 OK`, данные профиля (`id`, `email`, `first_name`, `last_name`, `is_active`).

4. Обновление профиля

```powershell
$updateBody = @{ first_name = "Иван"; last_name = "Иванов"; patronymic = "Иванович" } | ConvertTo-Json
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/profile/" -Method Patch -ContentType "application/json" -Body $updateBody -WebSession $userSess
```

Ожидаемый результат: `200 OK`, обновлённые данные.

5. Работа с тестовыми объектами (MockItem)

5.1 Создание объекта от имени user1

```powershell
$itemBody = @{ name = "Мой первый объект" } | ConvertTo-Json
$createResp = Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/mock-items/" -Method Post -ContentType "application/json" -Body $itemBody -WebSession $userSess
$createResp.Content
$itemId = ($createResp.Content | ConvertFrom-Json).id
Write-Host "Создан объект с id = $itemId"
```

Ожидаемый результат: `201 Created`, возвращён `id` и `name`.

5.2 Получение списка своих объектов

```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/mock-items/" -Method Get -WebSession $userSess
```

Ожидаемый результат: `200 OK`, массив объектов, где `owner_id` равен `id` пользователя `user1`.

5.3 Получение деталей созданного объекта

```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/mock-items/$itemId/" -Method Get -WebSession $userSess
```

Ожидаемый результат: `200 OK`, данные объекта.

6. Проверка доступа к чужому объекту (пользователь `user2`)

Логинимся как `user2` и пытаемся прочитать объект, созданный `user1`:

```powershell
# Логин user2
$loginUser2 = @{ email = "user2@example.com"; password = "user123" } | ConvertTo-Json
$user2Resp = Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/login/" -Method Post -ContentType "application/json" -Body $loginUser2 -SessionVariable user2Sess

# Попытка прочитать объект user1 (используем $itemId из предыдущего шага)
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/mock-items/$itemId/" -Method Get -WebSession $user2Sess
```

Ожидаемый результат: статус `403 Forbidden` (пользователь `user2` не имеет права читать чужие объекты).

7. Проверка `read_all_permission` (роль `guest`)

Гость имеет флаг `read_all_permission` = True для элемента `items`, поэтому может читать любой объект.

```powershell
# Логин гостя
$loginGuest = @{ email = "guest@example.com"; password = "guest123" } | ConvertTo-Json
$guestResp = Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/login/" -Method Post -ContentType "application/json" -Body $loginGuest -SessionVariable guestSess

# Чтение чужого объекта (созданного user1)
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/mock-items/$itemId/" -Method Get -WebSession $guestSess
```

Ожидаемый результат: `200 OK`, данные объекта.

8. Тестирование прав администратора

8.1 Доступ к админским эндпоинтам от имени администратора

```powershell
# Логин администратора
$loginAdmin = @{ email = "admin@example.com"; password = "admin123" } | ConvertTo-Json
$adminResp = Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/login/" -Method Post -ContentType "application/json" -Body $loginAdmin -SessionVariable adminSess

# Получение списка ролей
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/admin/roles/" -Method Get -WebSession $adminSess

# Получение списка бизнес-элементов
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/admin/elements/" -Method Get -WebSession $adminSess

# Получение списка правил доступа
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/admin/rules/" -Method Get -WebSession $adminSess
```

Ожидаемый результат: во всех случаях `200 OK` и соответствующие данные.

8.2 Попытка доступа к админским эндпоинтам от обычного пользователя (`user1`)

```powershell
# Используем ранее созданную сессию $userSess
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/admin/roles/" -Method Get -WebSession $userSess
```

Ожидаемый результат: `403 Forbidden` (доступ только для администраторов).

9. Мягкое удаление аккаунта

```powershell
# Деактивация пользователя user1
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/delete-account/" -Method Post -WebSession $userSess

# Попытка повторного логина user1 (должна быть ошибка)
$loginAgain = @{ email = "user1@example.com"; password = "user123" } | ConvertTo-Json
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/login/" -Method Post -ContentType "application/json" -Body $loginAgain
```

Ожидаемый результат:

- Первый запрос: `200 OK`, сообщение `"Аккаунт деактивирован"`.
- Второй запрос: `401 Unauthorized` (`"Учётная запись деактивирована"`).

10. Логаут

```powershell
# Выход из системы (например, из сессии администратора)
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/logout/" -Method Post -WebSession $adminSess

# Попытка получить профиль после логаута
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/profile/" -Method Get -WebSession $adminSess
```

Ожидаемый результат:

- Логаут: `200 OK`.
- Запрос профиля: `401 Unauthorized`.

## Автоматическое тестирование

Запустите:

```bash
python test_api.py
```

**Ожидаемые коды ответов**

| Эндпоинт              | Успех | Ошибка              |
| --------------------- | ----- | ------------------- |
| `/register/`          | 201   | 400                 |
| `/login/`             | 200   | 401                 |
| `/logout/`            | 200   | 401                 |
| `/profile/`           | 200   | 401                 |
| `/admin/roles/` (GET) | 200   | 403 (для не-админа) |
| `/mock-items/` (POST) | 201   | 401/403             |
| `/mock-items/` (GET)  | 200   | 401/403             |
| `/mock-items/<id>/`   | 200   | 401/403             |

## Эндпоинты API

Базовый URL: `http://127.0.0.1:8000/api/`

Аутентификация и пользователи

| Метод | URL                | Описание                                     | Доступ              |
| ----- | ------------------ | -------------------------------------------- | ------------------- |
| POST  | `/register/`       | Регистрация нового пользователя              | все                 |
| POST  | `/login/`          | Вход (устанавливает cookie `sessionid`)      | все                 |
| POST  | `/logout/`         | Выход (удаляет сессию)                       | аутентифицированные |
| GET   | `/profile/`        | Получение профиля                            | аутентифицированные |
| PATCH | `/profile/`        | Обновление имени/фамилии/отчества            | аутентифицированные |
| POST  | `/delete-account/` | Мягкое удаление аккаунта (`is_active=False`) | аутентифицированные |
| GET   | `/test-auth/`      | Проверка аутентификации                      | аутентифицированные |

Администрирование (только роль `admin`)

| Метод              | URL                  | Описание                               |
| ------------------ | -------------------- | -------------------------------------- |
| GET, POST          | `/admin/roles/`      | Список / создание ролей                |
| GET, POST          | `/admin/elements/`   | Список / создание бизнес‑элементов     |
| GET, POST          | `/admin/rules/`      | Список / создание правил доступа       |
| GET, PATCH, DELETE | `/admin/rules/<id>/` | Детали / обновление / удаление правила |

Тестовые объекты (MockItem)

| Метод | URL                 | Описание              | Права                                                |
| ----- | ------------------- | --------------------- | ---------------------------------------------------- |
| GET   | `/mock-items/`      | Список своих объектов | `read_permission` на `items`                         |
| POST  | `/mock-items/`      | Создать объект        | `create_permission` на `items`                       |
| GET   | `/mock-items/<id>/` | Детали объекта        | `read_permission` (свои) / `read_permission` (любые) |

## Система прав доступа

**Механизм проверки прав**

- **Проверка на уровне запроса (has_permission)** – используется для операций, не требующих конкретного объекта: создание, получение списка (если нужны только свои объекты), а также для проверки флагов `*_permission` (без `_all`).
- **Проверка на уровне объекта (has_object_permission)** – для чтения, обновления, удаления конкретного объекта:
  1. Если у роли есть соответствующий флаг `*_all_permission` (например, `read_all_permission`), доступ **разрешается** независимо от владельца.
  2. Иначе проверяется, что `obj.owner == request.user` (если у модели есть поле `owner`).

**Модели**

- **Role** – роль пользователя (`admin`, `user`, `guest` и др.)
- **BusinessElement** – ресурс, к которому применяются правила (`users`, `items`, `access_rules`)
- **AccessRolesRules** – правило: для пары (роль, элемент) набор флагов:

| Флаг                    | Значение                 |
| ----------------------- | ------------------------ |
| `read_permission`       | чтение своих объектов    |
| `read_all_permission`   | чтение любых объектов    |
| `create_permission`     | создание                 |
| `update_permission`     | изменение своих объектов |
| `update_all_permission` | изменение любых объектов |
| `delete_permission`     | удаление своих объектов  |
| `delete_all_permission` | удаление любых объектов  |

## Использование в коде

Для защиты view используется фабрика `AccessPermissionFactory`:

```python
from access.permissions import AccessPermissionFactory

class MyView(APIView):
    permission_classes = [AccessPermissionFactory("items", "read")]
```

Для GET и POST с разными действиями – ручная проверка:

```python
def post(self, request):
    perm = AccessPermissionFactory("items", "create")()
    if not perm.has_permission(request, None):
        return Response(status=403)
    # ...
```

## Примеры запросов (PowerShell)

**Логин**

```powershell
$body = @{ email = "admin@example.com"; password = "123456" } | ConvertTo-Json
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/login/" -Method Post -ContentType "application/json" -Body $body -SessionVariable session
```

**Создание тестового объекта**

```powershell
$item = @{ name = "Мой объект" } | ConvertTo-Json
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/mock-items/" -Method Post -ContentType "application/json" -Body $item -WebSession $session
```

**Получение списка ролей (админ)**

```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/admin/roles/" -Method Get -WebSession $session
```

## Конфигурация

Константы проекта вынесены в файл `constants.py` (`auth_system/constants.py`):

- `SESSION_LIFETIME_DAYS = 7` – время жизни сессии в днях
- `MIN_PASSWORD_LENGTH = 6` – минимальная длина пароля

При необходимости измените их.

### Проект выполнен в рамках тестового задания – собственная система аутентификации и авторизации на Django REST Framework.
