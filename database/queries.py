from database.connection import connect_db


def get_all_medicines():
    connection = connect_db()

    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                medicine_id, medicine_name, category_id, supplier_id,
                batch_number, unit_price, quantity_in_stock,
                reorder_level, expiry_date
            FROM medicines
            WHERE COALESCE(is_active, TRUE) = TRUE
            ORDER BY medicine_id DESC;
        """)
        return cursor.fetchall()
    except Exception as error:
        print("Error retrieving medicines:", error)
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()

def search_medicines(search_text):
    connection = connect_db()

    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                medicine_id, medicine_name, category_id, supplier_id,
                batch_number, unit_price, quantity_in_stock,
                reorder_level, expiry_date
            FROM medicines
            WHERE COALESCE(is_active, TRUE) = TRUE
              AND (
                    medicine_name ILIKE %s
                    OR batch_number ILIKE %s
              )
            ORDER BY medicine_id DESC;
        """, (f"%{search_text}%", f"%{search_text}%"))
        return cursor.fetchall()
    except Exception as error:
        print("Medicine search error:", error)
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()

def get_categories():
    connection = connect_db()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT category_id, category_name
            FROM categories
            ORDER BY category_name;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Category retrieval error:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()
def add_category(category_name):

    connection = connect_db()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO categories (category_name)
            VALUES (%s);
        """, (category_name,))

        connection.commit()

        return True

    except Exception as error:
        print("Category insertion error:", error)
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_suppliers():
    connection = connect_db()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT supplier_id, supplier_name
            FROM suppliers
            ORDER BY supplier_name;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Supplier retrieval error:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()

def add_supplier(supplier_name):

    connection = connect_db()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO suppliers (supplier_name)
            VALUES (%s);
        """, (supplier_name,))

        connection.commit()
        return True

    except Exception as error:
        print("Supplier insertion error:", error)
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
def add_medicine(name, category_id, supplier_id,
                 batch_number, price, quantity,
                 reorder_level, expiry_date):

    connection = connect_db()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO medicines (
                medicine_name,
                category_id,
                supplier_id,
                batch_number,
                unit_price,
                quantity_in_stock,
                reorder_level,
                expiry_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
        """, (
            name,
            category_id,
            supplier_id,
            batch_number,
            price,
            quantity,
            reorder_level,
            expiry_date
        ))

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Medicine insertion error:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
def update_medicine(medicine_id, name, category_id, supplier_id,
                    batch_number, price, quantity,
                    reorder_level, expiry_date):

    connection = connect_db()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE medicines
            SET
                medicine_name = %s,
                category_id = %s,
                supplier_id = %s,
                batch_number = %s,
                unit_price = %s,
                quantity_in_stock = %s,
                reorder_level = %s,
                expiry_date = %s
            WHERE medicine_id = %s;
        """, (
            name,
            category_id,
            supplier_id,
            batch_number,
            price,
            quantity,
            reorder_level,
            expiry_date,
            medicine_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Medicine update error:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
def delete_medicine(medicine_id):
    """Deactivate a medicine while preserving historical transaction records."""
    connection = connect_db()

    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE medicines
            SET is_active = FALSE
            WHERE medicine_id = %s
              AND COALESCE(is_active, TRUE) = TRUE;
        """, (medicine_id,))

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        connection.commit()
        return True
    except Exception as error:
        print("Medicine deactivation error:", error)
        connection.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        connection.close()

def get_medicine_by_id(medicine_id):
    connection = connect_db()

    if connection is None:
        return None

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                medicine_id, medicine_name, category_id, supplier_id,
                batch_number, unit_price, quantity_in_stock,
                reorder_level, expiry_date
            FROM medicines
            WHERE medicine_id = %s
              AND COALESCE(is_active, TRUE) = TRUE;
        """, (medicine_id,))
        return cursor.fetchone()
    except Exception as error:
        print("Medicine retrieval error:", error)
        return None
    finally:
        if cursor:
            cursor.close()
        connection.close()

def delete_supplier(supplier_id):

    connection = connect_db()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM suppliers
            WHERE supplier_id = %s;
        """, (supplier_id,))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Supplier deletion error:", error)
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
def get_customers():
    connection = connect_db()
    if connection is None:
        return []
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT customer_id, full_name, phone_number, email, address,
                   gender, date_of_birth, registration_date
            FROM customers
            WHERE COALESCE(is_active, TRUE) = TRUE
            ORDER BY full_name;
        """)
        return cursor.fetchall()
    except Exception as error:
        print("Customer retrieval error:", error)
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()


def add_customer(full_name, phone_number=None, email=None, address=None,
                 gender=None, date_of_birth=None):
    connection = connect_db()
    if connection is None:
        return False
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO customers
                (full_name, phone_number, email, address, gender, date_of_birth)
            VALUES (%s, %s, %s, %s, %s, %s);
        """, (full_name, phone_number, email, address, gender, date_of_birth))
        connection.commit()
        return True
    except Exception as error:
        print("Customer insertion error:", error)
        connection.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_employees(search_text=""):
    connection = connect_db()
    if connection is None:
        return []
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT employee_id, full_name, phone_number, email, address,
                   job_title, hire_date, salary, emergency_contact
            FROM employees
            WHERE COALESCE(is_active, TRUE) = TRUE
              AND (
                    %s = ''
                    OR full_name ILIKE %s
                    OR COALESCE(phone_number, '') ILIKE %s
                    OR COALESCE(email, '') ILIKE %s
                    OR COALESCE(job_title, '') ILIKE %s
                    OR COALESCE(emergency_contact, '') ILIKE %s
                  )
            ORDER BY employee_id;
        """, (search_text, f"%{search_text}%", f"%{search_text}%",
              f"%{search_text}%", f"%{search_text}%", f"%{search_text}%"))
        return cursor.fetchall()
    except Exception as error:
        print("Employee retrieval error:", error)
        return []
    finally:
        if cursor:
            cursor.close()
        connection.close()


def add_employee(full_name, phone_number=None, email=None, address=None,
                 job_title=None, hire_date=None, salary=0,
                 emergency_contact=None):
    connection = connect_db()
    if connection is None:
        return False
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO employees
                (full_name, phone_number, email, address, job_title,
                 hire_date, salary, emergency_contact)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
        """, (full_name, phone_number, email, address, job_title,
              hire_date, salary, emergency_contact))
        connection.commit()
        return True
    except Exception as error:
        print("Employee insertion error:", error)
        connection.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        connection.close()


def update_employee(employee_id, full_name, phone_number=None, email=None,
                    address=None, job_title=None, hire_date=None, salary=0,
                    emergency_contact=None):
    connection = connect_db()
    if connection is None:
        return False
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE employees
            SET full_name = %s,
                phone_number = %s,
                email = %s,
                address = %s,
                job_title = %s,
                hire_date = %s,
                salary = %s,
                emergency_contact = %s
            WHERE employee_id = %s;
        """, (full_name, phone_number, email, address, job_title,
              hire_date, salary, emergency_contact, employee_id))
        if cursor.rowcount == 0:
            connection.rollback()
            return False
        connection.commit()
        return True
    except Exception as error:
        print("Employee update error:", error)
        connection.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        connection.close()


def delete_employee(employee_id):
    connection = connect_db()
    if connection is None:
        return False
    cursor = None
    try:
        cursor = connection.cursor()
        # Preserve historical sales/purchases: deactivate instead of physically deleting.
        cursor.execute(
            "UPDATE employees SET is_active = FALSE WHERE employee_id = %s AND is_active = TRUE;",
            (employee_id,)
        )
        if cursor.rowcount == 0:
            connection.rollback()
            return False
        connection.commit()
        return True
    except Exception as error:
        print("Employee deactivation error:", error)
        connection.rollback()
        return False
    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_sales():
    connection = connect_db()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT sale_id, customer_id, employee_id,
                   sale_date, payment_method, status
            FROM sales
            ORDER BY sale_date DESC;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Sales retrieval error:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()
def get_purchases():
    connection = connect_db()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT purchase_id, supplier_id, employee_id,
                   purchase_date, invoice_number, status
            FROM purchases
            ORDER BY purchase_date DESC;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Purchases retrieval error:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()
def add_sale(customer_id, employee_id, payment_method, items):
    connection = connect_db()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO sales
                (customer_id, employee_id, sale_date,
                 payment_method, status)
            VALUES (%s, %s, CURRENT_DATE, %s, %s)
            RETURNING sale_id;
        """, (customer_id, employee_id, payment_method, "COMPLETED"))

        sale_id = cursor.fetchone()[0]

        for medicine_id, quantity in items:
            cursor.execute("""
                SELECT quantity_in_stock, unit_price
                FROM medicines
                WHERE medicine_id = %s
                  AND COALESCE(is_active, TRUE) = TRUE
                FOR UPDATE;
            """, (medicine_id,))

            medicine = cursor.fetchone()

            if medicine is None:
                raise Exception("Medicine not found.")

            stock, unit_price = medicine

            if quantity <= 0 or quantity > stock:
                raise Exception("Insufficient medicine stock.")

            line_total = quantity * unit_price

            cursor.execute("""
                INSERT INTO sale_items
                    (sale_id, medicine_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s);
            """, (sale_id, medicine_id, quantity,
                  unit_price,))

            cursor.execute("""
                UPDATE medicines
                SET quantity_in_stock = quantity_in_stock - %s
                WHERE medicine_id = %s;
            """, (quantity, medicine_id))

        connection.commit()
        return sale_id

    except Exception as error:
        print("Sale creation error:", error)
        connection.rollback()
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()
def get_dashboard_stats():
    """Return active medicine count, stock units, low-stock count and expired count."""
    connection = connect_db()

    if connection is None:
        return (0, 0, 0, 0)

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                (
                    SELECT COUNT(*)
                    FROM medicines
                    WHERE COALESCE(is_active, TRUE) = TRUE
                ),
                (
                    SELECT COALESCE(SUM(quantity_in_stock), 0)
                    FROM medicines
                    WHERE COALESCE(is_active, TRUE) = TRUE
                ),
                (
                    SELECT COUNT(*)
                    FROM medicines
                    WHERE COALESCE(is_active, TRUE) = TRUE
                      AND quantity_in_stock <= reorder_level
                ),
                (
                    SELECT COUNT(*)
                    FROM medicines
                    WHERE COALESCE(is_active, TRUE) = TRUE
                      AND expiry_date < CURRENT_DATE
                );
        """)
        return cursor.fetchone()
    except Exception as error:
        print("Dashboard statistics error:", error)
        return (0, 0, 0, 0)
    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_dashboard_reports():
    connection = connect_db()

    if connection is None:
        return (0, 0, 0, 0, 0)

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                (SELECT COUNT(*) FROM medicines),
                (SELECT COUNT(*) FROM customers),
                (SELECT COUNT(*) FROM suppliers),
                (SELECT COUNT(*) FROM employees),
                (SELECT COUNT(*) FROM sales);
        """)

        return cursor.fetchone()

    except Exception as error:
        print("Reports error:", error)
        return (0, 0, 0, 0, 0)

    finally:
        if cursor:
            cursor.close()
        connection.close()

def get_inactive_employees():
    connection = connect_db()

    if connection is None:
        return []

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT employee_id, full_name, phone_number,
                   email, address, job_title, hire_date,
                   salary, emergency_contact
            FROM employees
            WHERE is_active = FALSE
            ORDER BY full_name;
        """)
        return cursor.fetchall()

    except Exception as error:
        print("Inactive employee retrieval error:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


def activate_employee(employee_id):
    connection = connect_db()

    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE employees
            SET is_active = TRUE
            WHERE employee_id = %s;
        """, (employee_id,))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Employee activation error:", error)
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()

def deactivate_customer(customer_id):
    connection = connect_db()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE customers
            SET is_active = FALSE
            WHERE customer_id = %s;
        """, (customer_id,))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Customer deactivation error:", error)
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
def get_inactive_customers():
    connection = connect_db()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT customer_id, full_name
            FROM customers
            WHERE is_active = FALSE
            ORDER BY full_name;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Inactive customer retrieval error:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


def activate_customer(customer_id):
    connection = connect_db()

    if connection is None:
        return False

    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE customers
            SET is_active = TRUE
            WHERE customer_id = %s;
        """, (customer_id,))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Customer activation error:", error)
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
def delete_category(category_id):
    connection = connect_db()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM categories
            WHERE category_id = %s;
        """, (category_id,))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        print("Category deletion error:", error)
        connection.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()