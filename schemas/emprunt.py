"""Formes des données emprunt."""

from pydantic import BaseModel


class Emprunt(BaseModel):
    id: str
    idLivre: str
    idMembre: str
    date_emprunt: str
    date_retour_prevue: str
    date_retour: str | None


class RetourEmprunt(BaseModel):
    emprunt: Emprunt
    jours_de_retard: int
    penalite: float
