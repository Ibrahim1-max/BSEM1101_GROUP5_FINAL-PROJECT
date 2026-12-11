# PharmaCare – Pharmacy Management System

## 1. Project Overview

PharmaCare is a desktop-based Pharmacy Management System developed with **Python**, **PyQt6**, and **PostgreSQL**. It is designed to help manage day-to-day pharmacy activities through a graphical user interface connected to a relational database.

The application separates the user interface from database operations. The PyQt6 interface is implemented in `main.py`, while database queries and CRUD operations are handled in the database module.

## 2. Main Features

The application provides sections for:

- **Dashboard** – an overview of pharmacy operations.
- **Medicines** – view, search, add, update, and delete medicine records.
- **Categories** – manage medicine categories.
- **Suppliers** – manage supplier information.
- **Customers** – manage customer records.
- **Employees** – manage employee information.
- **Sales** – view and record sales.
- **Purchases** – view purchase records.
- **Inventory** – monitor medicine stock and expiry information.
- **Reports** – view summary information about medicines, customers, suppliers, employees, and sales.

Feature availability depends on the database being correctly configured and populated.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| PyQt6 | Desktop graphical user interface |
| PostgreSQL | Relational database management system |
| pgAdmin | Database administration and query management |
| psycopg2 | Python-to-PostgreSQL connectivity (if used by the installed project environment) |
| Git and GitHub | Version control and project submission |

## 4. Project Structure

The project is organised into application and database components. The following is a guide to the key files and folders; actual filenames may vary slightly in the submitted repository.

```text
Pharmacy_management_system/
│
├── main.py                  # Main PyQt6 application
├── oop_features.py          # OOP demonstration classes/features
│
└── database/
    ├── connection.py        # PostgreSQL connection configuration
    └── queries.py           # Database queries and CRUD functions
```

Add the database creation scripts, sample-data scripts, physical model/ERD, and any test files to the repository where appropriate.

## 5. Requirements

Before running PharmaCare, install:

- Python 3.10 or a compatible version used by your project.
- PostgreSQL.
- pgAdmin (recommended for managing the database).
- The Python packages used by the project, including PyQt6 and the PostgreSQL adapter.

## 6. Database Setup

1. Open PostgreSQL using pgAdmin.
2. Create a database for the project (for example, `pharmacare_db`).
3. Open and execute the project's database SQL script to create the required tables, relationships, keys, and constraints.
4. Execute the sample-data script, if provided.
5. Open `database/connection.py`.
6. Configure the connection settings to match your local PostgreSQL installation:
   - Host
   - Port
   - Database name
   - Username
   - Password

**Security note:** Do not commit database passwords or other secrets to GitHub. Use environment variables or a local configuration file that is excluded from version control. Provide a safe example configuration file with placeholder values if needed.

> The exact SQL script names and database credentials depend on the files and PostgreSQL setup included in your copy of the project.

## 7. Installation

Open a terminal in the project directory and create a virtual environment:

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

Install the packages required by the project:

```bash
pip install PyQt6 psycopg2-binary
```

If the project uses a `requirements.txt` file, install its listed dependencies instead:

```bash
pip install -r requirements.txt
```

## 8. Running the Application

1. Make sure the PostgreSQL server is running.
2. Confirm that the database exists and the connection settings are correct.
3. Activate the project's virtual environment.
4. From the project root directory, run:

```bash
python main.py
```

The PharmaCare desktop application should open.

## 9. Testing the Database Connection

If the project contains `test_connection.py`, run:

```bash
python test_connection.py
```

A successful connection test should display:

```text
PharmaCare is connected to PostgreSQL!
```

If the connection is unsuccessful, check that PostgreSQL is running and that the host, port, database name, username, and password in the connection configuration are correct.

## 10. Database Operations

The database query module contains functions used by the application to retrieve and modify records. Examples of supported operations in the application include:

- Creating and updating medicine records.
- Searching for medicines by name or batch number.
- Retrieving categories and suppliers.
- Retrieving sales and purchase records.
- Updating stock when a sale is recorded.
- Generating summary counts for reports.

Database changes should be tested using the application and, where appropriate, verified in pgAdmin.

## 11. Object-Oriented Programming

The project uses Python classes to organise the desktop application and demonstrate object-oriented programming. The GUI contains classes for application windows, pages, and dialogs. The separate `oop_features.py` module contains additional OOP demonstration classes, including inheritance, abstract classes, mixins, and polymorphism examples.

The OOP demonstration module is separate from the main GUI unless it is explicitly imported and used by the application.

## 12. Database Design and Documentation

Include the following project evidence in the repository:

- Physical database model or ER diagram.
- Relational schema showing tables, primary keys, and foreign keys.
- SQL script for creating the database tables.
- Sample data script.
- SQL queries used by the project.
- Screenshots of the database in pgAdmin.
- Testing evidence for database operations.

If implemented, document the project's PostgreSQL views, indexes, functions or stored procedures, triggers, and transaction examples here. Do not list these as completed features unless they are present in the submitted SQL files and have been tested.

## 13. Troubleshooting

| Problem | What to check |
|---|---|
| Application does not open | Confirm Python and PyQt6 are installed; check the terminal error message. |
| Database connection fails | Confirm PostgreSQL is running and connection settings are correct. |
| A table or relation is missing | Run the correct database creation script in pgAdmin. |
| Records do not appear | Confirm the application is connected to the intended database and that records exist. |
| A Python module is missing | Install the required package in the active virtual environment. |

## 14. Contributors

Add the names and student details of all project group members here.

- Ameynor S Kamara
- Ibrahim Sorie Kamara
- Maria Williams
- Alpha Abubakarr Leigh
- Jemimah Tolno


## 15. Repository Information

- **Project:** PharmaCare – Pharmacy Management System
- **Repository URL:** Add the GitHub repository link here.
- **Version:** 1.0

## 16. Conclusion

PharmaCare brings together a Python/PyQt6 desktop interface and a PostgreSQL database to support pharmacy record management. This README explains the project, its main modules, and the general steps required to configure and run it. Update the setup instructions and feature list to match the exact files and database scripts included in the final GitHub repository.
