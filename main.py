from fastapi import FastAPI , HTTPException
import psycopg2 #used to connect postgres with fastAPI
from pydantic import BaseModel #pydantic used for data validation
from dotenv import load_dotenv
import os
load_dotenv()

# Import CORS middleware
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()

# Add CORS middleware to FastAPI
app.add_middleware(
    CORSMiddleware,

    # Allow requests only from these frontend origins
    allow_origins= ["*"],

    # Allow cookies and authentication credentials
    allow_credentials=False,

    # Allow all HTTP methods (GET, POST, PUT, PATCH, DELETE, etc.)
    allow_methods=["*"],

    # Allow all request headers (Authorization, Content-Type, etc.)
    allow_headers=["*"]
)

# Home route
@app.get("/")
def home():
    return {"message": "FastAPI server is running"}

# LOCALDATABASE CONNECTION 
# connection =psycopg2.connect(
#     host = 'localhost',
#     port = '5432',
#     database = 'postgres',
#     user = 'postgres',
#     password = 'jeet'
# )

# Connect Remote NeonDB
connection =psycopg2.connect(os.getenv('DATABASE_URL'))


class Student(BaseModel):
    id : int = None #used to handle missing parameter during patch request it sets 'id' by default to None 
    name: str = None
    course: str = None


# Get all students
@app.get('/students')
def getAllStudents():
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students ORDER BY id ASC')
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
def fetchSingleStudent(id:int): #data validation of id input by fastAPI (check by giving string paramter in id) does not abruptly shutdown server it return an exception
    try: 
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s',(id,))
        row = cursor.fetchone()#it will return tuple

        cursor.close()
        return {
             'id':row[0],
             'name':row[1],
             'course':row[2]
        }
    except:
        raise HTTPException(status_code=404,detail='ID not found')

#Create student record
@app.post('/students')
def createStudentRecord(student : Student):#body content will automatically passed into the function as its parameter here 'student' and we will convert it to object of class "Student"
#dict cannot be directly used for validation convert it to "Student" class inherited from baseModel
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students VALUES(%s,%s,%s)',(student.id,student.name,student.course))
        connection.commit()

        cursor.close()
        raise HTTPException(status_code=200,detail='Student record successfully created')
    except psycopg2.IntegrityError:
        connection.rollback()#if partially commited rollback
        cursor.close()

        raise HTTPException(status_code=400,detail='Student id already exists')

#Update Student Record
@app.put('/students/{id}')
def updateStudentRecord(id:int,student:Student):#path parameter i.e. id should be written first 
   try:
        cursor=connection.cursor()
        cursor.execute('UPDATE students SET id=%s,name=%s,course =%s WHERE id=%s',(student.id,student.name,student.course,id))
        #by default UPDATE ignores missing IDs
        if(cursor.rowcount==0): #cursor.rowcount returns the number of affected rows , if it is 0 that means no changes were made in UPDATE
            cursor.close()
            raise HTTPException(status_code=400,detail='ID does not exist')
        connection.commit()
        cursor.close()

        raise HTTPException(status_code=200,detail='Record updated successfully')
   except psycopg2.IntegrityError:
        raise HTTPException(status_code=400,detail='New ID already exists')

#Partial update
@app.patch('/students/{id}')
def partialUpdate(id:int,student:Student):
    cursor = connection.cursor()
    if(student.name != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s',(student.name,id))
    if(student.id != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s',(student.id,id))
    if(student.course != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s',(student.course,id))
    if(cursor.rowcount==0): #cursor.rowcount returns the number of affected rows , if it is 0 that means no changes were made in UPDATE
                cursor.close()
                raise HTTPException(status_code=400,detail='ID does not exist')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200, detail='Record partially updated')

@app.delete('/students/{id}')
def deleteRecord(id: int):
    cursor = connection.cursor()

    cursor.execute(
        'DELETE FROM students WHERE id=%s',
        (id,)
    )
    #DELETE by default does not handle missing ID exception we need to handle it explicitly
    if cursor.rowcount == 0:
        cursor.close()
        raise HTTPException(
            status_code=404,
            detail='ID does not exist'
        )

    connection.commit()
    cursor.close()

    raise HTTPException(status_code=200,detail='Record successfully deleted')