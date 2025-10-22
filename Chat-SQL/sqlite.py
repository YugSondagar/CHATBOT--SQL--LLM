import sqlite3

##Connect to Sqlite
connection = sqlite3.connect('student.db')

cursor = connection.cursor()

table_info = """
create table Student(NAME VARHCAR(25),CLASS VARCHAR(25),
SECTION VARCHAR(25),MARKS INT)
"""

cursor.execute(table_info)

##Insert some records
cursor.execute('''Insert Into STUDENT values('Yug','Machine Learning','A',90)''')
cursor.execute('''Insert Into STUDENT values('John','Data Science','B',80)''')
cursor.execute('''Insert Into STUDENT values('Batman','Machine Learning','A',100)''')
cursor.execute('''Insert Into STUDENT values('Bruce','DevOps','C',85)''')

##Display all the records
print("The inserted records are ")
data = cursor.execute('''SELECT * from STUDENT''')

for row in data:
    print(row)

connection.commit()
connection.close()