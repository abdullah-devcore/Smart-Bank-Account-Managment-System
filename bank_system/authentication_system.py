from bank_system.database import load_customers, save_customers, load_admins


class AuthenticationSystem:

    def customer_login(self, identifier, password):
        customer_list = load_customers()

        for customer in customer_list:
            if customer["email"] == identifier or customer["phone"] == identifier:
                if customer["password"] == password:
                    return True, customer
                else:
                    return False, "Incorrect password."

        return False, "Email or phone number not found."

    def admin_login(self, username, password):
        admin_list = load_admins()

        for admin in admin_list:
            if admin["username"] == username:
                if admin["password"] == password:
                    return True, admin
                else:
                    return False, "Incorrect password."

        return False, "Admin username not found."

    def change_password(self, customer_id, old_password, new_password):
        customer_list = load_customers()

        for customer in customer_list:
            if customer["customer_id"] == customer_id:
                if customer.get("password") != old_password:
                    return False, "Old password is incorrect."
                if old_password == new_password:
                    return False, "New password must be different from the current password."
                customer["password"] = new_password
                save_customers(customer_list)
                return True, "Password changed successfully."

        return False, "Customer not found."
