import time
import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
import mlflow
from typing import List

from . import models, schemas, auth, database, rag_engine
from .database import engine, get_db

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="IT Support RAG Assistant")

# Initialize RAG Engine
rag = rag_engine.RAGEngine(persist_directory="data/chroma_db")

# MLflow Configuration
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
mlflow.set_experiment("IT_Support_RAG")

@app.get("/health", response_model=schemas.HealthResponse)
def health():
    return {"status": "healthy", "version": "1.0.0"}

@app.post("/auth/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/query", response_model=schemas.Query)
def ask_question(
    query_in: schemas.QueryCreate, 
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    start_time = time.time()
    
    # MLflow Tracking
    with mlflow.start_run():
        response = rag.query(query_in.question)
        latency_ms = (time.time() - start_time) * 1000
        
        # Log to MLflow
        mlflow.log_param("question", query_in.question)
        mlflow.log_metric("latency_ms", latency_ms)
        mlflow.log_text(response["answer"], "answer.txt")
        # In a real scenario, you'd log more details like chunks, similarity scores, etc.
        
        # Save to DB
        db_query = models.Query(
            user_id=current_user.id,
            question=query_in.question,
            answer=response["answer"],
            latency_ms=latency_ms
        )
        db.add(db_query)
        db.commit()
        db.refresh(db_query)
        
        return db_query

@app.get("/history", response_model=List[schemas.Query])
def get_history(
    db: Session = Depends(get_db), 
    current_user: models.User = Depends(auth.get_current_user)
):
    queries = db.query(models.Query).filter(models.Query.user_id == current_user.id).all()
    return queries

# Optional: Endpoint to create a user (for initial setup)
@app.post("/auth/register", response_model=schemas.User)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user_in.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_user = models.User(
        email=user_in.email,
        hashed_password=auth.get_password_hash(user_in.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
