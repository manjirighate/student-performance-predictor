from datetime import datetime

from sqlalchemy import create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

# Where the database lives: Postgres on this Mac, database "student_db"
DATABASE_URL = "postgresql+psycopg://localhost/student_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


# One row in the "predictions" table = one prediction made
class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(primary_key=True)
    hours_studied: Mapped[float]
    attendance: Mapped[float]
    previous_scores: Mapped[float]
    tutoring_sessions: Mapped[int]
    predicted_score: Mapped[float]
    result: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


# Create the table if it doesn't exist yet
Base.metadata.create_all(engine)