# Mini Banking System

     This is a desktop banking application built with Python and CustomTkinter.

It allows users to create accounts, deposit/withdraw money, transfer money,
view transaction history, and update user info(such as username and passcode).
An admin account can manage (view/delete) all users.

## Features

- **User Features**
  - Create a new account (username, 6‑digit passcode, initial deposit)
  - Deposit / withdraw money
  - Transfer money to another user
  - View transaction history (deposits, withdrawals, transfers sent/received with timestamp)
  - Change username or passcode

- **Admin Features**
  - Default admin's username and passcode: 'admin' / '000000'
  - View all users with their balances
  - Can delete any user account

## Technologies

- python 3
- CustomTkinter
- OS module for file handling
- Data persistence with 'User_data.json'
- Hashlib module for hashing user's passcode
- Transaction history with timestamps
