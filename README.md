# SmartCity Platform - TP INF232 EC2

## Description
Cette application est une plateforme de collecte et d'analyse descriptive des incidents urbains. Elle permet aux citoyens de signaler des problèmes (voirie, éclairage, etc.) et aux autorités de visualiser les données via un tableau de bord interactif.

## Fonctionnalités
- **Collecte de données :** Formulaire complet avec catégorie, urgence, description et géolocalisation.
- **Analyse Descriptive :** Métriques clés, graphiques Plotly (camembert, séries temporelles).
- **Cartographie :** Visualisation spatiale des incidents via Folium.
- **Gestion :** Exportation des données en CSV et réinitialisation de la base.

## Installation Locale
1. Installez les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
2. Lancez l'application :
   ```bash
   streamlit run app.py
   ```

## Déploiement en ligne (Pour le Professeur)
Pour rendre l'application exécutable sur un serveur en ligne (gratuitement) :
1. Créez un compte sur [Streamlit Cloud](https://share.streamlit.io/).
2. Connectez votre dépôt GitHub contenant ces fichiers.
3. Déployez en un clic.
4. Envoyez le lien `https://your-app-name.streamlit.app` à votre professeur.

## Technologies Utilisées
- **Langage :** Python
- **Interface :** Streamlit (Frontend moderne)
- **Visualisation :** Plotly, Folium
- **Base de données :** SQLite (Robuste et portable)
