import json
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated

app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="The unique identifier for the patient Ex: P001")]
    name: Annotated[str, Field(...,description="The name of the patient Ex: John Doe")]
    city: str
    age: Annotated[int, Field(..., description="The age of the patient Ex: 30")]
    gender: Annotated[str, Field(..., description="The gender of the patient Ex: Male")]
    height: Annotated[float, Field(..., description="The height of the patient in meters Ex: 1.75")]
    weight: Annotated[float, Field(..., description="The weight of the patient in kilograms Ex: 70")]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight/self.height**2, 2)
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 24.9:
            return "Healthy"
        elif 25 <= self.bmi < 29.9:
            return "Overweight"
        else:
            return "Obese"
        
def save_data(data: dict):
    with open('patients.json', 'w') as f:
        json.dump(data, f, indent=2)

def load_data() -> dict:
    if not os.path.exists("patients.json"):
        return {}
    with open('patients.json') as f:
        return json.load(f)

@app.get("/")
def hello():
    return {"message":"welcome to patient management system"}

@app.get('/about')
def about():
    return {"message":"This is the about section"}

@app.get("/view")
def view_patients():
    data = load_data()
    return data

@app.post("/test")
def test_post():
    return {"message": "POST route working"}

@app.post("/create")
def create_patient(patient: Patient):
    data = load_data()
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")
    data[patient.id] = patient.model_dump(exclude=['id'])
    save_data(data)
    return JSONResponse(status_code=201, content={'message': 'patient created successfully'})

@app.get("/sort")
def sort_patients():
    data=load_data()
    sorted_data=dict(sorted(data.items(),key=lambda item:item[0]))
    return sorted_data