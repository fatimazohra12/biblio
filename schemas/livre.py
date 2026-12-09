"""Formes des données livre : création, modification, et réponses."""

from datetime import date

from pydantic import BaseModel, field_validator

from config import EXEMPLAIRES_MIN, ISBN_LONGUEUR, Categorie


class LivreCreate(BaseModel):
    """Ce qu'il faut envoyer pour ajouter un livre. Tout est obligatoire."""

    titre: str
    auteur: str
    isbn: str
    annee: int
    categorie: Categorie
    exemplaires: int

    @field_validator("isbn")
    @classmethod
    def isbn_longueur(cls, valeur: str) -> str:
        if len(valeur) != ISBN_LONGUEUR:
            raise ValueError(f"L'ISBN doit faire {ISBN_LONGUEUR} caractères")
        return valeur

    @field_validator("annee")
    @classmethod
    def annee_pas_dans_le_futur(cls, valeur: int) -> int:
        if valeur > date.today().year:
            raise ValueError("Année invalide")
        return valeur

    @field_validator("exemplaires")
    @classmethod
    def au_moins_un_exemplaire(cls, valeur: int) -> int:
        if valeur < EXEMPLAIRES_MIN:
            raise ValueError("Il faut au moins 1 exemplaire")
        return valeur


class LivreUpdate(BaseModel):
    """Modification : chaque champ est facultatif. L'ISBN ne se modifie pas."""

    titre: str | None = None
    auteur: str | None = None
    annee: int | None = None
    categorie: Categorie | None = None
    exemplaires: int | None = None

    @field_validator("annee")
    @classmethod
    def annee_pas_dans_le_futur(cls, valeur: int | None) -> int | None:
        if valeur is not None and valeur > date.today().year:
            raise ValueError("Année invalide")
        return valeur

    @field_validator("exemplaires")
    @classmethod
    def au_moins_un_exemplaire(cls, valeur: int | None) -> int | None:
        if valeur is not None and valeur < EXEMPLAIRES_MIN:
            raise ValueError("Il faut au moins 1 exemplaire")
        return valeur


class Livre(BaseModel):
    """Livre renvoyé au client, sans le nombre d'exemplaires disponibles."""

    id: str
    titre: str
    auteur: str
    isbn: str
    annee: int
    categorie: str
    exemplaires: int


class LivreDetail(Livre):
    """Livre + disponibles, calculé par le serveur."""

    disponibles: int
