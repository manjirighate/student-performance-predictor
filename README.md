# Student Performance Predictor

A small full-stack app that predicts a student's exam score from four details:
hours studied per week, attendance, previous exam score and tutoring sessions.

![The app showing a predicted score, a Pass stamp and the history table](screenshots/app.png)

## How it works

1. The React website (frontend) collects the four details in a form.
2. It sends them to the FastAPI server (backend).
3. The server asks a scikit-learn Linear Regression model for the predicted score.
4. The prediction is saved in a PostgreSQL database and sent back to the website.
5. The website shows the score, Pass or Fail, and a history of earlier predictions.

## Tech stack

- Frontend: React (Vite)
- Backend: FastAPI (Python)
- Machine learning: scikit-learn, pandas
- Database: PostgreSQL with SQLAlchemy

## Model

- Dataset: Student Performance Factors (Kaggle), 6,607 students
- Inputs: Hours_Studied, Attendance, Previous_Scores, Tutoring_Sessions
- Output: Exam_Score
- Results on unseen test data: average error 1.27 marks, R2 score 0.64
- Pass mark used by the app: 65

## How to run it

PostgreSQL must be running, with a database called student_db.

Terminal tab 1, the API:

    cd ~/student-predictor
    source .venv/bin/activate
    cd backend
    uvicorn main:app --reload

Terminal tab 2, the website:

    cd ~/student-predictor/frontend
    npm run dev

Then open http://localhost:5173 in a browser.
The API test page is at http://127.0.0.1:8000/docs.

To stop either one, click its Terminal tab and press Control+C.

## First-time setup on a new computer

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    createdb student_db
    cd frontend
    npm install

## Project structure

- ml: training script, dataset and the saved model
- backend: FastAPI app and database table
- frontend: React website