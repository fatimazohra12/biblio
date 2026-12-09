"""Dépendances FastAPI : le code qui se répétait dans les routes."""

from typing import Annotated

from fastapi import Depends, HTTPException, Query

from config import CLE_ADMIN
from database import exemplaires_empruntes, trouver_livre, trouver_membre
from schemas.commun import Pagination


def verifier_cle_admin(cle: str) -> None:
    """Refuse la requête si la clé n'est pas celle de l'administrateur."""
    if cle != CLE_ADMIN:
        raise HTTPException(status_code=401, detail="Clé admin invalide")


def get_membre_courant(idMembre: str) -> dict:
    """Membre « connecté » par son identifiant. 401 s'il n'existe pas."""
    membre = trouver_membre(idMembre)
    if membre is None:
        raise HTTPException(status_code=401, detail="Membre inconnu")
    return membre


def get_membre(idMembre: str) -> dict:
    """Recherche admin d'un membre. 404 s'il n'existe pas."""
    membre = trouver_membre(idMembre)
    if membre is None:
        raise HTTPException(status_code=404, detail=f"Membre {idMembre} introuvable")
    return membre


def get_livre(idLivre: str) -> dict:
    livre = trouver_livre(idLivre)
    if livre is None:
        raise HTTPException(status_code=404, detail=f"Livre {idLivre} introuvable")
    return livre


def get_disponibles(livre: Annotated[dict, Depends(get_livre)]) -> int:
    """Utilise get_livre : FastAPI appelle get_livre, puis cette fonction."""
    return livre["exemplaires"] - exemplaires_empruntes(livre["id"])


def get_pagination(params: Annotated[Pagination, Query()]) -> Pagination:
    """skip et limit, validés par le modèle Pagination."""
    return params
