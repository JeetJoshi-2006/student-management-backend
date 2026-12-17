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
    #print(rows) -->[(102, 'elon', 'React'), (101, 'Steve Jobs', 'AI')] --> list of tuples
    #we need list of dictionary as supported by json formatted
    #[{'id':102 , 'name':'elon','course':'react'},{}]

    result=[]
    for row in rows:
        result.append({
            'id':row[0],
            'name':row[1],
            'course':row[2]
        })

    cursor.close()
    return result

# get single student api
@app.get('/students/{id}')# id is variable, {} is convention in fastAPI as it is extracted from url it will be string
def fetchSingleStudent(id:int):#data validation of id input by fastAPI (check by giving string paramter in id) does not abruptly shutdown server it return an exception
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s',(id,))
        row = cursor.fetchone()#it will return tuple
        return {
             'id':row[0],
             'name':row[1],
             'course':row[2]
        }
