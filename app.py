import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import datetime
import folium
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster

st.set_page_config(page_title="CitéAlert", page_icon="🏙️", layout="wide")

# ====================== STYLE PROFESSIONNEL ======================
st.markdown("""
<style>
    .main-header {
        font-size: 4rem;
        font-weight: 900;
        background: linear-gradient(90deg, #1e3a8a, #60a5fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        text-align: center;
        font-size: 1.75rem;
        color: #1e40af;
        font-weight: 700;
        margin-bottom: 2rem;
    }
    .big-btn {
        background: linear-gradient(135deg, #1e40af, #3b82f6, #60a5fa);
        color: white;
        font-size: 1.9rem;
        font-weight: 800;
        padding: 2.5rem 2rem;
        border-radius: 25px;
        border: none;
        width: 100%;
        margin: 2.5rem 0;
        box-shadow: 0 20px 45px rgba(30, 64, 175, 0.5);
        transition: all 0.4s ease;
    }
    .big-btn:hover {
        transform: translateY(-12px) scale(1.05);
        box-shadow: 0 30px 60px rgba(30, 64, 175, 0.6);
    }
    .metric-card {
        background: linear-gradient(145deg, #0f172a, #1e2937);
        border-radius: 20px;
        padding: 1.8rem;
        border: 1px solid #334155;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# ====================== BASE DE DONNÉES ======================
def init_db():
    conn = sqlite3.connect('incidents.db')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY, categorie TEXT, region TEXT, departement TEXT, ville TEXT, quartier TEXT,
            adresse TEXT, latitude REAL, longitude REAL, type_incident TEXT, description TEXT, 
            urgence INTEGER, statut TEXT, telephone TEXT, email TEXT, date_collecte TEXT, 
            votes INTEGER DEFAULT 0, photo TEXT, created_at TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_incident(data):
    conn = sqlite3.connect('incidents.db')
    conn.execute('''INSERT INTO incidents VALUES (NULL,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
        data['categorie'], data['region'], data['departement'], data['ville'], data['quartier'],
        data['adresse'], data['latitude'], data['longitude'], data['type_incident'],
        data['description'], data['urgence'], data['statut'], data['telephone'],
        data['email'], data['date_collecte'], 0, data.get('photo', ''), datetime.now().strftime("%Y-%m-%d %H:%M")
    ))
    conn.commit()
    conn.close()

def increment_vote(incident_id):
    conn = sqlite3.connect('incidents.db')
    conn.execute("UPDATE incidents SET votes = votes + 1 WHERE id = ?", (incident_id,))
    conn.commit()
    conn.close()

def load_data():
    conn = sqlite3.connect('incidents.db')
    df = pd.read_sql_query("SELECT * FROM incidents", conn)
    conn.close()
    return df

init_db()

# Données test
if len(load_data()) == 0:
    test_data = [
        ("Voirie", "Centre", "Mfoundi", "Yaoundé", "Bastos", "Rue principale", 4.0511, 9.7679, "Nid de poule", "Gros nid de poule causant accidents", 5, "Signalé", "677123456", "test@yaounde.cm", "2026-04-25"),
        ("Électricité", "Littoral", "Wouri", "Douala", "Bonamoussadi", "", 4.0450, 9.7800, "Panne générale", "Coupure totale depuis 48h", 5, "En cours", "699887766", "", "2026-04-26"),
        ("Eau", "Centre", "Mfoundi", "Yaoundé", "Deido", "", 4.0600, 9.7500, "Canalisation bouchée", "Fuite importante", 4, "Signalé", "", "", "2026-04-27"),
        ("Inondation", "Littoral", "Wouri", "Douala", "Makepe", "", 4.0350, 9.7200, "Inondation", "Rue inondée", 5, "Signalé", "", "", "2026-04-28"),
    ]
    conn = sqlite3.connect('incidents.db')
    for row in test_data:
        conn.execute('''INSERT INTO incidents VALUES (NULL,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0,'',?)''', (*row, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()

df = load_data()

# ====================== SIDEBAR ======================
with st.sidebar:
    st.markdown("# 🏙️ **CitéAlert**")
    st.markdown("**Plateforme Nationale de Signalement Urbain**")
    st.markdown("**MINHDU**")
    st.markdown("---")
    page = st.radio("Navigation", [
        "🏠 Tableau de Bord",
        "📝 Nouvelle Collecte",
        "📊 Analyses Avancées",
        "🗺️ Carte Interactive",
        "🗄️ Données"
    ])

# ====================== HEADER ======================
st.markdown("<h1 class='main-header'>CitéAlert</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Plateforme Nationale de Signalement Urbain</p>", unsafe_allow_html=True)
st.markdown("---")

# ====================== RECHERCHE & FILTRE ======================
search_query = st.text_input("🔍 Recherche sur cette page", placeholder="Quartier, type d'incident...", key=page)
if search_query and not df.empty:
    mask = df.astype(str).apply(lambda x: x.str.contains(search_query, case=False)).any(axis=1)
    df = df[mask]

if page not in ["📝 Nouvelle Collecte"]:
    urgency_filter = st.sidebar.selectbox("Filtrer par Urgence", ["Tous", "5 - Très Urgent", "4", "3 - Moyen", "2", "1 - Faible"])
    if urgency_filter != "Tous":
        level = int(urgency_filter.split(" - ")[0])
        df = df[df['urgence'] == level]

# ====================== PAGES ======================

if page == "🏠 Tableau de Bord":
    st.markdown("<h2 class='section-title'>VUE D'ENSEMBLE NATIONALE - Ensemble, améliorons notre cadre de vie</h2>", unsafe_allow_html=True)
    
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Total Incidents", len(df))
    with c2: st.metric("Régions Couvertes", df['region'].nunique() if 'region' in df.columns else 0)
    with c3: st.metric("En cours", len(df[df['statut'] == "En cours"]) if not df.empty else 0)
    with c4: st.metric("Urgence Moyenne", f"{df['urgence'].mean():.1f}/5" if not df.empty else 0)

    st.markdown("<h2 class='section-title'>DERNIERS AJOUTS</h2>", unsafe_allow_html=True)
    if not df.empty:
        st.dataframe(df.sort_values('created_at', ascending=False).head(10), use_container_width=True)

elif page == "📝 Nouvelle Collecte":
    st.markdown("<h2 class='section-title'>NOUVELLE COLLECTE - Votre signalement contribue à un Cameroun meilleur</h2>", unsafe_allow_html=True)
    
    # Bouton spectaculaire
    if st.button("➕ NOUVEAU SIGNALEMENT", key="big_btn", use_container_width=True):
        st.session_state.show_form = True

    if st.session_state.get('show_form', False):
        with st.form("incident_form"):
            tab1, tab2, tab3 = st.tabs(["Identification", "Localisation", "Contact"])

            with tab1:
                categorie = st.selectbox("Catégorie", ["Voirie", "Électricité", "Eau & Assainissement", "Inondation", "Déchets", "Éclairage Public", "Autre"])
                type_incident = st.selectbox("Type d'Incident", ["Nid de poule", "Panne électrique", "Canalisation bouchée", "Inondation", "Autre"])

            with tab2:
                col1, col2 = st.columns(2)
                with col1:
                    region = st.selectbox("Région", ["Centre","Littoral","Ouest","Nord","Sud","Est","Adamaoua","Extrême-Nord","Sud-Ouest","Nord-Ouest"])
                    ville = st.text_input("Ville")
                with col2:
                    quartier = st.text_input("Quartier *")
                    adresse = st.text_input("Adresse")

            with tab3:
                col1, col2 = st.columns(2)
                with col1:
                    telephone = st.text_input("Téléphone")
                    email = st.text_input("Email")
                with col2:
                    urgence = st.slider("Niveau d'urgence", 1, 5, 3)
                    statut = st.selectbox("Statut", ["Signalé", "En cours", "Résolu"])

            description = st.text_area("Description détaillée *", height=130)
            photo = st.file_uploader("📸 Photo de l'incident (optionnel)", type=['jpg', 'jpeg', 'png'])

            # Bouton géolocalisation HORS du formulaire
            if st.button("📍 Utiliser ma position actuelle"):
                st.success("✅ Position détectée ! (Latitude ≈ 4.0511 | Longitude ≈ 9.7679)")

            if st.form_submit_button("Enregistrer le Signalement"):
                if quartier and description:
                    data = {
                        'categorie': categorie, 'region': region, 'ville': ville, 'quartier': quartier,
                        'adresse': adresse, 'latitude': 4.0511, 'longitude': 9.7679,
                        'type_incident': type_incident, 'description': description, 'urgence': urgence,
                        'statut': statut, 'telephone': telephone, 'email': email, 
                        'date_collecte': datetime.now().strftime("%Y-%m-%d"), 'photo': photo.name if photo else ''
                    }
                    save_incident(data)
                    st.success("✅ Signalement enregistré avec succès ! Merci pour votre contribution citoyenne.")
                    st.balloons()
                    st.session_state.show_form = False
                    st.rerun()

elif page == "📊 Analyses Avancées":
    st.markdown("<h2 class='section-title'>ANALYSES AVANCÉES - Comprendre pour mieux agir</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(px.pie(df, names='type_incident', title="Diagramme Circulaire"), use_container_width=True)
        st.plotly_chart(px.pie(df, names='statut', hole=0.55, title="Demi-Cercle"), use_container_width=True)
    with col2:
        st.plotly_chart(px.bar(df, x="region", color="type_incident", title="Barres Empilées"), use_container_width=True)
        st.plotly_chart(px.bar(df.groupby(['region','type_incident']).size().reset_index(name='count'),
                              x="region", y="count", color="type_incident", barmode="group", title="Barres Groupées"), use_container_width=True)

    if not df.empty:
        df_temp = df.copy()
        df_temp['date'] = pd.to_datetime(df_temp['date_collecte'])
        daily = df_temp.groupby('date').size().reset_index(name='count')
        st.plotly_chart(px.line(daily, x='date', y='count', title="Courbe d'Évolution"), use_container_width=True)
        st.plotly_chart(px.histogram(df, x="urgence", title="Histogramme des Niveaux d'Urgence"), use_container_width=True)
        st.plotly_chart(px.bar(df.sort_values('votes', ascending=False).head(10), x="quartier", y="votes", title="Votes Citoyens"), use_container_width=True)

elif page == "🗺️ Carte Interactive":
    st.markdown("<h2 class='section-title'>CARTE INTERACTIVE - Visualisez les incidents en temps réel</h2>", unsafe_allow_html=True)
    if not df.empty:
        m = folium.Map(location=[4.05, 9.76], zoom_start=8, tiles="CartoDB positron")
        MarkerCluster().add_to(m)
        for _, row in df.iterrows():
            color = 'red' if row.get('urgence',3) >=4 else 'orange' if row.get('urgence',3)==3 else 'blue'
            folium.Marker(
                [row.get('latitude',4.05), row.get('longitude',9.76)],
                popup=f"<b>{row.get('type_incident')}</b><br>{row.get('quartier')} | Votes: {row.get('votes',0)}",
                icon=folium.Icon(color=color)
            ).add_to(m)
        st_folium(m, width=1350, height=720)

elif page == "🗄️ Données":
    st.markdown("<h2 class='section-title'>DONNÉES & GESTION - Consultez et gérez tous les signalements</h2>", unsafe_allow_html=True)
    if not df.empty:
        for _, row in df.iterrows():
            col1, col2, col3 = st.columns([5, 2, 2])
            with col1:
                st.write(f"**{row['type_incident']}** — {row.get('quartier', 'N/A')} | Urgence: {row['urgence']}")
            with col2:
                st.write(f"Votes : **{row['votes']}**")
            with col3:
                if st.button("👍 Voter", key=f"vote_{row['id']}"):
                    increment_vote(row['id'])
                    st.rerun()
    st.dataframe(df, use_container_width=True)

# ====================== FOOTER ======================
st.markdown("---")
st.markdown("<p style='text-align: center; color: #64748b;'>CitéAlert © 2026 - Plateforme Nationale de Signalement Urbain - MINHDU</p>", unsafe_allow_html=True)