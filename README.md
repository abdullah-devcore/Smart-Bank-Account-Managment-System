# 🏦 SmartBank -- Bank Account Management System

A Python-based banking management system built using Object-Oriented
Programming (OOP), with a Streamlit web interface and JSON file storage.

------------------------------------------------------------------------

## 🛠️ Tech Stack

-   **Language:** Python
-   **Frontend:** Streamlit
-   **OOP:** Classes, Inheritance, Encapsulation, Abstraction,
    Polymorphism
-   **Storage:** JSON Files
-   **File Handling:** Python File Handling

------------------------------------------------------------------------

## 📦 Features

### Week 1 -- Admin Dashboard & Reports

-   View all registered accounts.
-   Search accounts by Customer ID or account number.
-   Activate or block accounts.
-   Display total customers.
-   Display total bank balance.
-   Create the basic project package and data folder.
-   Initialize `__init__.py` and JSON data files.

### Week 2 -- Banking Transactions & Authentication System

**Banking Transactions**

-   Deposit money.
-   Withdraw money.
-   Check account balance.
-   Validate transaction amounts.
-   View personal transaction history.
-   Save transaction records permanently.

**Authentication System**

-   Customer registration and login.
-   Admin login.
-   Password verification.
-   Change password.
-   Logout functionality.

### Week 3 -- Account Management & Database

**Account Management**

-   Create new customer accounts.
-   Generate unique Customer IDs.
-   Generate unique account numbers.
-   View account details.
-   Update customer information.

**Database / File Handling**

-   Create `database.py`.
-   Manage JSON file paths.
-   Read customer, account, transaction, and admin records.
-   Save updated records to JSON files.
-   Maintain permanent data storage.

### Week 4 -- Streamlit Application (`app.py`)

-   Develop the main Streamlit application.
-   Create the user interface.
-   Integrate all four feature modules.
-   Implement customer and admin navigation.
-   Connect frontend components with backend functionality.
-   Test the complete application.

------------------------------------------------------------------------

## 📁 Project Structure

``` text
SmartBank/
│
├── app.py
├── requirements.txt
├── README.md
│
├── bank_system/
│   ├── __init__.py
│   ├── database.py
│   ├── account_management.py
│   ├── authentication_system.py
│   ├── banking_transactions.py
│   └── admin_dashboard_reports.py
│
└── data/
    ├── customers.json
    ├── accounts.json
    ├── transactions.json
    └── admins.json
```

------------------------------------------------------------------------

## 📅 Week-Wise Development Plan

  -----------------------------------------------------------------------
  Week                                Assigned Work
  ----------------------------------- -----------------------------------
  Week 1                              Admin Dashboard & Reports, project
                                      package initialization, JSON data
                                      files

  Week 2                              Banking Transactions &
                                      Authentication System

  Week 3                              Account Management & Database
                                      (`database.py`)

  Week 4                              Main Streamlit Application
                                      (`app.py`) and module integration


  -----------------------------------------------------------------------

------------------------------------------------------------------------

## ▶️ How to Run

### 1. Clone the repository

``` bash
git clone https://github.com/abdullah-devcore/Bank-Account-Management-System.git
cd Bank-Account-Management-System
```

### 2. Install dependencies

``` bash
pip install -r requirements.txt
```

### 3. Run the application

``` bash
streamlit run app.py
```

------------------------------------------------------------------------

## 🔐 Default Admin Login

  Field      Value
  ---------- ------------

  Username   `admin`
  
  Password   `admin123`

------------------------------------------------------------------------

## 📌 Important Notes

-   All data is stored in JSON files; no database server is required.
-   Successful transactions are saved permanently.
-   Customers can view their transaction history but cannot edit or
    delete saved transactions.
-   Failed transactions are not saved as successful records.
-   Customer and admin functionalities are kept separate.
-   The project scope is limited to the four main feature blocks.
-   All modules will be integrated into the main Streamlit application
    during Week 4.

------------------------------------------------------------------------

## 👨‍💻 Developed For

**OOP Lab Project -- 4-Week Development Plan**

**Project:** SmartBank -- Bank Account Management System

**Technologies:** Python \| OOP \| Streamlit \| JSON File Handling
