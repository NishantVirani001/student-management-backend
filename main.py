# Here fastapi is a librery ans FastAPI is class in this Librery
from fastapi import FastAPI , HTTPException 
import psycopg2
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()

# Here app is the object and FastAPI is the class
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Here we create a object for the connect to the database
# connection = psycopg2.connect(
#     host = 'localhost',
#     port = '5432', # it's a postgresql port number
#     database = 'postgres',
#     user = 'postgres',
#     password = 'Nishant@001'
# )

# It's a connect to NEON Online Database and here use to like to connect
connection = psycopg2.connect(os.getenv('DATABASE_URL')) 

# This class use for the data validation it's not a normal class
class Student(BaseModel):
    id: int = None # None it's a defult value of variable
    name: str = None
    course: str = None

'''
Here @ is a Decoretor
When the client send the requite which methos he wont to run 
methods get
@app.get('/users')
def get_users():
    return { 'message' : 'Welcome'}
'''

# Here we take student data in database using creating a API

#Get all student data
@app.get('/students')
def get_all_student():
    # cursor is the method and .cursor is the veriable name 
    # and methos to execute the qurey
    cursor = connection.cursor() 
    cursor.execute('SELECT * FROM students')
    rows = cursor.fetchall()
    # print(rows) # output = [(102,'Elon','React'),(101,'Steve Jobs','AI')]

    # Here data covert into json formet 
    # like : [{'id':101,'name':'Elon','course' : 'React'}]
    result = []
    for row in rows: # row --> (102,'Elon','React')
        # Here we take a value from the database using append keyword
        result.append({
            'id' : row[0],  # row[0] = 102
            'name' : row[1], # row[1] = 'Elon'
            'course' : row[2] # row[2] = 'React'
        })
    cursor.close() # we close cursor because we create a second cursor for the second API
    return result

# create a new API Endpoint
# because we find the specific strudent data using id 
# and get a single student data
@app.get('/students/{id}') # Here {id} is a veriable 

# Here (id: int) = it's a "Pydantic librery"
#Here (id: int) Also work on data Validetion
def get_single_student(id: int): # Here (id: int) its convert id into integer
    # Here we use to Try and except because some time user put invalid and not id Exits in student data that time this try run
    try :
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s', (id,)) # Here (id, ) is a tuple
        row = cursor.fetchone() # it's fetch only single row
        cursor.close()
        return  {
            'id' : row[0],
            'name' : row[1],
            'course' : row[2]
        }
    except:
        cursor.close()
        # here we use "raise" because we create our exception
        # And "raise" show like (detail='ID NOT FOUND')
        # Here we also use "return" show all data like (status_code=404,detail='ID NOT FOUND')
        raise HTTPException(status_code=404,detail='ID NOT FOUND')

# Here we put data in database and this data put in database
#Create a student record 
#We use POST : because we put in database
    #-STEP : 1 we write query in postman

@app.post('/students')
# Here (student: Student) It's convert into Directory
# Here student is object of class Student
def create_student_record(student: Student):
    # Here we use try becuase when user put id to add and that is is already Exist in database that time this run
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students VALUES (%s,%s,%s)',(student.id,student.name,student.course))
        #Here we use "commit()" because we change in database
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200,detail='student Record Successfully Created!')
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        return HTTPException(status_code=400,detail='ID Already Exists')


# Here we change the row data in database
# Here Update Student record
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    try:
        # When we put id but that id is not in database that time UPDATE not tall this id valid and error 
        # UPDATE just ignore
        cursor = connection.cursor()
        cursor.execute('UPDATE students SET id=%s, name=%s, course=%s WHERE id=%s',(student.id,student.name,student.course, id)) # (, id) is path peremeter like which id is change 
        if(cursor.rowcount == 0):
                cursor.close()
                raise HTTPException(status_code=404,detail='ID dose not Exists')
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200,detail='student Record Update Successfully!')
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400,detail=' New ID is Already Exists')

                        
# Partial Update using PATCH Method
# only update column value not whole row data
@app.patch('/students/{id}')
def partial_upadate(id: int,student: Student):
    cursor = connection.cursor()
    if(student.id != None):
        cursor.execute('UPDATE students SET id=%s WHERE id=%s',(student.id, id))
    if(student.name != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s',(student.name, id))
    if(student.course != None):
        cursor.execute('UPDATE students SET course=%s WHERE id=%s',(student.course, id))
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404,detail='ID dose not Exists')
    connection.commit()
    cursor.close() 
    raise HTTPException(status_code=200,detail='student Record Partialy Update Successfully!')

#Use DELETE Method
@app.delete('/students/{id}')
def delete_student_record(id: int):
    cursor = connection.cursor()
    cursor.execute('DELETE FROM students WHERE id=%s',(id,))
    connection.commit()
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404, detail='Invalid Id')
    cursor.close()
    raise HTTPException(status_code=200, detail='student Record Delete Successfully!')
