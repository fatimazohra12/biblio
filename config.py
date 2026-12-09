"""Règles de la bibliothèque.

Tout ce qui est une décision de la bibliothèque est ici.
Exemple : pour passer à 21 jours d'emprunt, on change seulement DUREE_EMPRUNT_JOURS.
"""

from enum import Enum

CLE_ADMIN = "secret-biblio"

# Durée d'un emprunt, et prix d'un jour de retard.
DUREE_EMPRUNT_JOURS = 14
PENALITE_PAR_JOUR = 0.5

# Nombre maximum d'emprunts en cours, selon le type de membre.
MAX_EMPRUNTS = {
    "etudiant": 3,
    "enseignant": 5,
}

ISBN_LONGUEUR = 13
EXEMPLAIRES_MIN = 1

PAGINATION_SKIP_DEFAUT = 0
PAGINATION_LIMIT_DEFAUT = 10
PAGINATION_SKIP_MIN = 0
PAGINATION_LIMIT_MIN = 1
PAGINATION_LIMIT_MAX = 50

TOP_LIVRES = 5


class Categorie(str, Enum):
    """Liste fermée des catégories de livres."""

    roman = "roman"
    informatique = "informatique"
    histoire = "histoire"
    sciences = "sciences"


class TypeMembre(str, Enum):
    """Liste fermée des types de membres."""

    etudiant = "etudiant"
    enseignant = "enseignant"
