import json
import random
import string
from pathlib import Path

import streamlit as st

DB_FILE = Path("data.json")

st.set_page_config(page_title="Bank Management System", page_icon="🏦", layout="centered")


# ---------- Data layer ----------
def load_data():
    if DB_FILE.exists():
        try:
            return json.loads(DB_FILE.read_text())
        except Exception as err:
            st.error(f"Could not read {DB_FILE}: {err}")
    return []


def save_data(data):
    DB_FILE.write_text(json.dumps(data))


def generate_account_no(existing):
    while True:
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        acc = digits + alpha + special
        random.shuffle(acc)
        acc = "".join(acc)
        if acc not in existing:
            return acc


def find_user(data, account_no, pin):
    """Return the matching account dict, or None."""
    try:
        pin = int(pin)
    except (TypeError, ValueError):
        return None
    for u in data:
        if u["accountNo."] == account_no.strip() and u["pin"] == pin:
            return u
    return None


def auth_fields(prefix):
    """Account number + PIN inputs reused on every page."""
    c1, c2 = st.columns(2)
    acc = c1.text_input("Account number", key=f"{prefix}_acc")
    pin = c2.text_input("4-digit PIN", type="password", max_chars=4, key=f"{prefix}_pin")
    return acc, pin


# ---------- Pages ----------
def page_create(data):
    st.subheader("Create Account")
    with st.form("create_form", clear_on_submit=True):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1)
        contact = st.text_input("Contact number")
        email = st.text_input("Email ID")
        pin = st.text_input("4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create account", use_container_width=True)

    if not submitted:
        return
    if not name.strip():
        st.error("Name is required.")
    elif age < 18:
        st.error("You must be at least 18 years old.")
    elif not contact.isdigit():
        st.error("Contact must contain digits only.")
    elif not (pin.isdigit() and len(pin) == 4 and pin[0] != "0"):
        st.error("PIN must be exactly 4 digits (cannot start with 0).")
    else:
        info = {
            "name": name.strip(),
            "age": int(age),
            "contact": int(contact),
            "email": email.strip(),
            "pin": int(pin),
            "accountNo.": generate_account_no({u["accountNo."] for u in data}),
            "balance": 0,
        }
        data.append(info)
        save_data(data)
        st.success("Bank account created successfully!")
        st.info("Save your account number — you need it to log in.")
        st.code(info["accountNo."])
        st.json({k: v for k, v in info.items() if k != "pin"})


def page_deposit(data):
    st.subheader("Deposit Money")
    with st.form("deposit_form"):
        acc, pin = auth_fields("dep")
        amount = st.number_input("Amount to deposit", min_value=0, step=100)
        submitted = st.form_submit_button("Deposit", use_container_width=True)

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif amount > 10000:
            st.error("Sorry, the maximum deposit per transaction is 10,000.")
        else:
            user["balance"] += int(amount)
            save_data(data)
            st.success(f"Deposited {amount}. New balance: {user['balance']}")


def page_withdraw(data):
    st.subheader("Withdraw Money")
    with st.form("withdraw_form"):
        acc, pin = auth_fields("wd")
        amount = st.number_input("Amount to withdraw", min_value=0, step=100)
        submitted = st.form_submit_button("Withdraw", use_container_width=True)

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif amount <= 0:
            st.error("Enter an amount greater than 0.")
        elif user["balance"] < amount:
            st.error("Insufficient funds.")
        else:
            user["balance"] -= int(amount)
            save_data(data)
            st.success(f"Withdrawn {amount}. New balance: {user['balance']}")


def page_details(data):
    st.subheader("Account Details")
    with st.form("details_form"):
        acc, pin = auth_fields("det")
        submitted = st.form_submit_button("Show details", use_container_width=True)

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
            return
        st.metric("Balance", user["balance"])
        c1, c2 = st.columns(2)
        c1.write(f"**Name:** {user['name']}")
        c1.write(f"**Age:** {user['age']}")
        c1.write(f"**Account No.:** `{user['accountNo.']}`")
        c2.write(f"**Email:** {user['email']}")
        c2.write(f"**Contact:** {user['contact']}")


def page_update(data):
    st.subheader("Update Details")
    st.caption("Account number and balance cannot be changed. Leave a field empty to keep it as is.")
    with st.form("update_form"):
        acc, pin = auth_fields("upd")
        st.divider()
        new_name = st.text_input("New name")
        new_pin = st.text_input("New PIN", type="password", max_chars=4)
        new_age = st.text_input("New age")
        new_email = st.text_input("New email")
        new_contact = st.text_input("New contact")
        submitted = st.form_submit_button("Update", use_container_width=True)

    if not submitted:
        return
    user = find_user(data, acc, pin)
    if not user:
        st.error("No such user exists.")
        return

    updates = {}
    if new_name.strip():
        updates["name"] = new_name.strip()
    if new_email.strip():
        updates["email"] = new_email.strip()
    if new_pin:
        if new_pin.isdigit() and len(new_pin) == 4 and new_pin[0] != "0":
            updates["pin"] = int(new_pin)
        else:
            st.error("PIN must be exactly 4 digits (cannot start with 0).")
            return
    if new_age:
        if new_age.isdigit() and int(new_age) >= 18:
            updates["age"] = int(new_age)
        else:
            st.error("Age must be a number, 18 or above.")
            return
    if new_contact:
        if new_contact.isdigit():
            updates["contact"] = int(new_contact)
        else:
            st.error("Contact must contain digits only.")
            return

    if not updates:
        st.warning("Nothing to update.")
        return
    user.update(updates)
    save_data(data)
    st.success("Details updated successfully.")


def page_delete(data):
    st.subheader("Delete Account")
    with st.form("delete_form"):
        acc, pin = auth_fields("del")
        confirm = st.checkbox("I really want to permanently delete my account")
        submitted = st.form_submit_button("Delete account", use_container_width=True)

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif not confirm:
            st.warning("Tick the confirmation box to delete.")
        else:
            data.remove(user)
            save_data(data)
            st.success("User deleted successfully.")


# ---------- Main ----------
PAGES = {
    "🆕 Create Account": page_create,
    "💰 Deposit Money": page_deposit,
    "💸 Withdraw Money": page_withdraw,
    "📄 Show Details": page_details,
    "✏️ Update Details": page_update,
    "🗑️ Delete Account": page_delete,
}

st.title("🏦 Bank Management System")
choice = st.sidebar.radio("Menu", list(PAGES.keys()))
PAGES[choice](load_data())
