from fastapi import FastAPI # Here fastapi is a librery ans FastAPI is class in this Librery
import psycopg2

# Here app is the object and FastAPI is the class
app = FastAPI()

# Here we create a object for the connect to the database
connection = psycopg2.connect(
    host = 'localhost',
    port = '5432', # it's a postgresql port number
    database = 'postgres',
    user = 'postgres',
    password = 'Nishant@001'
)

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

def get_single_student(id: int): # Here (id: int) its convert id into integer
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students WHERE id=%s', (id,)) # Here (id, ) is a tuple
    row = cursor.fetchone() # it's fetch only single row
    return  {
        'id' : row[0],
        'name' : row[1],
        'course' : row[2]
    }