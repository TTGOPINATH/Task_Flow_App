# Task_Flow_App
It is an simple project management app
# TaskFlow - Project & Task Management System

TaskFlow is a web-based Project and Task Management System built using FastAPI, MySQL, HTML, CSS, and JavaScript.

It allows organizations to manage projects, assign tasks, track progress, and maintain role-based access for Admins and Employees.

---

## Features

### Authentication

* User Registration
* User Login
* Secure Password Hashing using Argon2
* Logout Functionality
* Role-Based Access Control (Admin / Employee)

### Project Management

* Create Projects
* Edit Projects
* Delete Projects
* Restore Deleted Projects
* Permanent Project Deletion

### Task Management

* Create Tasks
* Edit Tasks
* Delete Tasks
* Assign Tasks to Employees
* Task Status Tracking
* Task Description Support

### Dashboard

* Total Projects
* Total Tasks
* Completed Tasks
* Pending Tasks
* User Profile Information

### User Roles

#### Admin

* Manage Projects
* Manage Tasks
* Manage Employees
* View Complete Dashboard

#### Employee

* View Assigned Tasks
* Update Task Status
* View Project Details

---

# Project Structure

```text
TaskFlow/
│
├── main.py
│
├── routers/
│   ├── auth.py
│   ├── projects.py
│   └── tasks.py
│
├── services/
│   ├── auth_service.py
│   ├── project_service.py
│   └── task_service.py
│
├── database/
│   └── db.py
│
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── projects.html
│   ├── tasks.html
│   └── ...
│
├── static/
│   ├── style.css
│   ├── app.js
│   └── images/
│
├── requirements.txt
│
└── README.md
```

---

# Requirements

* Python 3.11+
* MySQL Server
* Git

---

# Installation

## 1. Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/TaskFlow.git
```

```bash
cd TaskFlow
```

---

## 2. Create Virtual Environment

### Windows

```bash
python -m venv venv
```

Activate:

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Create MySQL Database

Open MySQL:

```sql
CREATE DATABASE newdb;
```

---

## 5. Configure Database

Open:

```text
main.py
```

Update:

```python
host="localhost"
user="root"
password="YOUR_PASSWORD"
database="newdb"
```

---

## 6. Create Required Tables

### Users

```sql
CREATE TABLE users(
    User_id INT PRIMARY KEY,
    Username VARCHAR(100),
    Mail VARCHAR(255),
    Password VARCHAR(255),
    Role VARCHAR(50)
);
```

### Projects

```sql
CREATE TABLE projects(
    Project_id INT PRIMARY KEY,
    Project_name VARCHAR(255),
    Created_on DATE,
    Deadline DATE,
    Project_Status VARCHAR(50),
    is_deleted BOOLEAN DEFAULT FALSE
);
```

### Tasks

```sql
CREATE TABLE tasks(
    Project_id INT,
    Task_name VARCHAR(255),
    Description TEXT,
    Assigned_to VARCHAR(255),
    Assigned_by VARCHAR(255),
    Deadline DATE,
    Status VARCHAR(50)
);
```

---

# Running the Application

Start FastAPI:

```bash
uvicorn main:app --reload
```

Application:

```text
http://127.0.0.1:8000
```

Swagger API Docs:

```text
http://127.0.0.1:8000/docs
```

---

# Default Workflow

1. Register User
2. Login
3. Create Project
4. Create Tasks
5. Assign Tasks
6. Update Status
7. Track Project Progress

---

# Technologies Used

* FastAPI
* Python
* MySQL
* HTML5
* CSS3
* JavaScript
* Jinja2
* Argon2 Password Hashing

---

# Future Improvements

* JWT Authentication
* Notifications
* File Attachments
* Comments
* Project Analytics
* Email Alerts
* Team Management

---

# Author

Gopinath T

Project: TaskFlow
Year: 2026
