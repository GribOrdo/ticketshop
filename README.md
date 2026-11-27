# БилетОнлайн

Вариант Д5-М2. Билеты на мероприятия — промокоды и скидки.

## Схема базы данных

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