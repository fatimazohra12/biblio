"""Formes partagées : pagination, message, page d'accueil."""

from pydantic import BaseModel, field_validator

from config import (
    PAGINATION_LIMIT_DEFAUT,
    PAGINATION_LIMIT_MAX,
    PAGINATION_LIMIT_MIN,
    PAGINATION_SKIP_DEFAUT,
    PAGINATION_SKIP_MIN,
)


class Pagination(BaseModel):
    skip: int = PAGINATION_SKIP_DEFAUT
    limit: int = PAGINATION_LIMIT_DEFAUT

    @field_validator("skip")
    @classmethod
    def skip_positif(cls, valeur: int) -> int:
        if valeur < PAGINATION_SKIP_MIN:
            raise ValueError("skip doit être >= 0")
        return valeur

    @field_validator("limit")
    @classmethod
    def limit_borne(cls, valeur: int) -> int:
        if valeur < PAGINATION_LIMIT_MIN or valeur > PAGINATION_LIMIT_MAX:
            raise ValueError(
                f"limit doit être entre {PAGINATION_LIMIT_MIN} et {PAGINATION_LIMIT_MAX}"
            )
        return valeur


class Message(BaseModel):
    message: str


class Accueil(BaseModel):
    message: str
    service: str
