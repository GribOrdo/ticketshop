# БилетОнлайн — итоговый проект React + Django

**Студент:** Белов Григорий  
**Зачётная книжка:** 241520  
**Вариант:** Д5–М2 (билеты на мероприятия; промокоды и скидки)

## О проекте

Сервис продажи электронных билетов. Django-проект из лабораторной 0.3 сохранён как backend, React SPA находится в frontend. Существующие шаблоны Django и admin panel остаются доступными для диагностики; работа сотрудника на защите демонстрируется в React.

### Роли и сценарии

1. Гость просматривает афишу, ищет события, выбирает категории мест.
2. Покупатель регистрируется и входит по JWT.
3. Покупатель фильтрует афишу по категории, площадке, дате, наличию и сортирует её.
4. Покупатель выбирает количество билетов в каждой категории мест и сохраняет корзину.
5. Покупатель применяет промокод и видит причину отказа.
6. Покупатель оформляет заказ; сервер рассчитывает цену, скидку и списывает места.
7. Покупатель видит только свои заказы и отменяет новые.
8. Покупатель редактирует свой профиль.
9. Сотрудник добавляет и редактирует мероприятия, афишу и категории мест.
10. Сотрудник фильтрует заказы и меняет только допустимые статусы.
11. Сотрудник создаёт и деактивирует промокоды, видит счётчик использований.
12. Администратор имеет доступ к рабочему месту и админ-панели.

### Модели и правила

```mermaid
erDiagram
    Category ||--o{ Event : contains
    Venue ||--o{ Event : hosts
    Event ||--o{ SeatCategory : offers
    User ||--o{ Order : creates
    Order ||--o{ OrderItem : contains
    SeatCategory ||--o{ OrderItem : references
    PromoCode o|--o{ Order : discounts
```
Прошедшие события скрываются, покупка невозможна. На событие не более 6 билетов суммарно по всем категориям. Остатки списываются по SeatCategory, цены фиксируются в OrderItem. Промокод проверяется при предварительном расчёте и повторно при оформлении; скидка ограничена суммой заказа. Потребление промокода и списание мест выполняются в одной транзакции. При отмене места возвращаются, счётчик использований не уменьшается (правило прежней версии).

## Контракт REST API

Все адреса заканчиваются слешем. Публичные запросы доступны без токена; защищённые требуют Authorization: Bearer ACCESS. Ошибки 400 содержат поля или detail, 401 — без авторизации, 403 — роль запрещена, 404 — объект отсутствует или чужой.

| Метод | Адрес | Доступ | Назначение |
|---|---|---|---|
| GET | /api/catalog/events/ | все | Афиша: search, category, venue, date, stock, sort, page |
| GET | /api/catalog/events/stats/ | все | Число событий и событий с местами |
| GET | /api/catalog/events/{id}/ | все | Карточка будущего активного мероприятия |
| GET | /api/catalog/categories/ | все | Категории |
| GET | /api/catalog/venues/ | все | Площадки |
| POST | /api/auth/register/ | все | Регистрация |
| POST | /api/auth/token/ | все | JWT |
| POST | /api/auth/token/refresh/ | все | Обновление JWT |
| GET, PATCH, PUT | /api/auth/me/ | вошедший | Свой профиль |
| GET, POST | /api/orders/ | вошедший | Свои заказы / создание |
| GET | /api/orders/{id}/ | владелец | Заказ |
| POST | /api/orders/{id}/cancel/ | владелец | Отмена нового заказа |
| POST | /api/promo/check/ | все | Проверка промокода по текущей сумме |
| GET, POST | /api/manager/events/ | персонал | Список всех событий / добавление |
| GET, PUT, PATCH | /api/manager/events/{id}/ | персонал | Просмотр / редактирование, включая фото |
| GET, POST | /api/manager/tickets/ | персонал | Категории мест / добавление |
| GET, PUT, PATCH | /api/manager/tickets/{id}/ | персонал | Редактирование цены и остатка |
| GET | /api/manager/orders/ | персонал | Список всех заказов, status |
| GET | /api/manager/orders/{id}/ | персонал | Просмотр заказа |
| POST | /api/manager/orders/{id}/status/ | персонал | Допустимая смена статуса |
| GET, POST | /api/manager/promos/ | персонал | Список / создание промокодов |
| GET, PUT, PATCH | /api/manager/promos/{id}/ | персонал | Редактирование / деактивация |
| GET | /api/catalog/categories/{id}/, /api/catalog/venues/{id}/ | все | Справочник |
| GET | /api/ | вошедший | Корень маршрутизатора DRF |

### Примеры JSON (демонстрационные ID заменяются реальными)

GET /api/catalog/events/?search=джаз&page=1

```json
{"count":1,"next":null,"previous":null,"results":[{"id":1,"title":"Вечер джаза","category":1,"venue":1,"starts_at":"2027-01-15T19:00:00+07:00","tickets":[{"id":1,"name":"Стандарт","price":1000,"stock":50}],"min_price":1000,"available":50}]}
```

POST /api/auth/token/

```json
{"username":"buyer","password":"BuyerDemo2026!"}
```

Ответ: `{"access":"...","refresh":"..."}`.

POST /api/promo/check/

```json
{"code":"WELCOME10","subtotal":2000}
```

Ответ: `{"code":"WELCOME10","discount":200,"total":1800}`.

POST /api/orders/

```json
{"full_name":"Григорий Белов","phone":"+79000000000","comment":"","promo_code":"WELCOME10","items":[{"ticket_id":1,"quantity":2}]}
```

Ответ 201: заказ со снимком цены, promo_code, subtotal, discount, total, status и items.

### Допустимые переходы

new → confirmed или cancelled; confirmed → done или cancelled. Покупатель может только отменить собственный new. done и cancelled — конечные.

## Установка и запуск с чистого клона

Требования: Git, Python версии, поддерживающей Django 6.1.3 (3.12+), Node.js, совместимый с используемым Vite. После первоначального создания frontend обязательно закоммитировать package.json и package-lock.json.

### Windows, PowerShell — окно 1

```powershell
git clone https://github.com/GribOrdo/ticketshop.git ticketshop-final-check
cd ticketshop-final-check/backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

### Windows — окно 2

```powershell
cd ticketshop-final-check/frontend
npm ci
npm run dev
```

Афиша: http://localhost:5173/. Django: http://127.0.0.1:8000/. Для разработки Vite проксирует /api и /media. frontend/.env.example содержит VITE_API_URL; пустое значение означает прокси. DJANGO_SECRET_KEY и DJANGO_DEBUG можно передать как переменные окружения, локальное значение ключа предназначено только для учебного запуска.

### Демонстрационные пользователи (не реальные пароли)

| Роль | Логин | Пароль |
|---|---|---|
| Покупатель | buyer | BuyerDemo2026! |
| Менеджер | manager | ManagerDemo2026! |

Администратор: `python manage.py createsuperuser`. При использовании старой локальной базы, где пароль менялся, восстановить через changepassword. 
Промокоды: WELCOME10 — 10% от 1000 ₽; SALE500 — 500 ₽ от 1500 ₽; BIGSALE — фиксированная скидка, ограниченная суммой; LASTONE — одно применение; EXPIRED — просрочен; STUDENT10 — 10% от 2000 ₽. Для старой локальной демобазы можно обновить истёкшие демонстрационные даты: `python manage.py seed_demo --refresh-dates`. Команда не удаляет заказы или не сбрасывает остатки/счётчики.

## Выбранные расширения

- Р3 — режим данных React Router: createBrowserRouter, eventLoader, profileAction, useNavigation и errorElement.
- Р6 — разбивка кода: Checkout и рабочее место персонала через React.lazy/Suspense. Зафиксировать реальные размеры при сборке на КТ3 и КТ4 (см. таблицу).
- Р10 — светлая/тёмная/системная тема через CSS-переменные, сохранение выбора, клавиатурный фокус, проверка контраста.

| Сборка | Размер основного JS | Отдельные чанки |
|---|---|---|
| КТ3, до lazy |124 modules transformed. | built in 365ms
| КТ3, до lazy |dist/index.html                   0.36 kB | gzip:   0.29 kB
| КТ3, до lazy |dist/assets/index-DLhk60g1.css    3.73 kB | gzip:   1.37 kB
| КТ3, до lazy |dist/assets/index-DKnKM0O4.js   349.16 kB | gzip: 108.83 kB
| КТ4, после lazy |122 modules transformed. | built in 305ms
| КТ4, после lazy |dist/index.html                             0.36 kB | gzip:   0.29 kB
| КТ4, после lazy |dist/assets/index-DLhk60g1.css              3.73 kB | gzip:   1.37 kB
| КТ4, после lazy |dist/assets/ManagerEvents-QScFyVuO.js       0.78 kB | gzip:   0.50 kB
| КТ4, после lazy |dist/assets/ManagerOrders-BUMvw0BK.js       1.55 kB | gzip:   0.93 kB
| КТ4, после lazy |dist/assets/CheckoutPage-tLtTjW4N.js        2.12 kB | gzip:   1.20 kB
| КТ4, после lazy |dist/assets/ManagerPromos-zLEDHXAv.js       3.14 kB | gzip:   1.51 kB
| КТ4, после lazy |dist/assets/ManagerEventForm-6XI9krtL.js    5.73 kB | gzip:   2.27 kB
| КТ4, после lazy |dist/assets/index-I6MK5iVg.js             342.67 kB | gzip: 107.68 kB


Не выдавайте примерные числа за фактические: скопируйте вывод своих сборок.

## Автоматические проверки

В backend:

```powershell
python manage.py check
python manage.py makemigrations --check
python manage.py test
```

В frontend:

```powershell
npm run lint
npm run build
```

Проверить также ширину экрана 360 px, смену темы, F5 защищённой страницы, 401/403/404, просроченный JWT, отказ при 7 билетах, нехватке мест, истёкшем и исчерпанном промокоде. Оформление и отмена должны соответствовать сервисному слою.

В итоге мы получаем платформу на React + Django.

Итоговый тег: v2.0 после успешных проверок.
