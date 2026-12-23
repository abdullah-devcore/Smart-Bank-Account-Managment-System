import random
from datetime import datetime
from bank_system.database import load_customers, save_customers, load_accounts, save_accounts, load_transactions, save_transactions


class Customer:

    def __init__(self, customer_id, full_name, email, phone, address, password):
        self.customer_id = customer_id
        self.full_name   = full_name
        self.email       = email
        self.phone       = phone
        self.address     = address
        self.__password  = password

    def get_password(self):
        return self.__password

    def to_dict(self):
        return {
            "customer_id": self.customer_id,
            "full_name":   self.full_name,
            "email":       self.email,
            "phone":       self.phone,
            "address":     self.address,
            "password":    self.__password
        }


class BankAccount:

    def __init__(self, account_number, customer_id, balance):
        self.account_number = account_number
        self.customer_id    = customer_id
        self.balance        = balance
        self.status         = "active"

    def to_dict(self):
        return {
            "account_number": self.account_number,
            "customer_id":    self.customer_id,
            "balance":        self.balance,
            "status":         self.status
        }
class AccountManagement:

    def generate_customer_id(self):
        customer_list    = load_customers()
        existing_ids     = {c["customer_id"] for c in customer_list}
        counter          = len(customer_list) + 1
        while True:
            new_id = "CUST" + str(counter).zfill(4)
            if new_id not in existing_ids:
                return new_id
            counter += 1

    def generate_account_number(self):
        account_list     = load_accounts()
        existing_numbers = [acc["account_number"] for acc in account_list]
        while True:
            new_number = str(random.randint(1000000000000000, 9999999999999999))
            if new_number not in existing_numbers:
                return new_number

    def create_account(self, full_name, email, phone, address, password, initial_balance):
        customer_list = load_customers()

        try:
            initial_balance = int(initial_balance)
        except (TypeError, ValueError):
            return False, "Initial deposit must be a whole number."
        if initial_balance < 1:
            return False, "Initial deposit must be at least 1."

        for customer in customer_list:
            if customer["email"] == email:
                return False, "Email already registered."
            if customer["phone"] == phone:
                return False, "Phone number already registered."

        customer_id   = self.generate_customer_id()
        new_customer  = Customer(customer_id, full_name, email, phone, address, password)
        customer_data = new_customer.to_dict()
        customer_list.append(customer_data)
        save_customers(customer_list)

        account_number = self.generate_account_number()
        new_account    = BankAccount(account_number, customer_id, int(initial_balance))
        account_list   = load_accounts()
        account_list.append(new_account.to_dict())
        save_accounts(account_list)

        # Record initial deposit as the first transaction
        transaction = {
            "account_number": account_number,
            "type":           "Deposit",
            "amount":         int(initial_balance),
            "balance_after":  int(initial_balance),
            "date_time":      datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        transaction_list = load_transactions()
        transaction_list.append(transaction)
        save_transactions(transaction_list)

        return True, (customer_id, account_number)

    def view_account_details(self, account_number):
        account_list  = load_accounts()
        customer_list = load_customers()

        found_account = None
        for account in account_list:
            if account["account_number"] == account_number:
                found_account = account
                break

        if found_account is None:
            return None, None

        found_customer = None
        for customer in customer_list:
            if customer["customer_id"] == found_account["customer_id"]:
                found_customer = customer
                break

        return found_account, found_customer

    def update_customer_info(self, customer_id, phone, email, address):
        customer_list  = load_customers()
        found_customer = None

        for customer in customer_list:
            if customer["customer_id"] == customer_id:
                found_customer = customer
                break

        if found_customer is None:
            return False, "Customer not found."

        # Uniqueness check — email and phone must not belong to a different customer
        for customer in customer_list:
            if customer["customer_id"] == customer_id:
                continue                          # skip self
            if customer["email"] == email:
                return False, "Email already registered to another account."
            if customer["phone"] == phone:
                return False, "Phone number already registered to another account."

        found_customer["phone"]   = phone
        found_customer["email"]   = email
        found_customer["address"] = address
        save_customers(customer_list)

        return True, found_customer

    def get_account_by_number(self, account_number):
        account_list = load_accounts()
        for account in account_list:
            if account["account_number"] == account_number:
                return account
        return None

    def get_customer_by_id(self, customer_id):
        customer_list = load_customers()
        for customer in customer_list:
            if customer["customer_id"] == customer_id:
                return customer
        return None

