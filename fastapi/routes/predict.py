from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from db import get_session
from models.schemas import PredictionOut, PredictRequest
from models.tables import Prediction, User
from security.auth import get_current_user

router = APIRouter(tags=["Predictions"])

KEYWORDS = [
    ("Technical issue", 0.90, ["error", "crash", "bug", "connect", "bluetooth", "firmware", "erro", "falha"]),
    ("Billing inquiry", 0.90, ["invoice", "charge", "payment", "billing", "fatura", "cobrança"]),
    ("Cancellation request", 0.90, ["cancel", "terminate", "close my account", "encerrar"]),
    ("Refund request", 0.90, ["refund", "return", "money back", "reembolso", "estorno"]),
    ("Product inquiry", 0.85, ["compatib", "battery", "warranty", "specification", "dúvida"]),
]


def classify(text: str) -> tuple[str, float]:
    # Classificador provisório por palavras-chave; o modelo de verdade vem nos próximos TPs.
    low = text.lower()
    for intent, conf, words in KEYWORDS:
        if any(w in low for w in words):
            return intent, conf
    return "Technical issue", 0.50


@router.post("/predict", response_model=PredictionOut, status_code=status.HTTP_201_CREATED)
def create_prediction(
    body: PredictRequest, user: User = Depends(get_current_user), session: Session = Depends(get_session)
):
    intent, conf = classify(body.text)
    pred = Prediction(owner_id=user.id, text=body.text, predicted_intent=intent, confidence=conf)
    session.add(pred)
    session.commit()
    session.refresh(pred)
    return pred


@router.get("/predictions", response_model=list[PredictionOut])
def list_predictions(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    return session.exec(select(Prediction).where(Prediction.owner_id == user.id)).all()


@router.get("/predictions/{prediction_id}", response_model=PredictionOut)
def get_prediction(
    prediction_id: int, user: User = Depends(get_current_user), session: Session = Depends(get_session)
):
    pred = session.get(Prediction, prediction_id)
    # 404 tanto para "não existe" quanto para "é de outro usuário",
    # assim não dá para descobrir quais IDs existem.
    if pred is None or pred.owner_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Predição não encontrada")
    return pred
