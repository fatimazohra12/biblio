"""Forme de la réponse de GET /stats."""

from pydantic import BaseModel


class TopLivre(BaseModel):
    titre: str
    nb_emprunts: int


class Stats(BaseModel):
    nb_livres: int
    nb_membres: int
    emprunts_en_cours: int
    emprunts_en_retard: int
    total_penalites: float
    top5: list[TopLivre]
