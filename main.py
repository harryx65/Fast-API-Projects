from fastapi import FastAPI, HTTPException, Path
import json
from pydantic import BaseModel, Field, computed_field
from typing import List, Annotated, Literal
from fastapi.responses import JSONResponse

app = FastAPI()


class Patient(BaseModel):
    id: Annotated[str,
                  Field(..., description="Id of Patient", examples=["P005"])]
    name: Annotated[str, Field(..., description="Name of Paient", examples=[
                               "Mubeen"])]
    city: Annotated[str, Field(..., description="city of Patient")]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age of Pateint")]
    gender: Annotated[Literal['male', 'female', 'other'],
                      Field(..., description="gende of Patient")]
    height: Annotated[float,
                      Field(..., gt=0, description="Height of Patient in meters")]
    weight: Annotated[float, Field(..., gt=0,
                                   description="Weight of the Patient in Kgs")]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height**2), 2)
        return bmi

    @computed_field
    @property
    def verdict(self) -> float:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Normal"
        else:
            return "Obese"


def data_load():
    with open("patients.json", "r") as f:
        data = json.load(f)

    return data


def save_data(data):
    with open("patients.json", 'w') as f:
        json.dump(data, f)


@app.get("/")
def hello():
    return {"message": "Hello Haris"}


@app.get("/about")
def about():
    return {"message": "Software Engineer"}


@app.get("/view")
def view():
    data = data_load()

    return data


@app.get("/patient/{patient_id}")
def patient_record(patient_id: str = Path(..., description="Id of patient", example="P001")):
    data = data_load()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="patient not found")


@app.get("/sort")
def sort(sort_by: str, order: str):
    data = data_load()
    valid_fields = ['height', 'weight', 'bmi']
    valid_oder = ['asc', 'desc']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail="Invalid Fiedls")

    if order not in valid_oder:
        raise HTTPException(status_code=400, detail="invalid order")

    sort_order = True if order == "desc" else False

    sorted_data = sorted(
        data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data


@app.post('/create')
def create_pateint(patient: Patient):
    data = data_load()

    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient already exist")

    data[patient.id] = patient.model_dump(exclude=['id'])

    save_data(data)

    return JSONResponse(status_code=201, content={'message': 'Patient created successfully'})
