from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from database import LIVRES, exemplaires_empruntes, nombre_disponibles, nouvel_id
from dependencies import get_disponibles, get_livre, get_pagination, verifier_cle_admin
from schemas.commun import Message, Pagination
from schemas.livre import Livre, LivreCreate, LivreDetail, LivreUpdate

router = APIRouter(prefix="/livres", tags=["livres"])

# Les routes qui modifient le catalogue exigent la clé, une seule fois pour tout le groupe.
router_admin = APIRouter(
    prefix="/livres",
    tags=["livres"],
    dependencies=[Depends(verifier_cle_admin)],
)


@router.get("", response_model=list[LivreDetail])
def lister_livres(page: Annotated[Pagination, Depends(get_pagination)]):
    resultat = []
    for livre in LIVRES:
        resultat.append({**livre, "disponibles": nombre_disponibles(livre)})
    return resultat[page.skip : page.skip + page.limit]


@router.get("/recherche", response_model=list[Livre])
def rechercher_livres(titre: str | None = None, auteur: str | None = None, categorie: str | None = None):
    # Déclarée AVANT /{idLivre}, sinon « recherche » est pris pour un identifiant.
    resultat = []
    for livre in LIVRES:
        if titre and titre.lower() not in livre["titre"].lower():
            continue
        if auteur and auteur.lower() not in livre["auteur"].lower():
            continue
        if categorie and livre["categorie"] != categorie:
            continue
        resultat.append(livre)
    return resultat


@router.get("/{idLivre}", response_model=LivreDetail)
def lire_livre(
    livre: Annotated[dict, Depends(get_livre)],
    disponibles: Annotated[int, Depends(get_disponibles)],
):
    return {**livre, "disponibles": disponibles}


@router_admin.post("", response_model=Livre)
def ajouter_livre(donnees: Annotated[LivreCreate, Query()]):
    livre = {
        "id": nouvel_id("L", len(LIVRES)),
        "titre": donnees.titre,
        "auteur": donnees.auteur,
        "isbn": donnees.isbn,
        "annee": donnees.annee,
        "categorie": donnees.categorie.value,
        "exemplaires": donnees.exemplaires,
    }
    LIVRES.append(livre)
    return livre


@router_admin.put("/{idLivre}", response_model=Livre)
def modifier_livre(
    donnees: Annotated[LivreUpdate, Query()],
    livre: Annotated[dict, Depends(get_livre)],
):
    if donnees.titre is not None:
        livre["titre"] = donnees.titre
    if donnees.auteur is not None:
        livre["auteur"] = donnees.auteur
    if donnees.annee is not None:
        livre["annee"] = donnees.annee
    if donnees.categorie is not None:
        livre["categorie"] = donnees.categorie.value
    if donnees.exemplaires is not None:
        livre["exemplaires"] = donnees.exemplaires
    return livre


@router_admin.delete("/{idLivre}", response_model=Message)
def supprimer_livre(livre: Annotated[dict, Depends(get_livre)]):
    if exemplaires_empruntes(livre["id"]) > 0:
        raise HTTPException(status_code=409, detail="Ce livre est actuellement emprunté")
    LIVRES.remove(livre)
    return {"message": f"Livre {livre['id']} supprimé"}
