from datetime import date

from fastapi import APIRouter, Depends

from config import TOP_LIVRES
from database import EMPRUNTS, LIVRES, MEMBRES, trouver_livre
from dependencies import verifier_cle_admin
from schemas.stats import Stats

router = APIRouter(tags=["stats"], dependencies=[Depends(verifier_cle_admin)])


@router.get("/stats", response_model=Stats)
def statistiques():
    compteur: dict[str, int] = {}
    for emprunt in EMPRUNTS:
        if emprunt["idLivre"] in compteur:
            compteur[emprunt["idLivre"]] = compteur[emprunt["idLivre"]] + 1
        else:
            compteur[emprunt["idLivre"]] = 1

    top = sorted(compteur.items(), key=lambda x: x[1], reverse=True)[:TOP_LIVRES]
    top5 = []
    for id_livre, nb in top:
        livre = trouver_livre(id_livre)
        if livre is not None:
            top5.append({"titre": livre["titre"], "nb_emprunts": nb})

    en_cours = 0
    en_retard = 0
    for emprunt in EMPRUNTS:
        if emprunt["date_retour"] is None:
            en_cours = en_cours + 1
            if date.fromisoformat(emprunt["date_retour_prevue"]) < date.today():
                en_retard = en_retard + 1

    total_penalites = 0.0
    for membre in MEMBRES:
        total_penalites = total_penalites + membre["penalite"]

    return {
        "nb_livres": len(LIVRES),
        "nb_membres": len(MEMBRES),
        "emprunts_en_cours": en_cours,
        "emprunts_en_retard": en_retard,
        "total_penalites": total_penalites,
        "top5": top5,
    }
