from bank_system.database import load_customers, load_accounts, save_accounts


class AdminDashboard:

    def get_all_accounts(self):
        account_list  = load_accounts()
        customer_list = load_customers()
        all_records   = []

        for account in account_list:
            for customer in customer_list:
                if customer["customer_id"] == account["customer_id"]:
                    record = {
                        "customer_id":    customer["customer_id"],
                        "account_number": account["account_number"],
                        "full_name":      customer["full_name"],
                        "email":          customer["email"],
                        "phone":          customer["phone"],
                        "balance":        account["balance"],
                        "status":         account["status"]
                    }
                    all_records.append(record)
                    break

        return all_records

    def search_accounts(self, search_term):
        all_records = self.get_all_accounts()
        search_term = search_term.upper()
        results     = []

        for record in all_records:
            if search_term in record["customer_id"] or search_term in str(record["account_number"]):
                results.append(record)

        if not results:
            return False, "No account found with this Customer ID or Account Number."

        return True, results

    def activate_account(self, account_number):
        account_list  = load_accounts()
        found_account = None

        for account in account_list:
            if account["account_number"] == account_number:
                found_account = account
                break

        if found_account is None:
            return False, "Account not found."

        if found_account["status"] == "active":
            return False, "Account is already active."

        found_account["status"] = "active"
        save_accounts(account_list)
        return True, "Account activated successfully."

    def block_account(self, account_number):
        account_list  = load_accounts()
        found_account = None

        for account in account_list:
            if account["account_number"] == account_number:
                found_account = account
                break

        if found_account is None:
            return False, "Account not found."

        if found_account["status"] == "blocked":
            return False, "Account is already blocked."

        found_account["status"] = "blocked"
        save_accounts(account_list)
        return True, "Account blocked successfully."

    def get_total_customers(self):
        return len(load_customers())

    def get_total_bank_balance(self):
        account_list  = load_accounts()
        total_balance = 0
        for account in account_list:
            total_balance += account["balance"]
        return total_balance
