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

