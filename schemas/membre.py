"""Formes des données membre."""

from pydantic import BaseModel, field_validator

from config import TypeMembre


class MembreCreate(BaseModel):
    nom: str
    prenom: str
    email: str
    type: TypeMembre

    @field_validator("email")
    @classmethod
    def email_simple(cls, valeur: str) -> str:
        # Même règle qu'avant : un @ et un point suffisent.
        if "@" not in valeur or "." not in valeur:
            raise ValueError("Email invalide")
        return valeur


class Membre(BaseModel):
    id: str
    nom: str
    prenom: str
    email: str
    type: str
    penalite: float
