from uuid import uuid4
import markdown
from fastapi import FastAPI
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles


# Don't mind this 
# for some reason when I add endpoint the --reload is not working properly and I have to turn it off and back on 
app = FastAPI(
    title="MultiPurposeApi",
    description="A simple API with multiple endpoints for demonstration purposes.",
    version="1.0.0"
)

# by default you can only call the API from the same domain, this allows you to call it from anywhere (because I am leaving '*' but you can customize it to only allow certain domains)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# BaseModel is a class from pydantic that allows you to create data models for your API. You can use it to define the structure of the data that your API expects and returns. For example, if you want to create an endpoint that accepts a JSON body with a name and age, you can create a Person model like this:

class Car(BaseModel):
    id: int
    name: str


# I will try to make a simple endpoint that returns all cars and car by id
carsList = [
    Car(id=1, name="Toyota"),
    Car(id=2, name="Honda"),
    Car(id=3, name="Ford")
]

@app.get("/cars", tags=["Fetching"])
def cars():
    """"Endpoint to get all cars."""
    return carsList

@app.get("/carsfind", tags=["Fetching"])
def get_car(name: str = None, id: int = None):
    """"Endpoint to get a car by id or name."""
    if name:
        for car in carsList:
            if car.name == name:
                return car
        return {"error": "No car with that name"}
    if id:
        for car in carsList:
            if car.id == id:
                return car
        return {"error": "No car with that id"}
    return {"error": "Please provide a name or id"}

@app.get("/hello", tags=["BasicStuff"])
def hello():    
    return {"message": "Hello, RaspAPI!"}

@app.get("/", tags=["Documents"])
def main_point():
    return RedirectResponse(url="/docs")

@app.get("/double", tags=["BasicStuff"])
def double(x: int): # /double?x=5
    print(x) # I can see the value of x in the console -> if someone calls anything I can see it
    return {"result": x * 2}
    
@app.get("/greeting", tags=["BasicStuff"])
def greeting(name: str): # /greeting?name=Tom
    """Endpoint to greet a person by name. Expects a name as a query parameter."""
    return {"message" : "hello, " + name}

@app.get("/greet/{name}", tags=["BasicStuff"])
def greet(name: str): # /greet/Tom
    """Endpoint to greet a person by name. Expects a name as a path parameter."""
    return {"message" : "hello, " + name}

class Person(BaseModel):
    name: str
    age: int

@app.post("/person", tags=["Posting"])
def create_person(person: Person):
    """Endpoint to create a person. Expects a JSON body with name and age."""
    return {"message": f"Created person {person.name} who is {person.age} years old."}

@app.post("/addCar", tags=["Posting"])
def add_car(car: Car):
    """Endpoint to add a car. Expects a JSON body with id and name."""
    carsList.append(car)
    return {"message": f"Added car {car.name} with id {car.id}."}


# SERIOUS STUFF (not really serious lol)
@app.get("/pomodoro/{duration}", tags=["Utilities"])
def pomodoro(duration: int):
    """Endpoint to start a pomodoro timer. Expects a duration in minutes. Returns a html page with a countdown timer."""
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Document</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                font-family: 'Franklin Gothic Medium', 'Arial Narrow', Arial, sans-serif;
                font-size: 3rem;
            }}
            body {{
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
            }}
        </style>
    </head>
    <body>
        <h1 id="timer">
            time
        </h1>
        <script>
            const timerEle = document.getElementById("timer");

            let input = {duration * 60}; // in minutes
            let seconds =0;
            let minutes = 0;
            let hours = 0;
            function updateDigits(){{
                seconds = input % 60;
                minutes = Math.floor(input / 60) % 60;
                hours = Math.floor(input / 3600);
                timerEle.textContent = `${{hours}}:${{minutes}}:${{seconds}}`;
            }}

            updateDigits();
            setInterval(() => {{
                if (input > 0) {{
                    input--;
                    updateDigits();
                }} else {{
                    timerEle.textContent = "Time's up!";
                }}
            }}, 1000);
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=200)

@app.get("/music", tags=["Utilities"])
def music():
    """Endpoint to play music."""
    app.mount("/static", StaticFiles(directory="static"), name="static")
    html_content = """
    <!DOCTYPE html>
    <html>
    //  <body style="display: flex; justify-content: center; align-items: center; height: 100vh;">
    //     <audio controls autoplay>
    //         <source src="/static/JustDoIt.mp3" type="audio/mpeg">
    //         Your browser does not support the audio element.
    //     </audio>
    //  </body>
    <body>
    <h1>It won't work because uploading the music directly would make the file too big</h1>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=200)

@app.get("/uuid", tags=["Utilities"])
def get_uuid():
    """Endpoint to generate a UUID."""
    return {"uuid": str(uuid4())}

@app.get("/roman", tags=["Utilities"])
def roman(x: int):
    """Endpoint to convert an integer to a Roman numeral. Expects an integer as a query parameter."""
    if x < 1 or x > 3999:
        return {"error": "Input must be between 1 and 3999"}
    val = [
        1000, 900, 500, 400,
        100, 90, 50, 40,
        10, 9, 5, 4,
        1
    ]
    syms = [
        "M", "CM", "D", "CD",
        "C", "XC", "L", "XL",
        "X", "IX", "V", "IV",
        "I"
    ]
    roman_num = ''
    i = 0
    while x > 0:
        for _ in range(x // val[i]):
            roman_num += syms[i]
            x -= val[i]
        i += 1
    return {"roman": roman_num}

class TextInput(BaseModel):
    text: str
@app.post("/reverse", tags=["Utilities"])
def reverse_string(body: TextInput):
    return {"reversed": body.text[::-1]}

@app.get("/readme", tags=["Documents"])
def readme():
    """Endpoint to read the README file and return its contents as a string."""
    with open("README.md", "r") as f:
        content = f.read()
    html = markdown.markdown(content)
    return HTMLResponse(content=html, status_code=200)

uvicorn.run(app)