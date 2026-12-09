"""Point d'entrée : crée l'application et branche les routeurs.

Aucune route n'est écrite ici. Le démarrage reste : uvicorn main:app --reload
"""

from fastapi import FastAPI

from routers.emprunts import router as router_emprunts
from routers.livres import router as router_livres
from routers.livres import router_admin as router_livres_admin
from routers.membres import router_admin as router_membres_admin
from routers.membres import router_public as router_membres_public
from routers.racine import router as router_racine
from routers.stats import router as router_stats

app = FastAPI()

app.include_router(router_racine)
app.include_router(router_livres)
app.include_router(router_livres_admin)
app.include_router(router_membres_public)
app.include_router(router_membres_admin)
app.include_router(router_emprunts)
app.include_router(router_stats)
