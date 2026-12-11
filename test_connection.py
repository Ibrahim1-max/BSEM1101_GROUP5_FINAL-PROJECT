from database.connection import connect_db

connection = connect_db()

if connection:
    print("PharmaCare is connected to PostgreSQL!")
    connection.close()
else:
    print("Connection unsuccessful.")