# Bank gui· PY
import json
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox
 
 
# ---------------------------------------------------------------- backend
class BankBackend:
    """Same data.json format as the original console app."""
 
    def __init__(self, path="data.json"):
        self.path = path
        self.data = []
        try:
            with open(self.path, "r") as fs:
                self.data = json.loads(fs.read())
        except FileNotFoundError:
            self.data = []
        except Exception as err:
            messagebox.showwarning("Data file", f"Could not read {self.path}: {err}\nStarting empty.")
            self.data = []
 
    def save(self):
        with open(self.path, "w") as fs:
            fs.write(json.dumps(self.data))
 
    @staticmethod
    def generate_accountno():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        chars = digits + alpha + special
        random.shuffle(chars)
        return "".join(chars)
 
    def find(self, account_no, pin):
        try:
            pin = int(pin)
        except ValueError:
            return None
        for acc in self.data:
            if acc["accountNo."] == account_no and acc["pin"] == pin:
                return acc
        return None
 
 
# ---------------------------------------------------------------- UI
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("520x520")
        self.minsize(480, 480)
        self.bank = BankBackend()
 
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("TButton", padding=6)
 
        ttk.Label(self, text="🏦  Bank Management System", style="Title.TLabel").pack(pady=(12, 6))
 
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=(0, 10))
 
        self.build_create(nb)
        self.build_deposit(nb)
        self.build_withdraw(nb)
        self.build_details(nb)
        self.build_update(nb)
        self.build_delete(nb)
 
        self.status = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w").pack(fill="x", side="bottom")
 
    # ---- helpers
    def make_form(self, parent, fields):
        """fields: list of (key, label, secret). Returns dict key -> StringVar."""
        frame = ttk.Frame(parent, padding=16)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)
        vars_ = {}
        for row, (key, label, secret) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 10))
            var = tk.StringVar()
            ttk.Entry(frame, textvariable=var, show="*" if secret else "").grid(
                row=row, column=1, sticky="ew", pady=5)
            vars_[key] = var
        return frame, vars_, len(fields)
 
    def add_tab(self, nb, title):
        tab = ttk.Frame(nb)
        nb.add(tab, text=title)
        return tab
 
    def clear(self, vars_):
        for v in vars_.values():
            v.set("")
 
    def login(self, acc_var, pin_var):
        acc = self.bank.find(acc_var.get().strip(), pin_var.get().strip())
        if acc is None:
            messagebox.showerror("Error", "No such user exists (check account number and PIN).")
        return acc
 
    def info(self, msg):
        self.status.set(msg)
        messagebox.showinfo("Success", msg)
 
    # ---- create
    def build_create(self, nb):
        tab = self.add_tab(nb, "Create")
        frame, v, n = self.make_form(tab, [
            ("name", "Name", False),
            ("age", "Age", False),
            ("contact", "Contact", False),
            ("email", "Email", False),
            ("pin", "4-digit PIN", True),
        ])
        ttk.Button(frame, text="Create Account",
                   command=lambda: self.create_account(v)).grid(row=n, column=0, columnspan=2, pady=14)
 
    def create_account(self, v):
        name = v["name"].get().strip()
        email = v["email"].get().strip()
        try:
            age = int(v["age"].get())
            contact = int(v["contact"].get())
            pin = int(v["pin"].get())
        except ValueError:
            messagebox.showerror("Error", "Age, contact and PIN must be numbers.")
            return
        if not name or "@" not in email:
            messagebox.showerror("Error", "Enter a valid name and email.")
            return
        if age < 18 or len(v["pin"].get().strip()) != 4:
            messagebox.showerror("Error", "Account cannot be created: age must be 18+ and PIN 4 digits.")
            return
        info = {
            "name": name, "age": age, "contact": contact, "email": email, "pin": pin,
            "accountNo.": self.bank.generate_accountno(), "balance": 0,
        }
        self.bank.data.append(info)
        self.bank.save()
        self.clear(v)
        # account number is needed to log in, so show it and allow copying
        self.clipboard_clear()
        self.clipboard_append(info["accountNo."])
        self.info(f"Account created!\n\nAccount No.: {info['accountNo.']}\n(copied to clipboard)")
 
    # ---- deposit / withdraw
    def build_money_tab(self, nb, title, button, action):
        tab = self.add_tab(nb, title)
        frame, v, n = self.make_form(tab, [
            ("acc", "Account number", False),
            ("pin", "PIN", True),
            ("amount", "Amount", False),
        ])
        ttk.Button(frame, text=button,
                   command=lambda: action(v)).grid(row=n, column=0, columnspan=2, pady=14)
 
    def build_deposit(self, nb):
        self.build_money_tab(nb, "Deposit", "Deposit Money", self.deposit)
 
    def build_withdraw(self, nb):
        self.build_money_tab(nb, "Withdraw", "Withdraw Money", self.withdraw)
 
    def read_amount(self, v):
        try:
            return int(v["amount"].get())
        except ValueError:
            messagebox.showerror("Error", "Amount must be a whole number.")
            return None
 
    def deposit(self, v):
        acc = self.login(v["acc"], v["pin"])
        amount = self.read_amount(v)
        if acc is None or amount is None:
            return
        if amount <= 0 or amount > 10000:
            messagebox.showerror("Error", "Deposit must be between 1 and 10000.")
            return
        acc["balance"] += amount
        self.bank.save()
        self.clear(v)
        self.info(f"Deposited {amount}. New balance: {acc['balance']}")
 
    def withdraw(self, v):
        acc = self.login(v["acc"], v["pin"])
        amount = self.read_amount(v)
        if acc is None or amount is None:
            return
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be positive.")
            return
        if acc["balance"] < amount:
            messagebox.showerror("Error", "Insufficient funds.")
            return
        acc["balance"] -= amount
        self.bank.save()
        self.clear(v)
        self.info(f"Withdrew {amount}. New balance: {acc['balance']}")
 
    # ---- details
    def build_details(self, nb):
        tab = self.add_tab(nb, "Details")
        frame, v, n = self.make_form(tab, [
            ("acc", "Account number", False),
            ("pin", "PIN", True),
        ])
        ttk.Button(frame, text="Show Details",
                   command=lambda: self.show_details(v)).grid(row=n, column=0, columnspan=2, pady=10)
        self.details_box = tk.Text(frame, height=9, state="disabled", relief="flat", bg="#f4f4f4")
        self.details_box.grid(row=n + 1, column=0, columnspan=2, sticky="ew")
 
    def show_details(self, v):
        acc = self.login(v["acc"], v["pin"])
        if acc is None:
            return
        self.details_box.config(state="normal")
        self.details_box.delete("1.0", "end")
        for key, value in acc.items():
            if key == "pin":
                value = "****"
            self.details_box.insert("end", f"{key:<12} →  {value}\n")
        self.details_box.config(state="disabled")
        self.status.set("Details loaded")
 
    # ---- update
    def build_update(self, nb):
        tab = self.add_tab(nb, "Update")
        frame, v, n = self.make_form(tab, [
            ("acc", "Account number", False),
            ("pin", "Current PIN", True),
            ("name", "New name", False),
            ("new_pin", "New PIN", True),
            ("age", "New age", False),
            ("email", "New email", False),
            ("contact", "New contact", False),
        ])
        ttk.Label(frame, text="Leave a field empty to keep it unchanged.\n"
                              "Account number and balance can't be changed.",
                  foreground="#666").grid(row=n, column=0, columnspan=2, pady=(8, 0))
        ttk.Button(frame, text="Update Details",
                   command=lambda: self.update_details(v)).grid(row=n + 1, column=0, columnspan=2, pady=10)
 
    def update_details(self, v):
        acc = self.login(v["acc"], v["pin"])
        if acc is None:
            return
        try:
            changes = {}
            if v["name"].get().strip():
                changes["name"] = v["name"].get().strip()
            if v["email"].get().strip():
                changes["email"] = v["email"].get().strip()
            if v["age"].get().strip():
                changes["age"] = int(v["age"].get())
            if v["contact"].get().strip():
                changes["contact"] = int(v["contact"].get())
            if v["new_pin"].get().strip():
                if len(v["new_pin"].get().strip()) != 4:
                    raise ValueError("PIN must be 4 digits")
                changes["pin"] = int(v["new_pin"].get())
        except ValueError as err:
            messagebox.showerror("Error", f"Invalid input: {err}")
            return
        if not changes:
            messagebox.showinfo("Nothing to do", "No changes entered.")
            return
        acc.update(changes)
        self.bank.save()
        self.clear(v)
        self.info("Details updated successfully.")
 
    # ---- delete
    def build_delete(self, nb):
        tab = self.add_tab(nb, "Delete")
        frame, v, n = self.make_form(tab, [
            ("acc", "Account number", False),
            ("pin", "PIN", True),
        ])
        ttk.Button(frame, text="Delete Account",
                   command=lambda: self.delete_account(v)).grid(row=n, column=0, columnspan=2, pady=14)
 
    def delete_account(self, v):
        acc = self.login(v["acc"], v["pin"])
        if acc is None:
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?"):
            self.bank.data.remove(acc)
            self.bank.save()
            self.clear(v)
            self.info("User deleted successfully.")
 
 
if __name__ == "__main__":
    BankApp().mainloop()
