from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split

HERE = Path(__file__).parent  # the ml folder
FEATURES = ["Hours_Studied", "Attendance", "Previous_Scores", "Tutoring_Sessions"]
TARGET = "Exam_Score"

# 1. Load the data and keep only the columns we need
df = pd.read_csv(HERE / "StudentPerformanceFactors.csv")
df = df.dropna(subset=FEATURES + [TARGET])
X = df[FEATURES]
y = df[TARGET]
print("Students:", len(df))

# 2. Hold back 20% of students to test the model on later
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3. Train: the model learns how each input affects the exam score
model = LinearRegression()
model.fit(X_train, y_train)

# 4. Test on the students the model has never seen
predictions = model.predict(X_test)
print("Average error:", round(mean_absolute_error(y_test, predictions), 2), "marks")
print("R2 score:", round(r2_score(y_test, predictions), 2))

# 5. Save the trained model so FastAPI can load it in Phase 3
joblib.dump(model, HERE / "model.joblib")
print("Model saved to ml/model.joblib")