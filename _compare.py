"""Compare l'API d'origine et l'API refactorée. Fichier temporaire."""

import importlib.util
import json
from datetime import date, timedelta

from fastapi.testclient import TestClient

import main as nouveau

spec = importlib.util.spec_from_file_location(
    "biblio_original",
    r"C:\Users\FATIMA ZOHRA\AppData\Local\Temp\biblio_main_original.py",
)
original_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original_mod)

ancien = TestClient(original_mod.app)
neuf = TestClient(nouveau.app)

CLE = "secret-biblio"
LIVRE = {
    "cle": CLE,
    "titre": "Test",
    "auteur": "Auteur",
    "isbn": "9780000000000",
    "annee": 2000,
    "categorie": "roman",
    "exemplaires": 2,
}


def appel(client, method, url, **params):
    reponse = client.request(method, url, params=params)
    try:
        corps = reponse.json()
    except Exception:
        corps = reponse.text
    return reponse.status_code, corps


def montrer(etiquette, method, url, **params):
    a = appel(ancien, method, url, **params)
    b = appel(neuf, method, url, **params)
    pareil = a == b
    print("=" * 70)
    print(etiquette, "OK" if pareil else "DIFFERENT")
    print(method, url, params)
    print("AVANT", a[0], json.dumps(a[1], ensure_ascii=False)[:500])
    print("APRES", b[0], json.dumps(b[1], ensure_ascii=False)[:500])


# --- lectures, sans modifier les données ---
montrer("1 livre L001", "GET", "/livres/L001")
montrer("2 livre inconnu", "GET", "/livres/L999")
montrer("3 mauvaise cle", "GET", "/membres", cle="x")
montrer("5 penalite", "POST", "/emprunts", idMembre="M002", idLivre="L002")
montrer("7 plus d exemplaire", "POST", "/emprunts", idMembre="M004", idLivre="L005")
montrer("9 pas son emprunt", "POST", "/emprunts/E002/retour", idMembre="M003")
montrer("accueil", "GET", "/")
montrer("liste livres", "GET", "/livres")
montrer("recherche", "GET", "/livres/recherche", titre="clean")
montrer("recherche categorie", "GET", "/livres/recherche", categorie="roman")
montrer("stats", "GET", "/stats", cle=CLE)
montrer("mes emprunts", "GET", "/emprunts/moi", idMembre="M001")
montrer("membre inconnu", "GET", "/emprunts/moi", idMembre="M999")
montrer("membre admin", "GET", "/membres/M001", cle=CLE)
montrer("membre 404", "GET", "/membres/M999", cle=CLE)
montrer("mauvaise cle puis livre inconnu", "PUT", "/livres/L999", cle="x", titre="Z")
montrer("suppression emprunte", "DELETE", "/livres/L001", cle=CLE)
montrer("skip negatif", "GET", "/livres", skip=-1)
montrer("limit 0", "GET", "/membres", cle=CLE, limit=0)
montrer("limit 51", "GET", "/livres", limit=51)

# validation
isbn = dict(LIVRE)
isbn["isbn"] = "123"
montrer("4 isbn court", "POST", "/livres", **isbn)

trois = dict(LIVRE)
trois["exemplaires"] = "trois"
montrer("6 exemplaires trois", "POST", "/livres", **trois)

futur = dict(LIVRE)
futur["annee"] = date.today().year + 1
montrer("annee future", "POST", "/livres", **futur)

cat = dict(LIVRE)
cat["categorie"] = "poesie"
montrer("categorie inconnue", "POST", "/livres", **cat)

zero = dict(LIVRE)
zero["exemplaires"] = 0
montrer("zero exemplaire", "POST", "/livres", **zero)

montrer("email invalide", "POST", "/membres", nom="A", prenom="B", email="pas-un-email", type="etudiant")
montrer("type invalide", "POST", "/membres", nom="A", prenom="B", email="a@b.fr", type="visiteur")
montrer("email deja pris", "POST", "/membres", nom="A", prenom="B", email="alice@univ.fr", type="etudiant")

# clé fausse + isbn faux : l'ancienne API répond 401 (la clé est testée en premier)
mauvais = dict(LIVRE)
mauvais["cle"] = "x"
mauvais["isbn"] = "123"
montrer("cle fausse et isbn faux", "POST", "/livres", **mauvais)

# membre inconnu + livre inconnu : 401 d'abord
montrer("membre et livre inconnus", "POST", "/emprunts", idMembre="M999", idLivre="L999")

# --- mutations : même séquence sur les deux ---
montrer("8 emprunt ok", "POST", "/emprunts", idMembre="M001", idLivre="L002")
montrer("10 retour retard", "POST", "/emprunts/E002/retour", idMembre="M001")

# inscription puis doublon
montrer("inscription", "POST", "/membres", nom="Test", prenom="Tina", email="tina@univ.fr", type="enseignant")
montrer("doublon email", "POST", "/membres", nom="Test", prenom="Tina", email="tina@univ.fr", type="etudiant")

# ajout livre puis modification puis suppression (livre neuf, pas emprunté)
montrer("ajout livre", "POST", "/livres", **LIVRE)
montrer("modif titre", "PUT", "/livres/L009", cle=CLE, titre="Test modifié")
montrer("modif categorie fausse", "PUT", "/livres/L009", cle=CLE, categorie="poesie")
montrer("suppression", "DELETE", "/livres/L009", cle=CLE)

# limite etudiant : M004 a 0 emprunt en cours. On en prend 3 sur L002 (2 exemplaires) 
# L002 a 2 exemplaires. Après scénario 8, un exemplaire de L002 est sorti.
# Utilisons L004 (2 exemplaires, aucun emprunt) et L006, L007, L008.
# M004 étudiant max 3. E005 occupe L008 pour M002. L007 a 1 exemplaire libre.
print("date retour prevue attendue", str(date.today() + timedelta(days=14)))
