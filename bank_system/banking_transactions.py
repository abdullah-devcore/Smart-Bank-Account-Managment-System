from datetime import datetime
from bank_system.database import load_accounts, save_accounts, load_transactions, save_transactions


class Transaction:

    def __init__(self, account_number, transaction_type, amount, balance_after):
        self.account_number   = account_number
        self.transaction_type = transaction_type
        self.amount           = amount
        self.balance_after    = balance_after
        self.date_time        = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return {
            "account_number": self.account_number,
            "type":           self.transaction_type,
            "amount":         self.amount,
            "balance_after":  self.balance_after,
            "date_time":      self.date_time
        }


class BankingTransactions:

    def get_account(self, account_number):
        account_list = load_accounts()
        for account in account_list:
            if account["account_number"] == account_number:
                return account
        return None

    def deposit(self, account_number, amount):
        try:
            amount = int(amount)
        except (TypeError, ValueError):
            return False, "Amount must be a whole number and at least 1."
        if amount < 1:
            return False, "Amount must be at least 1."

        account_list  = load_accounts()
        found_account = None
        for account in account_list:
            if account["account_number"] == account_number:
                found_account = account
                break

        if found_account is None:
            return False, "Account not found."

        if found_account["status"] != "active":
            return False, "Account is blocked. Cannot deposit."

        found_account["balance"] = int(found_account["balance"]) + amount
        save_accounts(account_list)

        new_transaction  = Transaction(account_number, "Deposit", amount, found_account["balance"])
        transaction_list = load_transactions()
        transaction_list.append(new_transaction.to_dict())
        save_transactions(transaction_list)

        return True, found_account["balance"]

    def withdraw(self, account_number, amount):
        try:
            amount = int(amount)
        except (TypeError, ValueError):
            return False, "Amount must be a whole number and at least 1."
        if amount < 1:
            return False, "Amount must be at least 1."

        account_list  = load_accounts()
        found_account = None
        for account in account_list:
            if account["account_number"] == account_number:
                found_account = account
                break

        if found_account is None:
            return False, "Account not found."

        if found_account["status"] != "active":
            return False, "Account is blocked. Cannot withdraw."

        if amount > found_account["balance"]:
            return False, "Insufficient balance."

        found_account["balance"] = int(found_account["balance"]) - amount
        save_accounts(account_list)

        new_transaction  = Transaction(account_number, "Withdrawal", amount, found_account["balance"])
        transaction_list = load_transactions()
        transaction_list.append(new_transaction.to_dict())
        save_transactions(transaction_list)

        return True, found_account["balance"]

    def check_balance(self, account_number):
        found_account = self.get_account(account_number)
        if found_account is None:
            return False, "Account not found."
        return True, found_account["balance"]

    def get_transaction_history(self, account_number):
        transaction_list = load_transactions()
        user_history = [t for t in transaction_list if t["account_number"] == account_number]
        return sorted(user_history, key=lambda t: t["date_time"])
