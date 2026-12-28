# Database Design

## 1. User Database

**Database Name:** `user_db`  
**Table Name:** `users`  
**Database:** PostgreSQL

| Column | Data Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY, NOT NULL |
| name | VARCHAR(100) | NOT NULL |
| email | VARCHAR(255) | NOT NULL, UNIQUE |
| password_hash | VARCHAR(255) | NOT NULL |
| created_at | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

The email column has a unique index to prevent duplicate email addresses.

## 2. Product Database

**Database Name:** `product_db`  
**Table Name:** `products`  
**Database:** PostgreSQL

| Column | Data Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY, NOT NULL |
| name | VARCHAR(100) | NOT NULL |
| price | NUMERIC(10,2) | NOT NULL, CHECK (price > 0) |
| stock | INTEGER | NOT NULL, CHECK (stock >= 0) |

Additional database constraints:
- `check_product_price_positive`: ensures that product prices are greater than zero.
- `check_product_stock_nonnegative`: ensures that stock values cannot be negative.

The application uses `0` as the default stock value.

## 3. Order Database

**Database Name:** `order_db`  
**Table Name:** `orders`  
**Database:** PostgreSQL

| Column | Data Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY, NOT NULL |
| user_id | INTEGER | NOT NULL |
| product_id | INTEGER | NOT NULL |
| quantity | INTEGER | NOT NULL, CHECK (quantity > 0) |
| status | VARCHAR(50) | NOT NULL |
| created_at | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Additional database constraint:
- `check_quantity_positive`: ensures that order quantities are greater than zero.

The application uses `pending` as the default order status.

`user_id` and `product_id` refer to records managed by the User and Product services.

## 4. Payment Database

**Database Name:** `payment_db`  
**Table Name:** `payments`  
**Database:** PostgreSQL

| Column | Data Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY, NOT NULL |
| order_id | INTEGER | NOT NULL |
| amount | NUMERIC(10,2) | NOT NULL, CHECK (amount > 0) |
| status | VARCHAR(50) | NOT NULL |
| created_at | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Additional database constraint:
- `check_payment_amount_positive`: ensures that payment amounts are greater than zero.

The application uses `successful` as the default payment status.

`order_id` refers to an order managed by the Order service.

## 5. Notification Database

**Database Name:** `notification_db`  
**Table Name:** `notifications`  
**Database:** PostgreSQL

| Column | Data Type | Constraints |
|---|---|---|
| id | INTEGER | PRIMARY KEY, NOT NULL |
| user_id | INTEGER | NOT NULL |
| payment_id | INTEGER | NOT NULL |
| message | VARCHAR(500) | NOT NULL |
| status | VARCHAR(50) | NOT NULL |
| created_at | TIMESTAMP WITH TIME ZONE | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

The application uses `pending` as the default notification status.

`user_id` and `payment_id` refer to records managed by the User and Payment services.

## 6. Database Design Principles

- Each microservice has its own independent PostgreSQL database.
- Each table has its own primary key.
- No foreign keys are created between different microservice databases.
- References to records in other services are managed through service-to-service REST API communication.
- Timestamps use `TIMESTAMP WITH TIME ZONE` to store timezone-aware date and time values.
- Database constraints help maintain data integrity.
