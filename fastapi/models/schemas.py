from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=3, max_length=2000, description="Texto do ticket")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserPublic(BaseModel):
    id: int
    username: str
    email: str


class PredictionOut(BaseModel):
    id: int
    owner_id: int
    text: str
    predicted_intent: str
    confidence: float
    created_at: datetime
