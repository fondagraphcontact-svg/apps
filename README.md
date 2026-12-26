# apps

Pages publiques de FondaGraph et d'Electro Meca View, et données lues par FondaGraph.

- `scripts/pages.py` : fabrique les pages d'aide et de confidentialité.
- `scripts/build.py` : lit les flux officiels et écrit `fondagraph/feed.json` et `fondagraph/agenda.json`. Lancé toutes les 3 heures par `.github/workflows/donnees.yml`.
- `scripts/calendrier.json` : dates officielles de l'année, à renouveler en décembre 2027.
- Ne pas supprimer ce dépôt : l'app et sa fiche App Store pointent dessus.
