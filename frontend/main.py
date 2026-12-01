# backend/app/main.py — FastAPI Production Application
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import logging, os

from . import models, schemas, auth, ai_service
from .database import engine, get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("pantrywise")

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="PantryWise API", version="3.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "pantrywise-api"}

@app.post("/api/v1/auth/register", response_model=schemas.TokenOut)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user_in.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = models.User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=auth.hash_password(user_in.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"access_token": auth.create_access_token(user.id), "token_type": "bearer"}

@app.post("/api/v1/ai/chat")
async def ai_cooking_assistant(
    payload: schemas.AiChatRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    pantry = db.query(models.PantryItem).filter(models.PantryItem.user_id == current_user.id).all()
    reply = await ai_service.generate_chef_response(payload.message, pantry, current_user.preferences)
    return {"reply": reply}

@app.post("/api/v1/ai/generate-recipe", response_model=schemas.RecipeOut)
async def ai_generate_recipe(
    payload: schemas.AiRecipeRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db),
):
    recipe_data = await ai_service.synthesize_validated_recipe(payload, current_user.preferences)
    recipe = models.SavedRecipe(user_id=current_user.id, **recipe_data.dict())
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe