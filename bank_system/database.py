import json
import os

# Base directory of the project (one level up from bank_system/)
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _path(filename):
    return os.path.join(_BASE_DIR, "data", filename)

CUSTOMERS_FILE    = _path("customers.json")
ACCOUNTS_FILE     = _path("accounts.json")
TRANSACTIONS_FILE = _path("transactions.json")
ADMINS_FILE       = _path("admins.json")


def load_customers():
    if not os.path.exists(CUSTOMERS_FILE):
        return []
    with open(CUSTOMERS_FILE, "r") as file:
        content = file.read().strip()
        if not content:
            return []
        return json.loads(content)

def save_customers(customer_list):
    with open(CUSTOMERS_FILE, "w") as file:
        json.dump(customer_list, file, indent=4)

def load_accounts():
    if not os.path.exists(ACCOUNTS_FILE):
        return []
    with open(ACCOUNTS_FILE, "r") as file:
        content = file.read().strip()
        if not content:
            return []
        return json.loads(content)

def save_accounts(account_list):
    with open(ACCOUNTS_FILE, "w") as file:
        json.dump(account_list, file, indent=4)

def load_transactions():
    if not os.path.exists(TRANSACTIONS_FILE):
        return []
    with open(TRANSACTIONS_FILE, "r") as file:
        content = file.read().strip()
        if not content:
            return []
        return json.loads(content)

def save_transactions(transaction_list):
    with open(TRANSACTIONS_FILE, "w") as file:
        json.dump(transaction_list, file, indent=4)

def load_admins():
    if not os.path.exists(ADMINS_FILE):
        return []
    with open(ADMINS_FILE, "r") as file:
        content = file.read().strip()
        if not content:
            return []
        return json.loads(content)
