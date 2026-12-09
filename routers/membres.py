from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from database import MEMBRES, nouvel_id
from dependencies import get_membre, get_pagination, verifier_cle_admin
from schemas.commun import Pagination
from schemas.membre import Membre, MembreCreate

# L'inscription est publique. La consultation est réservée à l'admin.
router_public = APIRouter(prefix="/membres", tags=["membres"])
router_admin = APIRouter(
    prefix="/membres",
    tags=["membres"],
    dependencies=[Depends(verifier_cle_admin)],
)


@router_admin.get("", response_model=list[Membre])
def lister_membres(page: Annotated[Pagination, Depends(get_pagination)]):
    return MEMBRES[page.skip : page.skip + page.limit]


@router_admin.get("/{idMembre}", response_model=Membre)
def lire_membre(membre: Annotated[dict, Depends(get_membre)]):
    return membre


@router_public.post("", response_model=Membre)
def inscrire_membre(donnees: Annotated[MembreCreate, Query()]):
    for membre in MEMBRES:
        if membre["email"] == donnees.email:
            raise HTTPException(status_code=409, detail="Email déjà utilisé")
    membre = {
        "id": nouvel_id("M", len(MEMBRES)),
        "nom": donnees.nom,
        "prenom": donnees.prenom,
        "email": donnees.email,
        "type": donnees.type.value,
        "penalite": 0.0,
    }
    MEMBRES.append(membre)
    return membre
