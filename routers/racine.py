from fastapi import APIRouter

from schemas.commun import Accueil

router = APIRouter(tags=["apiTest"])


@router.get("/", response_model=Accueil)
def racine():
    return {"message": "API Fonctionne bien!", "service": "api-biblio"}
