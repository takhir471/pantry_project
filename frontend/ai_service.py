# backend/app/ai_service.py — Secure Server-Side LLM Integration
import os, json
import httpx
from fastapi import HTTPException
from .schemas import RecipeOut

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

async def generate_chef_response(message: str, pantry_items: list, preferences: dict) -> str:
    if not LLM_API_KEY:
        raise HTTPException(status_code=503, detail="LLM_API_KEY not configured on server")
    pantry_summary = [f"{i.name} ({i.quantity} {i.unit}, exp {i.expiration_date})" for i in pantry_items]
    system_prompt = (
        "You are PantryWise AI Sous-Chef. Strictly exclude user allergies: "
        f"{preferences.get('allergies', [])}. Prioritize expiring ingredients: {pantry_summary}."
    )
    async with httpx.AsyncClient(timeout=20.0) as client:
        res = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": LLM_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message},
                ],
                "temperature": 0.4,
            },
        )
        res.raise_for_status()
        return res.json()["choices"][0]["message"]["content"]