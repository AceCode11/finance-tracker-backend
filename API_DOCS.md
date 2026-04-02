# API Documentation

Base URL: `http://127.0.0.1:5000/api`

## Authentication

All protected routes require a JWT token to be passed in the `Authorization` header:
`Authorization: Bearer <your_jwt_token>`

### 1. Login
*   **Endpoint**: `/auth/login`
*   **Method**: `POST`
*   **Description**: Authenticates a user and returns a JWT token.
*   **Body** (JSON):
    ```json
    {
        "username": "user123",
        "password": "securepassword"
    }
    ```
*   **Response** (200 OK):
    ```json
    {
        "message": "Login successful",
        "token": "eyJhb...",
        "user": { "id": 1, "username": "...", "role": "Viewer" }
    }
    ```

### 2. Sign Up
*   **Endpoint**: `/auth/signup`
*   **Method**: `POST`
*   **Description**: Creates a new user account.
*   **Body** (JSON):
    ```json
    {
        "username": "newuser",
        "email": "user@test.com",
        "password": "securepassword",
        "role": "Viewer" // Options: Viewer, Analyst (Needs Admin approval)
    }
    ```

### 3. Change Password
*   **Endpoint**: `/auth/change-password`
*   **Method**: `PUT`
*   **Auth Required**: Yes
*   **Body** (JSON):
    ```json
    {
        "current_password": "oldpassword",
        "new_password": "newpassword123"
    }
    ```

---

## Admin & Approvals

### 1. Get Pending Users
*   **Endpoint**: `/admin/pending-users`
*   **Method**: `GET`
*   **Auth Required**: Yes (Role: `Admin` only)
*   **Response** (200 OK): Returns list of users where `is_approved = false`.

### 2. Approve User
*   **Endpoint**: `/admin/approve/<user_id>`
*   **Method**: `PUT`
*   **Auth Required**: Yes (Role: `Admin` only)

---

## Transactions

### 1. Create Transaction
*   **Endpoint**: `/transactions/`
*   **Method**: `POST`
*   **Auth Required**: Yes
*   **Body** (JSON):
    ```json
    {
        "amount": 150.50,
        "type": "expense",      // "income" or "expense"
        "category": "Groceries",
        "date": "2024-03-20",   // YYYY-MM-DD
        "note": "Weekly shopping"
    }
    ```

### 2. Get All Transactions
*   **Endpoint**: `/transactions/`
*   **Method**: `GET`
*   **Auth Required**: Yes
*   **Query Parameters** (Optional):
    *   `page`: Page number (default 1)
    *   `per_page`: Records per page (default 10)
    *   `type`: Filter by "income" or "expense"
    *   `category`: Filter by category string
    *   `start_date` / `end_date`: Filter by date range (YYYY-MM-DD)
    *   `export_csv`: Set to `true` to download a CSV file instead of JSON response.

### 3. Get Single Transaction
*   **Endpoint**: `/transactions/<transaction_id>`
*   **Method**: `GET`
*   **Auth Required**: Yes

### 4. Update Transaction
*   **Endpoint**: `/transactions/<transaction_id>`
*   **Method**: `PUT`
*   **Auth Required**: Yes
*   **Body** (JSON): Any combination of amount, type, category, date, or note.

### 5. Delete Transaction
*   **Endpoint**: `/transactions/<transaction_id>`
*   **Method**: `DELETE`
*   **Auth Required**: Yes (Roles: `Admin` or `Viewer` editing their own data. `Analyst` is blocked).

---

## Analytics

### 1. Get Summary Totals
*   **Endpoint**: `/analytics/summary`
*   **Method**: `GET`
*   **Auth Required**: Yes
*   **Query Parameters** (Optional):
    *   `year`: Limit data to specific year
    *   `month`: Limit data to specific month
*   **Response** (200 OK):
    ```json
    {
        "total_income": 4500.00,
        "total_expense": 1200.00,
        "current_balance": 3300.00
    }
    ```

### 2. Category Breakdown
*   **Endpoint**: `/analytics/category-breakdown/<type>` *(where type is 'income' or 'expense')*
*   **Method**: `GET`
*   **Auth Required**: Yes (Roles: `Admin` and `Analyst` only)
*   **Description**: Groups records by category and sums the amounts. Used for doughnut charts.

### 3. Monthly Trends
*   **Endpoint**: `/analytics/monthly-trends`
*   **Method**: `GET`
*   **Auth Required**: Yes (Roles: `Admin` and `Analyst` only)
*   **Description**: Groups income and expenses chronologically by month. Used for line charts.
