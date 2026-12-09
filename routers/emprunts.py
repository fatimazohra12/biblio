from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from config import DUREE_EMPRUNT_JOURS, MAX_EMPRUNTS, PENALITE_PAR_JOUR
from database import EMPRUNTS, nouvel_id
from dependencies import get_disponibles, get_livre, get_membre_courant
from schemas.emprunt import Emprunt, RetourEmprunt

# Tout le groupe exige un membre connu. Une nouvelle route ici l'aura aussi.
router = APIRouter(
    prefix="/emprunts",
    tags=["emprunts"],
    dependencies=[Depends(get_membre_courant)],
)


@router.get("/moi", response_model=list[Emprunt])
def mes_emprunts(membre: Annotated[dict, Depends(get_membre_courant)]):
    resultat = []
    for emprunt in EMPRUNTS:
        if emprunt["idMembre"] == membre["id"]:
            resultat.append(emprunt)
    return resultat


@router.post("", response_model=Emprunt)
def emprunter_livre(
    membre: Annotated[dict, Depends(get_membre_courant)],
    livre: Annotated[dict, Depends(get_livre)],
    disponibles: Annotated[int, Depends(get_disponibles)],
):
    if membre["penalite"] > 0:
        raise HTTPException(status_code=403, detail="Pénalité impayée : emprunt refusé")

    nb_emprunts_membre = 0
    for emprunt in EMPRUNTS:
        if emprunt["idMembre"] == membre["id"] and emprunt["date_retour"] is None:
            nb_emprunts_membre = nb_emprunts_membre + 1
    max_emprunts = MAX_EMPRUNTS[membre["type"]]
    if nb_emprunts_membre >= max_emprunts:
        raise HTTPException(
            status_code=403,
            detail=f"Limite de {max_emprunts} emprunts atteinte",
        )

    if disponibles <= 0:
        raise HTTPException(status_code=409, detail="Plus d'exemplaire disponible")

    emprunt = {
        "id": nouvel_id("E", len(EMPRUNTS)),
        "idLivre": livre["id"],
        "idMembre": membre["id"],
        "date_emprunt": str(date.today()),
        "date_retour_prevue": str(date.today() + timedelta(days=DUREE_EMPRUNT_JOURS)),
        "date_retour": None,
    }
    EMPRUNTS.append(emprunt)
    return emprunt


@router.post("/{idEmprunt}/retour", response_model=RetourEmprunt)
def retourner_livre(
    idEmprunt: str,
    membre: Annotated[dict, Depends(get_membre_courant)],
):
    emprunt_trouve = None
    for emprunt in EMPRUNTS:
        if emprunt["id"] == idEmprunt:
            emprunt_trouve = emprunt
    if emprunt_trouve is None:
        raise HTTPException(status_code=404, detail=f"Emprunt {idEmprunt} introuvable")
    if emprunt_trouve["idMembre"] != membre["id"]:
        raise HTTPException(status_code=403, detail="Cet emprunt n'est pas le vôtre")
    if emprunt_trouve["date_retour"] is not None:
        raise HTTPException(status_code=409, detail="Livre déjà retourné")

    emprunt_trouve["date_retour"] = str(date.today())
    retard = (date.today() - date.fromisoformat(emprunt_trouve["date_retour_prevue"])).days
    penalite = 0.0
    if retard > 0:
        penalite = retard * PENALITE_PAR_JOUR
        membre["penalite"] = membre["penalite"] + penalite
    else:
        retard = 0
    return {"emprunt": emprunt_trouve, "jours_de_retard": retard, "penalite": penalite}
