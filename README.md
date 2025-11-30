# 📌 Client Query Management System

A fully functional real-time **query management platform** built using **Python, Streamlit, MySQL, and Pandas**.  
It enables **clients to raise support queries** and **support teams to manage & resolve them**, while an **Admin oversees the entire system**.

## Features

| Role | Access |
|------|--------|
| **Admin** | Can create accounts for Clients and Support users. Also view system-wide query analytics. |
| **Client** | Can submit new queries and view the status of their previous queries. |
| **Support** | Can view and close assigned queries. Query closure time and support user are recorded. |

## Tech Stack

- **Python**
- **Streamlit** (Frontend UI)
- **MySQL** (Database)
- **Pandas**
- **Datetime**
- **MySQL Connector**

## 📂 Project Structure

```
client_query_system/
│
├── app.py
├── auth.py
├── database.py
├── admin_page.py
├── client_page.py
├── support_page.py
└── venv/
```

## 🧩 Database Setup

```sql
CREATE DATABASE query_management;
USE query_management;

CREATE TABLE users (
    username VARCHAR(255) UNIQUE,
    hashed_password VARCHAR(255),
    role ENUM('Admin', 'Client', 'Support') NOT NULL
);

CREATE TABLE queries (
    query_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(255),                          
    mail_id VARCHAR(255),
    mobile_number VARCHAR(50),
    query_heading TEXT,
    query_description TEXT,
    status ENUM('Open', 'Closed') DEFAULT 'Open',
    query_created_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    query_closed_time DATETIME NULL,
    closed_by VARCHAR(255) NULL                     
);

CREATE TABLE messages (
    message_id INT PRIMARY KEY AUTO_INCREMENT,
    query_id INT NOT NULL,                          
    sender_username VARCHAR(255) NOT NULL,
    sender_role ENUM('Client', 'Support') NOT NULL,
    message_text TEXT NOT NULL,
    sent_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_messages_query
        FOREIGN KEY (query_id)
        REFERENCES queries(query_id)
        ON DELETE CASCADE
);

```

Default admin:
| Username | Password |
|----------|----------|
| `admin`  | `Admin@123` |

## Running the Project

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## 📝 Usage Guide

### Admin
- Login as admin/Admin@123
- Create Client/Support users
- View system query analysis

### Client
- Submit and track queries

### Support
- View, filter and close queries

## 📊 Sample Metrics

- Total Queries
- Open Queries
- Closed Queries
- Average Resolution Time (hrs)

## 📚 Skills Developed

- Python, SQL
- Streamlit, Data Visualization
- Authentication, Session Management

## 🧪 Future Enhancements

- Email notifications
- CSV Export
- Password reset

## 🏁 Conclusion

This system efficiently manages client support queries and dashboards.

