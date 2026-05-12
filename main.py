import json
import os
import hashlib
from datetime import datetime
from unicodedata import digit
import customtkinter as ctk
from tkinter import messagebox

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

admin_username = "admin"
admin_passcode = hashlib.sha256("000000".encode()).hexdigest()


class MiniBank:
    def __init__(self):
        self.app = ctk.CTk()
        self.app.title("Mini Banking System")
        self.app.geometry("600x600")

        self.users = {}
        self.current_user_id = None
        self.load_data()
        self.login_page()
        self.app.mainloop()

    def save_data(self):
        with open("User_data.json", "w") as file:
            json.dump(self.users, file, indent=4)

    def load_data(self):
        if os.path.exists("User_data.json"):
            try:
                with open("User_data.json", "r") as file:
                    self.users = json.load(file)
            except json.JSONDecodeError:
                self.users = {}

    def hash_passcode(self, passcode: str):
        return hashlib.sha256(passcode.encode()).hexdigest()

    def next_user_id(self) -> str:
        if not self.users:
            return "1"
        return str(max(map(int, self.users.keys())) + 1)

    def clear_window(self):
        for widget in self.app.winfo_children():
            widget.destroy()

    def log_transaction(self, user_id: str, transaction_type: str, amount: int, other_user: str = None):
        transaction = {
            "type": transaction_type,
            "amount": amount,
            "time": datetime.now().strftime("%Y-%m-%d , %H:%M:%S")
        }
        if transaction_type == "transfer_sent":
            transaction["transfered_to"] = other_user
        elif transaction_type == "transfer_received":
            transaction["transfered_from"] = other_user

        if "transactions" not in self.users[user_id]:
            self.users[user_id]["transactions"] = []
        self.users[user_id]["transactions"].append(transaction)
        self.save_data()

    def login_page(self):
        self.clear_window()

        ctk.CTkLabel(
            self.app,
            text="Mini Banking System",
            font=("Arial", 30, "bold")
        ).pack(pady=30)

        frame = ctk.CTkFrame(self.app, width=400, height=350)
        frame.pack(pady=20)
        frame.pack_propagate(False)

        ctk.CTkLabel(frame, text="Login", font=("Arial", 28, "bold")).pack(pady=20)

        self.login_username = ctk.CTkEntry(frame, placeholder_text="Username", width=250)
        self.login_username.pack(pady=15)

        self.login_passcode = ctk.CTkEntry(frame, placeholder_text="6-digit Passcode", width=250)
        self.login_passcode.pack(pady=15)

        ctk.CTkButton(frame, text="Login", command=self.login).pack(pady=10)
        ctk.CTkButton(frame, text="Create Account", fg_color="green", command=self.register_page).pack()

    def register_page(self):
        self.clear_window()

        ctk.CTkLabel(
            self.app,
            text="Create Account",
            font=("Arial", 30, "bold")
        ).pack(pady=30)

        frame = ctk.CTkFrame(self.app)
        frame.pack(pady=20)

        self.reg_username = ctk.CTkEntry(frame, placeholder_text="Username", width=250)
        self.reg_username.pack(pady=10)

        self.reg_pass1 = ctk.CTkEntry(frame, placeholder_text="Passcode", width=250)
        self.reg_pass1.pack(pady=10)

        self.reg_pass2 = ctk.CTkEntry(frame, placeholder_text="Confirm Passcode", width=250)
        self.reg_pass2.pack(pady=10)

        self.reg_amount = ctk.CTkEntry(frame, placeholder_text="Initial Deposit", width=250)
        self.reg_amount.pack(pady=10)

        ctk.CTkButton(frame, text="Register", command=self.register).pack(pady=10)
        ctk.CTkButton(frame, text="Back", command=self.login_page).pack()

    def register(self):
        username = self.reg_username.get().strip()
        p1 = self.reg_pass1.get()
        p2 = self.reg_pass2.get()
        amount_str = self.reg_amount.get()

        for user in self.users.values():
            if user["username"] == username:
                messagebox.showerror("Error", "Username already exists")
                return

        if not p1.isdigit() or len(p1) != 6:
            messagebox.showerror("Error", "Passcode must be exactly 6 digits")
            return

        if p1 != p2:
            messagebox.showerror("Error", "Passcodes do not match")
            return
        
        try:
            amount = int(amount_str)
            if amount < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid initial deposit amount")
            return

        user_id = self.next_user_id()
        self.users[user_id] = {
            "username": username,
            "passcode": self.hash_passcode(p1),
            "amount": amount,
            "transactions": [],
            "role": "user"
        }
        self.save_data()
        messagebox.showinfo("Success", "Account created successfully!")
        self.login_page()

    def login(self):
        username = self.login_username.get().strip()
        passcode = self.hash_passcode(self.login_passcode.get())

        if username == admin_username and passcode == admin_passcode:
            self.admin_dashboard()
            return

        for user_id, user in self.users.items():
            if user["username"] == username and user["passcode"] == passcode:
                self.current_user_id = user_id
                self.dashboard()
                return

        messagebox.showerror("Error", "Invalid username or passcode")

    def admin_dashboard(self):
        self.clear_window()
        ctk.CTkLabel(
            self.app,
            text="Admin Dashboard",
            font=("Arial", 30, "bold"),
            text_color="White"
        ).pack(pady=20)

        frame = ctk.CTkFrame(self.app)
        frame.pack(pady=20)

        for user_id, user in self.users.items():
            user_frame = ctk.CTkFrame(frame)
            user_frame.pack(fill="x", pady=5)
            info = ctk.CTkLabel(
                user_frame,
                text=f"ID: {user_id} | Username: {user['username']} | Balance: ${user['amount']}"
            )
            info.pack(side="left", padx=10)

            delete_btn = ctk.CTkButton(
                user_frame,
                text="Delete",
                fg_color="royalblue",
                command=lambda uid=user_id: self.delete_user(uid)
            )
            delete_btn.pack(side="right", padx=10)

        logout_btn = ctk.CTkButton(
            self.app,
            text="Logout",
            fg_color="red3",
            command=self.login_page
        )
        logout_btn.pack(pady=20)

    def delete_user(self, user_id):
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this user?"):
            del self.users[user_id]
            self.save_data()
            messagebox.showinfo("Deleted", "User deleted successfully")
            self.admin_dashboard()

    def dashboard(self):
        self.clear_window()
        user = self.users[self.current_user_id]

        if user.get("role") == "admin":
            ctk.CTkButton(self.app, text="Admin Dashboard", fg_color="red", command=self.admin_dashboard).pack(pady=10)

        ctk.CTkLabel(
            self.app,
            text=f"Welcome, {user['username']}",
            font=("Arial", 30, "bold")
        ).pack(pady=20)

        ctk.CTkLabel(
            self.app,
            text=f"Balance: ${user['amount']}",
            font=("Arial", 22)
        ).pack(pady=10)

        frame = ctk.CTkFrame(self.app)
        frame.pack(pady=20)

        ctk.CTkButton(frame, text="Deposit", command=self.deposit).grid(row=0, column=0, padx=10, pady=10)
        ctk.CTkButton(frame, text="Withdraw", command=self.withdraw).grid(row=0, column=1, padx=10, pady=10)
        ctk.CTkButton(frame, text="Transfer", command=self.transfer).grid(row=0, column=2, padx=10, pady=10)

        ctk.CTkButton(frame, text="Update Info", command=self.update_user_page).grid(row=1, column=0, padx=10, pady=10)
        ctk.CTkButton(frame, text="History", command=self.transaction).grid(row=1, column=1, padx=10, pady=10)
        ctk.CTkButton(frame, text="Logout", fg_color="red3", command=self.login_page).grid(row=1, column=2, padx=10, pady=10)

    def deposit(self):
        input_dialog = ctk.CTkInputDialog(text="Deposit amount:", title="Deposit")
        amount_str = input_dialog.get_input()
        if amount_str is None:
            return

        try:
            amount = int(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive amount")
            return

        self.users[self.current_user_id]["amount"] += amount
        self.log_transaction(self.current_user_id, "deposited", amount)
        messagebox.showinfo("Success", f"${amount} deposited successfully!")
        self.dashboard()

    def withdraw(self):
        input_dialog = ctk.CTkInputDialog(text="Withdraw amount:", title="Withdraw")
        amount_str = input_dialog.get_input()

        if amount_str is None:
            return

        try:
            amount = int(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive amount")
            return

        if self.users[self.current_user_id]["amount"] < amount:
            messagebox.showerror("Error", "Insufficient balance")
            return

        self.users[self.current_user_id]["amount"] -= amount
        self.log_transaction(self.current_user_id, "withdrawn", amount)
        messagebox.showinfo("Success", f"${amount} withdrawn successfully!")
        self.dashboard()

    def transfer(self):
        receiver_dialog = ctk.CTkInputDialog(text="Receiver username:", title="Transfer")
        receiver = receiver_dialog.get_input()
        if not receiver:
            return

        amount_dialog = ctk.CTkInputDialog(text="Amount:", title="Transfer")
        amount_str = amount_dialog.get_input()

        if amount_str is None:
            return

        try:
            amount = int(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid positive amount")
            return

        receiver_id = None
        for user_id, user in self.users.items():
            if user["username"] == receiver:
                receiver_id = user_id
                break

        if not receiver_id:
            messagebox.showerror("Error", "Receiver not found")
            return

        if receiver_id == self.current_user_id:
            messagebox.showerror("Error", "Cannot transfer to yourself")
            return

        if self.users[self.current_user_id]["amount"] < amount:
            messagebox.showerror("Error", "Insufficient balance")
            return

        self.users[self.current_user_id]["amount"] -= amount
        self.users[receiver_id]["amount"] += amount

        sender_name = self.users[self.current_user_id]["username"]
        self.log_transaction(self.current_user_id, "transfer_sent", amount, other_user=receiver)
        self.log_transaction(receiver_id, "transfer_received", amount, other_user=sender_name)

        messagebox.showinfo("Success", f"Transferred ${amount} to {receiver}")
        self.dashboard()

    def update_user_page(self):
        self.clear_window()

        ctk.CTkLabel(self.app, text="Update Info", font=("Arial", 28)).pack(pady=20)

        frame = ctk.CTkFrame(self.app)
        frame.pack(pady=20)

        def change_username():
            dialog = ctk.CTkInputDialog(text="New username:", title="Update Username")
            name = dialog.get_input()
            if not name or not name.strip():
                return
            for user_id, user in self.users.items():
                if user_id != self.current_user_id and user["username"] == name.strip():
                    messagebox.showerror("Error", "Username already exists")
                    return

            self.users[self.current_user_id]["username"] = name.strip()
            self.save_data()
            messagebox.showinfo("Success", "Username updated")
            self.dashboard()

        def change_passcode():
            p1 = ctk.CTkInputDialog(text="New 6-digit passcode:", title="Update Passcode").get_input()
            if not p1:
                return

            if self.users[self.current_user_id]["passcode"] == self.hash_passcode(p1):
                messagebox.showerror("Error", "Passcode already in use.Please choose a different passcode.")
                return

            p2 = ctk.CTkInputDialog(text="Confirm new passcode:", title="Confirm Passcode").get_input()
            if not p2:
                return

            if not p1.isdigit():
                messagebox.showerror("Error", "Passcode must be exactly 6 digits")
                return

            if len(p1) != 6:
                messagebox.showerror("Error", "Passcode must be exactly 6 digits")
                return

            if p1 != p2:
                messagebox.showerror("Error", "Passcodes do not match")
                return

            self.users[self.current_user_id]["passcode"] = self.hash_passcode(p1)
            self.save_data()
            messagebox.showinfo("Success", "Passcode updated")
            self.dashboard()

        ctk.CTkButton(frame, text="Change Username", command=change_username).pack(pady=10)
        ctk.CTkButton(frame, text="Change Passcode", command=change_passcode).pack(pady=10)
        ctk.CTkButton(frame, text="Back", command=self.dashboard).pack(pady=20)

    def transaction(self):
        self.clear_window()

        ctk.CTkLabel(self.app, text="Transaction History", font=("Arial", 28)).pack(pady=20)

        frame = ctk.CTkScrollableFrame(self.app, width=600, height=400)
        frame.pack()

        transactions = self.users[self.current_user_id].get("transactions", [])
        transactions = list(reversed(transactions))
        if not transactions:
            ctk.CTkLabel(frame, text="No transactions yet.", fg_color="gray").pack(anchor="w", pady=5)
        else:
            for t in transactions:
                t_type = t["type"]
                amount = t["amount"]
                time_str = t["time"]

                if t_type == "transfer_sent":
                    line = f"{time_str} : Sent ${amount} to {t['transfered_to']}"
                elif t_type == "transfer_received":
                    line = f"{time_str} : Received ${amount} from {t['transfered_from']}"
                elif t_type == "deposited":
                    line = f"{time_str} : Deposited ${amount}"
                elif t_type == "withdrawn":
                    line = f"{time_str} : Withdrew ${amount}"
                else:
                    line = f"{time_str} : {t_type} ${amount}"

                ctk.CTkLabel(frame, text=line).pack(anchor="w", pady=5)

        ctk.CTkButton(self.app, text="Back", command=self.dashboard).pack(pady=20)

if __name__ == "__main__":
    MiniBank()