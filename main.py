from fastapi import FastAPI
import psycopg2

app = FastAPI()

connection =psycopg2.connect(
    host = 'localhost',
    port = '5432',
    database = 'postgres',
    user = 'postgres',
    password = 'jeet'
)

# Get all students
@app.get('/students')
def getAllStudents():
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students')
    rows = cursor.fetchall()
    print(rows)#[(102, 'elon', 'React'), (101, 'Steve Jobs', 'AI')] --> list of tuples
    #we need list of dictionary as supported by json formatted
    #[{'id':102 , 'name':'elon','course':'react'},{}]

    result=[]
    for row in rows:
        result.append({
            'id':row[0],
            'name':row[1],
            'course':row[2]
        })

    return result

