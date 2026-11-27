import mysql.connector

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Kruthika@19",
        database="quiz_db"
    )

    print("MySQL Connected Successfully!")
    connection.close()

except mysql.connector.Error as error:
    print("Error:", error)