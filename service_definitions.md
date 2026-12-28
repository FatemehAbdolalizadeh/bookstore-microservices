# Service Definitions

## 1. User Service

**Responsibility:** Manages user registration, user information, and authentication.

**Database:** PostgreSQL (`user_db`)

**API Endpoints:**

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns the service home message |
| GET | `/users` | Retrieves all users |
| GET | `/users/{user_id}` | Retrieves a user by ID |
| POST | `/users` | Registers a new user |
| POST | `/login` | Authenticates a user and returns a JWT token |

**API Contract Details:**

- `GET /users`: Retrieves all users. No input parameters. Returns a list of users containing `id`, `name`, and `email`.
- `GET /users/{user_id}`: Retrieves a user by ID. Requires `user_id` as an integer path parameter. Returns 404 if the user does not exist.
- `POST /users`: Registers a new user. Requires `id` (integer), `name` (string), `email` (valid email), and `password` (string) in the request body. Returns 400 if the ID or email already exists.
- `POST /login`: Authenticates a user. Requires `email` and `password` in the request body. Returns a JWT `access_token` and `token_type` after successful authentication. Returns 401 for invalid credentials.

**Response Details:**

- Successful requests return HTTP 200.
- Invalid request data may return HTTP 422.
- Error responses include appropriate HTTP status codes and messages.

**Implementation Notes:**

- User passwords are hashed using bcrypt before being stored in the database.
- The login endpoint verifies the user's email and password.
- After successful authentication, the service generates and returns a JWT access token.
- The current implementation does not yet include a protected profile endpoint or a user profile update endpoint.

## 2. Product Service

**Responsibility:** Manages product information, prices, and stock quantities.

**Database:** PostgreSQL (`product_db`)

**API Endpoints:**

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns the service home message |
| GET | `/products` | Retrieves all products |
| GET | `/products/{product_id}` | Retrieves a product by ID |
| POST | `/products` | Creates a new product |
| PUT | `/products/{product_id}` | Updates an existing product |
| DELETE | `/products/{product_id}` | Deletes a product |

**API Contract Details:**

- `GET /products`: دریافت فهرست محصولات؛ بدون ورودی؛ پاسخ شامل فهرست محصولات.
- `GET /products/{product_id}`: دریافت محصول با شناسه؛ ورودی `product_id` از نوع integer؛ در صورت نبود محصول، خطای 404.
- `POST /products`: ایجاد محصول؛ ورودی شامل `name`، `price` و `stock`؛ نام حداقل ۲ کاراکتر، قیمت مثبت و موجودی غیرمنفی.
- `PUT /products/{product_id}`: ویرایش محصول؛ ورودی `product_id` و بدنه شامل `name`، `price` و `stock`؛ در صورت نبود محصول، خطای 404.
- `DELETE /products/{product_id}`: حذف محصول؛ ورودی `product_id` از نوع integer؛ در صورت نبود محصول، خطای 404.

**Note:** Successful responses use HTTP 200. Invalid request data may return HTTP 422.

**Implementation Notes:**

- Product creation, retrieval, updating, and deletion are implemented.
- Pydantic validates product data to ensure valid names, positive prices, and non-negative stock quantities.
- The service returns a 404 error when a requested product does not exist.
- Product search functionality has not been implemented yet.

## 3. Order Service

**Responsibility:** Creates and manages customer orders. It communicates with the User and Product Services to validate user and product information.

**Database:** PostgreSQL (`order_db`)

**API Endpoints:**

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns the service home message |
| GET | `/orders` | Retrieves all orders |
| POST | `/orders` | Creates a new order |
| GET | `/products/{product_id}` | Retrieves product information through the Product Service |
| GET | `/orders/{order_id}` | Retrieves an order by ID |
| PUT | `/orders/{order_id}` | Updates an order |

**API Contract Details:**

- `GET /orders`: Retrieves all orders. No input parameters. Returns a list of orders.
- `POST /orders`: Creates a new order. Requires `id`, `user_id`, `product_id`, `quantity`, and `status` in the request body. The IDs must be integers, and quantity must be greater than zero.
- `GET /products/{product_id}`: Retrieves product information through the Product Service. Requires `product_id` as an integer path parameter.
- `GET /orders/{order_id}`: Retrieves an order by ID. Requires `order_id` as an integer path parameter. Returns 404 if the order does not exist.
- `PUT /orders/{order_id}`: Updates an order. Requires `order_id` as an integer path parameter and `status` in the request body. Allowed statuses are `pending`, `processing`, `completed`, and `cancelled`.

**Response Details:**

- Successful requests return HTTP 200.
- Invalid data may return HTTP 400 or 422.
- Missing orders, users, or products may return HTTP 404.
- Communication failures with other services may return HTTP 503.

**Implementation Notes:**

- The Order Service communicates with the User and Product Services using HTTPX and REST APIs.
- Before creating an order, it checks whether the specified user and product exist.
- Order quantity must be greater than zero.
- Duplicate order IDs are rejected.
- Order status can be updated to pending, processing, completed, or cancelled.
- The service returns appropriate HTTP errors, including 400, 404, and 503.
- Payment Service integration has not been implemented in the current version.

## 4. Payment Service

**Responsibility:** Manages payments for orders. It communicates with the Order Service to validate orders and records payment results.

**Database:** PostgreSQL (`payment_db`)

**API Endpoints:**

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns the service home message |
| GET | `/payments` | Retrieves all payments |
| POST | `/payments` | Creates a payment record |
| GET | `/payments/{payment_id}` | Retrieves a payment by ID |

**API Contract Details:**

- `GET /payments`: Retrieves all payment records. No input parameters.
- `POST /payments`: Creates a payment record. Requires `id` (integer), `order_id` (integer), `amount` (number greater than zero), and `simulate_failure` (boolean, optional, defaults to false).
- `GET /payments/{payment_id}`: Retrieves a payment by ID. Requires `payment_id` as an integer path parameter. Returns 404 if the payment does not exist.

**Response Details:**

- Successful requests return HTTP 200.
- Invalid data may return HTTP 400 or 422.
- If the order does not exist, the service returns HTTP 404.
- Communication failures with the Order Service may return HTTP 503.
- Payment status is stored as `successful` or `failed`.

**Implementation Notes:**

- The Payment Service communicates with the Order Service using HTTPX and REST APIs to verify that an order exists.
- Payment amounts must be greater than zero.
- Duplicate payment IDs are rejected.
- Payment success and failure are simulated using the `simulate_failure` field.
- Payment results are stored in the Payment database with either `successful` or `failed` status.
- The service returns appropriate HTTP errors, including 400, 404, and 503.
- This implementation simulates payment processing and does not connect to a real payment gateway.

## 5. Notification Service

**Responsibility:** Manages notification records related to users and payments, including their delivery status.

**Database:** PostgreSQL (`notification_db`)

**API Endpoints:**

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns the service home message |
| GET | `/notifications` | Retrieves all notifications |
| POST | `/notifications` | Creates a notification record |
| GET | `/notifications/{notification_id}` | Retrieves a notification by ID |

**Note:** The current implementation stores notification records and their statuses. Actual email or SMS delivery is not implemented yet.

**API Contract Details:**

- `GET /notifications`: Retrieves all notification records. No input parameters.
- `POST /notifications`: Creates a notification record. Requires `id` (integer), `user_id` (integer), `payment_id` (integer), `message` (string), and `status` (string) in the request body. Allowed statuses are `pending`, `sent`, and `failed`.
- `GET /notifications/{notification_id}`: Retrieves a notification by ID. Requires `notification_id` as an integer path parameter. Returns 404 if the notification does not exist.

**Response Details:**

- Successful requests return HTTP 200.
- Invalid data may return HTTP 400 or 422.
- If the payment does not exist, the service returns HTTP 404.
- Communication failures with the Payment Service may return HTTP 503.

**Implementation Notes:**

- The Notification Service communicates with the Payment Service using HTTPX and REST APIs to verify payment records.
- Duplicate notification IDs are rejected.
- Notification status must be one of the following values: `pending`, `sent`, or `failed`.
- The service stores notification messages and their statuses in its own database.
- The service returns appropriate HTTP errors, including 400, 404, and 503.
- Actual email and SMS delivery has not been implemented yet.
- Message queue integration using RabbitMQ or Kafka has not been implemented yet.
---

## 6. Technology Stack Selection

The e-commerce microservices application uses the following technologies:

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Building REST APIs for microservices |
| Pydantic | Request data validation |
| SQLAlchemy | Object-relational mapping (ORM) |
| PostgreSQL | Database management system |
| Psycopg2 | PostgreSQL database connectivity |
| HTTPX | HTTP communication between microservices |
| Python-JOSE | JWT token generation |
| Passlib and bcrypt | Secure password hashing |

### Technology Selection Explanation

- **Python and FastAPI:** Used to develop independent and lightweight REST API services.
- **PostgreSQL:** Provides reliable relational database storage for each microservice.
- **SQLAlchemy:** Simplifies database operations and communication with PostgreSQL.
- **HTTPX:** Enables communication between services through HTTP requests.
- **Pydantic:** Validates incoming API data.
- **JWT:** Used for generating authentication tokens.
- **Passlib and bcrypt:** Used to hash user passwords before storing them in the database.

Each microservice is developed independently and maintains its own PostgreSQL database.
