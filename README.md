# Probabilités appliquées (Streamlit + PostgreSQL cloud)

## Architecture
- app.py : interface (8 rubriques)
- db.py : base (PostgreSQL via DATABASE_URL, sinon SQLite locale)
- laws.py : 10 lois (définition, formule, E, V, exemple BTP) + ajustement
- stats_tools.py : descriptif, IC, KS / khi-deux, probabilités conditionnelles
- collect.py : API Open-Meteo, CSV/Excel, saisie manuelle

## Schéma de la base
datasets(id, name, source, nature, created_at)
observations(id, dataset_id, value, label, collected_at)
Les tables sont créées automatiquement au premier lancement.

## Lancer en local
pip install -r requirements.txt
streamlit run app.py

## Déploiement (gratuit) – à faire par toi
1. Base : créer un projet gratuit sur supabase.com (ou neon.tech), copier l'URI de connexion PostgreSQL.
2. GitHub : créer un dépôt et y pousser tous ces fichiers (sans secrets.toml).
3. share.streamlit.io : « New app », choisir le dépôt, fichier principal app.py.
4. Advanced settings > Secrets : coller  DATABASE_URL = "ton URI"
5. Deploy. Le lien public est de la forme https://nom.streamlit.app

## Utilisation
Collecte → Données → Lois de probabilité (curseurs, comparaison aux données) → Analyse → Visualisation → Export.
