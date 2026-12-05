import os
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Sabermetría IA / Winometry AI",
    page_icon="🏀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- ESTILOS EJECUTIVOS OSCUROS + DORADO METÁLICO ---
st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top, #10203a 0%, #070d18 65%);
            color: #f3f5f8;
        }
        .hero-box {
            background: linear-gradient(135deg, rgba(19, 36, 64, 0.92), rgba(10, 18, 32, 0.96));
            border: 1px solid rgba(212, 175, 55, 0.35);
            border-radius: 16px;
            padding: 22px 26px;
            margin-bottom: 18px;
        }
        .hero-badge {
            display: inline-block;
            background: rgba(212, 175, 55, 0.14);
            color: #f0c95c;
            border: 1px solid rgba(212, 175, 55, 0.4);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            margin-bottom: 8px;
        }
        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            margin: 0;
            color: #ffffff;
        }
        .hero-sub {
            color: #b8c4d8;
            margin: 6px 0 0 0;
            font-size: 0.98rem;
        }
        .match-card {
            background: rgba(15, 27, 48, 0.88);
            border: 1px solid rgba(212, 175, 55, 0.24);
            border-radius: 14px;
            padding: 16px 18px;
            margin-bottom: 12px;
        }
        .signal-pill {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 700;
            background: rgba(212, 175, 55, 0.16);
            color: #f4d06f;
            border: 1px solid rgba(212, 175, 55, 0.38);
        }
        /* Alto contraste en etiquetas, métricas, pestañas y subtítulos sobre fondo oscuro */
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p,
        .stMarkdown,
        .stMarkdown p,
        .stMarkdown h1,
        .stMarkdown h2,
        .stMarkdown h3,
        .stMarkdown h4,
        [data-testid="stCaptionContainer"],
        .stRadio label,
        .stSelectbox label {
            color: #eef2f7 !important;
        }
        [data-testid="stMetricValue"] {
            color: #ffffff !important;
            font-weight: 800 !important;
        }
        button[data-baseweb="tab"] {
            color: #d6dfec !important;
            font-weight: 700 !important;
            font-size: 0.98rem !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #f4d06f !important;
            border-bottom-color: #f4d06f !important;
        }
        [data-baseweb="select"] > div {
            background-color: #132238 !important;
            color: #ffffff !important;
            border-color: rgba(212, 175, 55, 0.45) !important;
        }
        .footer-clean {
            margin-top: 28px;
            padding-top: 14px;
            border-top: 1px solid rgba(212, 175, 55, 0.28);
            color: #d6dfec;
            font-size: 0.88rem;
            text-align: center;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=60)
def load_csv_safe(filename: str) -> pd.DataFrame:
    if os.path.exists(filename):
        try:
            return pd.read_csv(filename)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()


def compute_record(df: pd.DataFrame):
    if df.empty or "juegos" not in df.columns or "aciertos" not in df.columns:
        return 0, 0, 0.0
    j = int(df["juegos"].sum())
    a = int(df["aciertos"].sum())
    pct = round((a / j) * 100, 1) if j > 0 else 0.0
    return a, j, pct


# --- CARGA DE DATOS ---
nba_hist = load_csv_safe("historial_efectividad.csv")
nfl_hist = load_csv_safe("nfl_historial_efectividad.csv")
nba_cart = load_csv_safe("cartelera_juegos.csv")
nfl_cart = load_csv_safe("nfl_cartelera_juegos.csv")
nba_chk = load_csv_safe("checklist_ultimo_minuto.csv")
nfl_chk = load_csv_safe("nfl_checklist_ultimo_minuto.csv")
nba_clf = load_csv_safe("clasificacion_nba.csv")
nfl_clf = load_csv_safe("clasificacion_nfl.csv")
nba_news = load_csv_safe("noticias_analisis.csv")
nfl_news = load_csv_safe("nfl_noticias_analisis.csv")

nba_a, nba_j, nba_pct = compute_record(nba_hist)
nfl_a, nfl_j, nfl_pct = compute_record(nfl_hist)

# --- CONTROLES SUPERIORES COMPACTOS ---
top_c1, top_c2, top_c3 = st.columns([2, 2, 2])
with top_c1:
    idioma = st.radio(
        "Idioma / Language",
        ["Español (VE)", "English (US)"],
        horizontal=True,
        label_visibility="collapsed",
    )
with top_c2:
    deporte = st.selectbox(
        "Liga",
        ["NBA", "NFL"],
        label_visibility="collapsed",
    )
with top_c3:
    st.caption("Hora de referencia: VET (UTC-4)")

es = idioma.startswith("Español")
marca = "SABERMETRÍA IA" if es else "WINOMETRY AI"
badge_txt = "MODELO SABERMÉTRICO AUDITADO • DIFERENCIAL NETO" if es else "AUDITED QUANTITATIVE MODEL • NET RATING"
sub_txt = (
    "Analítica cuantitativa, eficiencia neta y seguimiento estadístico sin lenguaje de apuestas."
    if es
    else "Quantitative sports analytics, net efficiency, and audited records without betting language."
)

# --- PORTADA EJECUTIVA ---
st.markdown(
    f"""
    <div class="hero-box">
        <div class="hero-badge">{badge_txt}</div>
        <h1 class="hero-title">{marca}</h1>
        <p class="hero-sub">{sub_txt}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- KPIs PRINCIPALES (4 TARJETAS LIMPIAS) ---
cart_activa = nba_cart if deporte == "NBA" else nfl_cart
juegos_hoy = len(cart_activa)
top_conf = f"{float(cart_activa['confianza'].max()):.1f}%" if not cart_activa.empty and "confianza" in cart_activa.columns else "—"

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric("Acumulado NBA" if es else "NBA Record", f"{nba_a}/{nba_j}", f"{nba_pct}%")
with k2:
    st.metric("Acumulado NFL" if es else "NFL Record", f"{nfl_a}/{nfl_j}", f"{nfl_pct}%")
with k3:
    st.metric(f"Juegos Hoy ({deporte})" if es else f"{deporte} Slate Today", str(juegos_hoy))
with k4:
    st.metric("Señal Máxima Hoy" if es else "Top Signal Today", top_conf)

st.markdown("---")

# --- NAVEGACIÓN PRINCIPAL EN PESTAÑAS ---
tab_hoy, tab_clf, tab_hist, tab_bol = st.tabs([
    "Cartelera de Hoy" if es else "Today's Slate",
    "Clasificaciones" if es else "Standings",
    "Historial Auditado" if es else "Audited History",
    "Boletín y Notas" if es else "Briefing & Notes",
])

# --- PESTAÑA 1: CARTELERA DEL DÍA + CHECKLIST ---
with tab_hoy:
    st.subheader(f"Lecturas del Modelo — {deporte}" if es else f"Model Readings — {deporte}")
    if cart_activa.empty:
        st.info(
            "No hay partidos programados hoy en esta liga. Revisa las próximas jornadas o la pestaña de Clasificaciones."
            if es
            else "No games scheduled today for this league. Check upcoming slates or the Standings tab."
        )
    else:
        for _, row in cart_activa.iterrows():
            hora = row.get("hora", "—")
            vis = row.get("equipo1", "")
            loc = row.get("equipo2", "")
            gan = row.get("ganador", "—")
            conf = row.get("confianza", "—")
            senal = row.get("nivel_senal", "—")
            dif_net = row.get("diferencia_neta", "—")
            tot_est = row.get("total_estimado", "—")

            st.markdown(
                f"""
                <div class="match-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
                        <strong>{hora} VET &nbsp;|&nbsp; {vis} @ {loc}</strong>
                        <span class="signal-pill">{senal} • {conf}%</span>
                    </div>
                    <p style="margin:8px 0 4px 0; font-size:1.05rem;">
                        <strong>{"Lectura del modelo" if es else "Model lean"}:</strong> {gan}
                    </p>
                    <p style="margin:0; color:#b8c4d8; font-size:0.88rem;">
                        {"Diferencia neta (Local vs. Visitante)" if es else "Net differential (Home vs. Away)"}: <strong>{dif_net}</strong>
                        &nbsp;|&nbsp;
                        {"Total proyectado" if es else "Projected total"}: <strong>{tot_est}</strong>
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        chk_activa = nba_chk if deporte == "NBA" else nfl_chk
        if not chk_activa.empty:
            st.markdown("#### " + ("Verificación Previa al Inicio" if es else "Pre-Game Verification"))
            st.dataframe(chk_activa, use_container_width=True, hide_index=True)

# --- PESTAÑA 2: CLASIFICACIONES ---
with tab_clf:
    clf_df = nba_clf if deporte == "NBA" else nfl_clf
    if clf_df.empty:
        st.info("Clasificación no disponible." if es else "Standings not available.")
    else:
        confs = sorted(clf_df["conferencia"].dropna().unique().tolist())
        conf_sel = st.selectbox("Conferencia" if es else "Conference", confs)
        vista_df = clf_df[clf_df["conferencia"] == conf_sel].sort_values("pos")
        st.dataframe(vista_df, use_container_width=True, hide_index=True)

# --- PESTAÑA 3: HISTORIAL AUDITADO ---
with tab_hist:
    hist_df = nba_hist if deporte == "NBA" else nfl_hist
    if hist_df.empty:
        st.info("Historial no disponible." if es else "History not available.")
    else:
        hist_show = hist_df.sort_values("fecha", ascending=False)
        st.dataframe(hist_show, use_container_width=True, hide_index=True)
        chart_df = hist_df.set_index("fecha")[["efectividad"]]
        st.line_chart(chart_df, height=240)

# --- PESTAÑA 4: BOLETÍN Y NOTAS ---
with tab_bol:
    news_df = nba_news if deporte == "NBA" else nfl_news
    if news_df.empty:
        st.info("Sin boletín publicado hoy." if es else "No briefing published today.")
    else:
        for _, r in news_df.iterrows():
            st.markdown(f"### {r.get('titulo', '')}")
            st.caption(str(r.get("subtitulo", "")))
            st.markdown(str(r.get("contenido", "")))

# --- PIE DE PÁGINA LIMPIO ---
st.markdown(
    """
    <div class="footer-clean">
        Sabermetría IA / Winometry AI &bull; https://sabermetriaia.streamlit.app/
    </div>
    """,
    unsafe_allow_html=True,
)
