
# E-Commerce Microservices Architecture

```mermaid
flowchart TD
    Client[Client / User]

    Client --> User[User Service]
    Client --> Product[Product Service]
    Client --> Order[Order Service]
    Client --> Payment[Payment Service]
    Client --> Notification[Notification Service]

    Order -->|REST API| User
    Order -->|REST API| Product
    Payment -->|REST API| Order
    Notification -->|REST API| Payment

    User --> UserDB[(user_db - PostgreSQL)]
    Product --> ProductDB[(product_db - PostgreSQL)]
    Order --> OrderDB[(order_db - PostgreSQL)]
    Payment --> PaymentDB[(payment_db - PostgreSQL)]
    Notification --> NotificationDB[(notification_db - PostgreSQL)]
```
