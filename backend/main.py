from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select

from database import Prediction, SessionLocal

# Load the trained model once, when the server starts
MODEL_PATH = Path(__file__).parent.parent / "ml" / "model.joblib"
model = joblib.load(MODEL_PATH)

PASS_MARK = 65

app = FastAPI(title="Student Performance Predictor")

# Allow the React website (port 5173) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# The details the API accepts, with sensible limits for each
class StudentInput(BaseModel):
    hours_studied: float = Field(ge=0, le=100)
    attendance: float = Field(ge=0, le=100)
    previous_scores: float = Field(ge=0, le=100)
    tutoring_sessions: int = Field(ge=0, le=30)


@app.get("/")
def home():
    return {"message": "Student Performance Predictor API is running"}


@app.post("/predict")
def predict(student: StudentInput):
    # Put the details into the same table shape the model was trained on
    row = pd.DataFrame([{
        "Hours_Studied": student.hours_studied,
        "Attendance": student.attendance,
        "Previous_Scores": student.previous_scores,
        "Tutoring_Sessions": student.tutoring_sessions,
    }])
    score = float(model.predict(row)[0])
    score = round(max(0, min(100, score)), 1)
    result = "Pass" if score >= PASS_MARK else "Fail"

    # Write this prediction into the database
    with SessionLocal() as db:
        db.add(Prediction(
            hours_studied=student.hours_studied,
            attendance=student.attendance,
            previous_scores=student.previous_scores,
            tutoring_sessions=student.tutoring_sessions,
            predicted_score=score,
            result=result,
        ))
        db.commit()

    return {"predicted_score": score, "result": result}


@app.get("/history")
def history():
    # Read the 20 most recent predictions, newest first
    with SessionLocal() as db:
        rows = db.scalars(select(Prediction).order_by(Prediction.id.desc()).limit(20)).all()
        return [
            {
                "id": r.id,
                "hours_studied": r.hours_studied,
                "attendance": r.attendance,
                "previous_scores": r.previous_scores,
                "tutoring_sessions": r.tutoring_sessions,
                "predicted_score": r.predicted_score,
                "result": r.result,
                "created_at": r.created_at,
            }
            for r in rows
        ]