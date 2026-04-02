# Finance Tracking System

A complete, full-stack Finance Tracking Application built with **Flask**, **SQLAlchemy**, and **Vanilla JavaScript**. This project was designed to demonstrate clean backend architecture, secure role-based access control (RBAC), and practical data handling inside a production-like environment.

---

## ✨ Comprehensive Feature List

This application fulfills all core requirements and optional enhancements for a robust finance tracker:

### 1. Financial Records Management
*   **Full CRUD**: Create, Read, Update, and Delete financial transactions.
*   **Rich Data**: Each transaction stores Amount, Type (Income/Expense), Category, Date, and Optional Notes.
*   **Filtering & Pagination**: Backend supports filtering records by category, type, and date, along with limit/offset pagination to handle large datasets efficiently.

### 2. Summary & Analytics Logic
*   **Dashboard Totals**: Real-time calculation of Total Income, Total Expenses, and Net Balance.
*   **Tiered Analytics**: 
    *   *Basic*: Standard users see their personal financial summaries.
    *   *Advanced*: Analysts and Admins get access to global system data, generating **Monthly Trend Line Charts** and **Expense/Income Breakdown Doughnut Charts** (powered by Chart.js).

### 3. Advanced User & Role Handling (RBAC)
*   **Three Distinct Roles**:
    *   **Viewer**: Can only manage and view their *own* personal transactions.
    *   **Analyst**: Can view *all* system transactions and access advanced global analytics, but cannot delete records.
    *   **Admin**: Full system access, including deleting records and managing users.
*   **Approval Workflow**: New users signing up as an "Analyst" are placed in a `Pending` state. They cannot log in until an Admin explicitly approves their account from the dashboard.
*   **Password Management**: Secure password hashing with Werkzeug and an in-app "Change Password" utility for all users.

### 4. Robust Backend Architecture
*   **Layered Design**: Separation of concerns using Routes (API layer), Services (Business Logic), Models (Data Layer), and Utils (Helpers/Decorators).
*   **JWT Security**: Custom `@token_required` decorators protect endpoints and enforce role restrictions mathematically on the backend.
*   **Data Validation & Error Handling**: Graceful error handling with descriptive JSON responses and appropriate HTTP status codes (400, 401, 403, 404).

### 5. Extra Enhancements
*   **CSV Export**: One-click download of transaction data into a formatted CSV file.
*   **SPA Frontend**: A clean, responsive Single Page Application built with valid HTML5/CSS3 and Vanilla JS (no heavy frameworks required).

---

## 🛠️ Technology Stack

*   **Backend framework**: Python 3, Flask
*   **Database & ORM**: SQLite, SQLAlchemy
*   **Authentication**: PyJWT (JSON Web Tokens)
*   **Frontend**: HTML, CSS, Vanilla JS, Chart.js

---

## 🏁 Setup & Installation Guide

1. **Prerequisites**: Ensure Python 3.8+ is installed.
2. **Clone/Navigate** to the project directory.
3. **Setup Virtual Environment & Install Dependencies**:
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\activate
   # Mac/Linux:
   # source venv/bin/activate
   
   pip install -r requirements.txt
   ```
4. **Run the Application**:
   ```bash
   python run.py
   ```
   *(Note: Running this command automatically creates the `finance.db` database and seeds the default Admin and Analyst accounts).*

---

## 📖 User Manual & Testing Guide (For Reviewers)

To evaluate the system's role-based behavior, the database comes pre-seeded with accounts. Please navigate to `http://127.0.0.1:5000/` in your browser and use the following guides:

### 👑 1. The Admin Experience
The Admin has full control over the system, can see all global data, and manages pending accounts.

*   **Username**: `admin`
*   **Password**: `admin123`
*   **What to test**:
    *   Log in and notice the "Admin: Pending Approvals" panel. (It will be empty initially).
    *   You can see Global Summaries and the Advanced Charts at the top.
    *   You have the ability to delete any transaction.
    *   Click "Change Password" in the top right to test the secure password update flow.

### 📊 2. The Analyst Experience
The Analyst is designed to review global system data and trends, but lacks administrative privileges.

*   **Username**: `analyst`
*   **Password**: `analyst123`
*   **What to test**:
    *   Log in and observe that the "Admin Approvals" panel is hidden.
    *   You still have access to the Monthly Trends and Category Breakdown charts, showing data from all users.
    *   *Security Test*: Attempting to delete a record via the API directly will result in a 403 Forbidden error.

### 👤 3. The Viewer Experience & Approval Workflow
Viewers represent standard users making personal transactions.

*   **What to test**:
    *   Log out and go to the **Sign Up** tab.
    *   Create a new account (e.g., username: `testuser`, password: `password123`) and select **Viewer** as the role.
    *   Log in. Notice that the balance is $0, the Charts are completely hidden, and you only see the records you create.
*   **Testing the Approval Workflow**:
    *   Log out and go to **Sign Up** again.
    *   Create a user named `data_guy` and select **Analyst (Requires Approval)**.
    *   Try to log in with `data_guy` immediately. The system will **block you** with an "Account pending admin approval" message.
    *   Log back in as the **Admin** (`admin` / `admin123`).
    *   You will see `data_guy` in the Pending Approvals panel. Click **Approve**.
    *   Log out, and log back in as `data_guy`. You now have access to the Analyst dashboard!

---

## 📂 Project Structure Overview

```text
finance_tracker/
│
├── run.py                          # Application entry point & DB Seeder
├── config.py                       # Configuration (Secret Keys, DB URI)
├── requirements.txt                # Python dependencies
│
└── app/
    ├── __init__.py                 # App factory and Blueprint registration
    ├── models/
    │   ├── user.py                 # User schema (roles, password hashing)
    │   └── transaction.py          # Transaction schema
    │
    ├── routes/                     # API Endpoints (Controllers)
    │   ├── auth_routes.py          # Login, Signup, Change Password
    │   ├── transaction_routes.py   # CRUD & CSV commands
    │   ├── analytics_routes.py     # Summary & Chart data endpoints
    │   └── admin_routes.py         # User approval endpoints
    │
    ├── services/                   # Business Logic Layer
    │   ├── auth_service.py         
    │   ├── transaction_service.py  
    │   ├── analytics_service.py    
    │   └── admin_service.py        
    │
    ├── utils/
    │   ├── auth_decorator.py       # JWT & Role validation logic
    │   └── helpers.py              # Pagination & CSV parsers
    │
    └── static/                     # Frontend SPA
        ├── index.html              # UI Layout
        ├── style.css               # Clean modern styling
        └── app.js                  # API integration & DOM manipulation
```
