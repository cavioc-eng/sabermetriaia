import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Sabermetría IA / Winometry AI",
    page_icon="🏀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- ESTILOS EJECUTIVOS OSCUROS + DORADO METÁLICO CON BOTONES DE SECCIÓN CLAROS ---
st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top, #10203a 0%, #070d18 65%);
            color: #f8fafc;
        }
        .hero-box {
            background: linear-gradient(135deg, rgba(21, 41, 74, 0.96), rgba(10, 19, 34, 0.98));
            border: 1px solid rgba(244, 208, 111, 0.45);
            border-radius: 16px;
            padding: 22px 26px;
            margin-bottom: 18px;
        }
        .hero-badge {
            display: inline-block;
            background: rgba(244, 208, 111, 0.16);
            color: #f8dc88;
            border: 1px solid rgba(244, 208, 111, 0.5);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            margin-bottom: 8px;
        }
        .hero-title {
            font-size: 2.05rem;
            font-weight: 800;
            margin: 0;
            color: #ffffff;
        }
        .hero-sub {
            color: #dbe4f0;
            margin: 6px 0 0 0;
            font-size: 0.98rem;
        }
        .section-banner {
            color: #f8dc88 !important;
            font-size: 0.85rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-top: 6px;
            margin-bottom: 8px;
        }
        .match-card {
            background: rgba(16, 30, 54, 0.94);
            border: 1px solid rgba(244, 208, 111, 0.32);
            border-radius: 14px;
            padding: 16px 18px;
            margin-bottom: 8px;
        }
        .signal-pill {
            display: inline-block;
            padding: 4px 11px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 800;
            background: rgba(244, 208, 111, 0.18);
            color: #ffe082;
            border: 1px solid rgba(244, 208, 111, 0.5);
        }
        .dossier-box {
            background: rgba(11, 22, 40, 0.92);
            border-left: 3px solid #f4d06f;
            border-radius: 10px;
            padding: 14px 18px;
            margin-bottom: 10px;
            color: #f1f5f9;
            line-height: 1.55;
        }
        /* Forzar alto contraste en todo el árbol de Streamlit */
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
        .stSelectbox label,
        label {
            color: #f1f5f9 !important;
        }
        [data-testid="stMetricValue"] {
            color: #ffffff !important;
            font-weight: 800 !important;
        }
        /* Botones de navegación y descarga bien visibles a simple vista */
        div.stButton > button,
        div.stDownloadButton > button {
            background-color: #162a4a !important;
            color: #f8fafc !important;
            border: 1px solid rgba(244, 208, 111, 0.45) !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            padding: 0.55rem 0.85rem !important;
            width: 100% !important;
        }
        div.stButton > button:hover,
        div.stDownloadButton > button:hover {
            background-color: #213e6b !important;
            border-color: #f4d06f !important;
            color: #ffffff !important;
        }
        [data-baseweb="select"] > div {
            background-color: #162a4a !important;
            color: #ffffff !important;
            border-color: rgba(244, 208, 111, 0.5) !important;
        }
        .footer-clean {
            margin-top: 28px;
            padding-top: 14px;
            border-top: 1px solid rgba(244, 208, 111, 0.3);
            color: #e2e8f0;
            font-size: 0.88rem;
            text-align: center;
        }
    
/* Fix Streamlit expander contrast in dark mode (Sabermetria IA) */
div[data-testid="stExpander"],
div[data-testid="stExpander"] > details,
div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary > div,
div[data-testid="stExpander"] summary p,
div[data-testid="stExpander"] summary span,
div[data-testid="stExpander"] summary svg,
.streamlit-expanderHeader {
    background-color: #0e1d30 !important;
    color: #f1f5f9 !important;
    fill: #f1f5f9 !important;
    border-color: rgba(148, 163, 184, 0.35) !important;
}
div[data-testid="stExpander"] > details {
    border-radius: 10px !important;
    overflow: hidden !important;
}
div[data-testid="stExpander"] summary:hover,
div[data-testid="stExpander"] summary:focus {
    background-color: #152b47 !important;
    color: #ffffff !important;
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


VISITAS_LOG_FILE = "registro_visitas.csv"
SOLICITUDES_LOG_FILE = "solicitudes_acceso.csv"


def _get_secret_or_env(key: str) -> str:
    try:
        val = str(st.secrets.get(key, "")).strip()
        if val:
            return val
    except Exception:
        pass
    return os.environ.get(key, "").strip()


def _registrar_solicitud_acceso(nombre: str, correo: str, proveedor: str, liga_interes: str, mayor_edad: bool) -> bool:
    cols = ["fecha_hora", "nombre", "correo", "proveedor", "liga_interes", "mayor_edad_18", "estado"]
    if os.path.exists(SOLICITUDES_LOG_FILE):
        try:
            df = pd.read_csv(SOLICITUDES_LOG_FILE)
        except Exception:
            df = pd.DataFrame(columns=cols)
    else:
        df = pd.DataFrame(columns=cols)

    nueva_fila = {
        "fecha_hora": pd.Timestamp.now(tz="America/Caracas").strftime("%Y-%m-%d %H:%M:%S"),
        "nombre": nombre.strip(),
        "correo": correo.strip().lower(),
        "proveedor": proveedor,
        "liga_interes": liga_interes,
        "mayor_edad_18": "SI" if mayor_edad else "NO",
        "estado": "pendiente",
    }
    df = pd.concat([df, pd.DataFrame([nueva_fila])], ignore_index=True)
    try:
        df.to_csv(SOLICITUDES_LOG_FILE, index=False)
        return True
    except Exception:
        return False


def _enviar_notificacion_smtp(nombre: str, correo: str, liga_interes: str, fecha_hora: str) -> tuple[bool, str]:
    smtp_host = _get_secret_or_env("SMTP_HOST") or "smtp.gmail.com"
    smtp_port_raw = _get_secret_or_env("SMTP_PORT") or "587"
    smtp_user = _get_secret_or_env("SMTP_USER")
    smtp_pass = _get_secret_or_env("SMTP_APP_PASSWORD")
    notify_to = _get_secret_or_env("NOTIFY_EMAIL") or smtp_user

    if not smtp_user or not smtp_pass or not notify_to:
        return False, "SMTP no configurado"

    try:
        smtp_port = int(smtp_port_raw)
    except ValueError:
        smtp_port = 587

    msg = EmailMessage()
    msg["Subject"] = f"[Sabermetría IA] Nueva solicitud de acceso privado ({liga_interes})"
    msg["From"] = smtp_user
    msg["To"] = notify_to
    msg.set_content(
        f"Nueva solicitud de acceso privado en Sabermetría IA:\n"
        f"- Fecha/Hora: {fecha_hora}\n"
        f"- Nombre/Alias: {nombre or '—'}\n"
        f"- Correo: {correo}\n"
        f"- Interés: {liga_interes}\n"
        f"- Mayor de edad (+18): SI\n"
    )

    try:
        with smtplib.SMTP(smtp_host, smtp_port, timeout=12) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return True, "Correo enviado"
    except Exception as exc:
        return False, str(exc)


def _enviar_webhook_sheets(payload: dict) -> tuple[bool, str]:
    webhook_url = _get_secret_or_env("WEBHOOK_SOLICITUDES_URL")
    if not webhook_url:
        return False, "Webhook no configurado"

    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            webhook_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            status = resp.getcode()
        if 200 <= status < 300:
            return True, "Registrado en hoja/webhook"
        return False, f"HTTP {status}"
    except Exception as exc:
        return False, str(exc)


def _validar_clave_acceso(clave_ingresada: str) -> bool:
    clave_limpia = clave_ingresada.strip()
    if not clave_limpia:
        return False
    config_claves = _get_secret_or_env("ACCESO_PRIVADO_CLAVES")
    if config_claves:
        claves_validas = [c.strip() for c in config_claves.split(",") if c.strip()]
        return clave_limpia in claves_validas
    return False


def inyectar_ga4_si_configurado():
    ga4_id = ""
    try:
        ga4_id = str(st.secrets.get("GA4_MEASUREMENT_ID", "")).strip()
    except Exception:
        ga4_id = ""
    if not ga4_id:
        ga4_id = os.environ.get("GA4_MEASUREMENT_ID", "").strip()
    if ga4_id.startswith("G-"):
        st.components.v1.html(
            f"""
            <script async src="https://www.googletagmanager.com/gtag/js?id={ga4_id}"></script>
            <script>
              window.dataLayer = window.dataLayer || [];
              function gtag(){{dataLayer.push(arguments);}}
              gtag('js', new Date());
              gtag('config', '{ga4_id}');
            </script>
            """,
            height=0,
        )


inyectar_ga4_si_configurado()


def _leer_log_visitas() -> pd.DataFrame:
    cols = ["fecha", "origen", "visitas"]
    if os.path.exists(VISITAS_LOG_FILE):
        try:
            df = pd.read_csv(VISITAS_LOG_FILE)
            for c in cols:
                if c not in df.columns:
                    df[c] = "" if c != "visitas" else 0
            return df[cols]
        except Exception:
            pass
    return pd.DataFrame(columns=cols)


def registrar_y_obtener_visitas() -> dict:
    hoy_str = pd.Timestamp.now(tz="America/Caracas").strftime("%Y-%m-%d")
    try:
        qp = st.query_params
        utm_src = str(qp.get("utm_source", "")).strip().lower()
        utm_camp = str(qp.get("utm_campaign", "")).strip().lower()
    except Exception:
        utm_src, utm_camp = "", ""

    if utm_src:
        origen = f"{utm_src}_{utm_camp}" if utm_camp else utm_src
    else:
        origen = "directo"

    df = _leer_log_visitas()
    if "visita_registrada_sabermetria" not in st.session_state:
        mask = (df["fecha"].astype(str) == hoy_str) & (df["origen"].astype(str) == origen)
        if mask.any():
            df.loc[mask, "visitas"] = pd.to_numeric(df.loc[mask, "visitas"], errors="coerce").fillna(0).astype(int) + 1
        else:
            df = pd.concat(
                [df, pd.DataFrame([{"fecha": hoy_str, "origen": origen, "visitas": 1}])],
                ignore_index=True,
            )
        try:
            df.to_csv(VISITAS_LOG_FILE, index=False)
        except Exception:
            pass
        st.session_state["visita_registrada_sabermetria"] = True
        st.session_state["origen_sesion_sabermetria"] = origen

    df["visitas"] = pd.to_numeric(df["visitas"], errors="coerce").fillna(0).astype(int)
    total_acum = int(df["visitas"].sum())
    hoy_total = int(df.loc[df["fecha"].astype(str) == hoy_str, "visitas"].sum())
    tiktok_total = int(df.loc[df["origen"].astype(str).str.contains("tiktok", na=False), "visitas"].sum())
    return {
        "total": total_acum,
        "hoy": hoy_total,
        "tiktok": tiktok_total,
        "origen": st.session_state.get("origen_sesion_sabermetria", origen),
        "df": df,
    }

def compute_record(df: pd.DataFrame):
    if df.empty or "juegos" not in df.columns or "aciertos" not in df.columns:
        return 0, 0, 0.0
    j = int(df["juegos"].sum())
    a = int(df["aciertos"].sum())
    pct = round((a / j) * 100, 1) if j > 0 else 0.0
    return a, j, pct


def compute_prev_day_record(df: pd.DataFrame):
    if df.empty or "juegos" not in df.columns or "aciertos" not in df.columns:
        return 0, 0, 0.0, "—"
    df_sorted = df.copy()
    if "fecha" in df_sorted.columns:
        df_sorted = df_sorted.sort_values("fecha", ascending=True).reset_index(drop=True)
    last_row = df_sorted.iloc[-1]
    j = int(last_row.get("juegos", 0) or 0)
    a = int(last_row.get("aciertos", 0) or 0)
    if "efectividad" in last_row and pd.notna(last_row["efectividad"]):
        try:
            pct = round(float(last_row["efectividad"]), 1)
        except Exception:
            pct = round((a / j) * 100, 1) if j > 0 else 0.0
    else:
        pct = round((a / j) * 100, 1) if j > 0 else 0.0
    fecha_str = str(last_row.get("fecha", "—"))
    return a, j, pct, fecha_str


def build_reasoning_report(row: pd.Series, clf_df: pd.DataFrame, chk_df: pd.DataFrame, deporte: str, es: bool) -> str:
    hora = str(row.get("hora", "—"))
    vis = str(row.get("equipo1", ""))
    loc = str(row.get("equipo2", ""))
    gan = str(row.get("ganador", "—"))
    conf = row.get("confianza", "—")
    senal = str(row.get("nivel_senal", "—"))
    dif_net = row.get("diferencia_neta", "—")
    tot_est = row.get("total_estimado", "—")
    margen = row.get("margen_proyectado", "—")

    vis_info = {}
    loc_info = {}
    if not clf_df.empty and "equipo" in clf_df.columns:
        v_match = clf_df[clf_df["equipo"] == vis]
        l_match = clf_df[clf_df["equipo"] == loc]
        if not v_match.empty:
            vis_info = v_match.iloc[0].to_dict()
        if not l_match.empty:
            loc_info = l_match.iloc[0].to_dict()

    nota_chk = ""
    if not chk_df.empty and "partido" in chk_df.columns:
        m_chk = chk_df[chk_df["partido"].astype(str).str.contains(vis, regex=False)]
        if not m_chk.empty:
            nota_chk = str(m_chk.iloc[0].get("estado_verificacion", ""))

    def fmt_team(name: str, info: dict) -> str:
        if not info:
            return f"- {name}: Sin registro detallado en la tabla actual." if es else f"- {name}: Detailed standings record unavailable."
        conf_t = info.get("conferencia", "—")
        pos_t = info.get("pos", "—")
        g_t = info.get("g", "—")
        p_t = info.get("p", "—")
        pct_t = info.get("pct", "—")
        ppg_t = info.get("ppg", "—")
        papg_t = info.get("papg", "—")
        dif_t = info.get("dif", "—")
        racha_t = info.get("racha_5", "—")
        forma_t = info.get("forma", "—")
        if es:
            return (
                f"- {name} (#{pos_t} Conf. {conf_t}): Balance {g_t}-{p_t} ({pct_t} %PG) | "
                f"Ofensiva: {ppg_t} pts/j | Defensa: {papg_t} pts perm./j | Diferencial neto: {dif_t} | "
                f"Forma reciente (últimos 5): {forma_t} ({racha_t})."
            )
        return (
            f"- {name} (#{pos_t} {conf_t} Conf.): Record {g_t}-{p_t} ({pct_t} WIN%) | "
            f"Offense: {ppg_t} PPG | Defense: {papg_t} PAPG | Net Diff: {dif_t} | "
            f"Recent Form (Last 5): {forma_t} ({racha_t})."
        )

    fav_es_visitante = (gan == vis)
    if es:
        contexto_sede = (
            f"{gan} juega como visitante y aun así sostiene la ventaja cuantitativa tras ajustar el factor localía."
            if fav_es_visitante
            else f"{gan} combina su perfil estadístico con la ventaja de localía en esta jornada."
        )
        justificacion_senal = (
            "La señal es AJUSTADA porque el margen proyectado es estrecho; cualquier baja de última hora o variación de ritmo puede inclinar el cierre."
            if str(senal).upper() == "AJUSTADA"
            else f"La señal es {senal}, respaldada por una brecha clara en eficiencia neta y consistencia de resultados recientes."
        )
        lines = [
            f"EXPEDIENTE ANALÍTICO — {'SABERMETRÍA IA'} ({deporte})",
            f"Partido: {vis} @ {loc} | Hora: {hora} VET",
            f"Proyección del Modelo: {gan} | Confianza: {conf}% | Señal: {senal}",
            f"Margen Proyectado: {margen} | Diferencia Neta (Local vs. Visitante): {dif_net} | Total Estimado: {tot_est}",
            "",
            "1. HISTORIAL Y PERFIL ESTADÍSTICO DE LOS EQUIPOS",
            fmt_team(vis, vis_info),
            fmt_team(loc, loc_info),
            "",
            "2. RAZONAMIENTO CUANTITATIVO DE LA PREDICCIÓN",
            f"- Balance de Sede y Eficiencia: {contexto_sede}",
            f"- Ritmo y Producción Combinada: El cruce de promedios ofensivos y defensivos proyecta un total de {tot_est} puntos.",
            f"- Lectura de Riesgo y Calibración: {justificacion_senal}",
        ]
        if nota_chk:
            lines.extend(["", "3. CONTROL PREVIO AL INICIO", f"- {nota_chk}"])
        lines.extend(["", "Fuente: https://sabermetriaia.streamlit.app/"])
        return "\n".join(lines)

    contexto_sede_en = (
        f"{gan} plays on the road yet maintains the quantitative edge even after accounting for home-court/field advantage."
        if fav_es_visitante
        else f"{gan} pairs its statistical profile with home advantage in this matchup."
    )
    justificacion_en = (
        "Signal is TIGHT due to a narrow projected margin; late lineup news or pace swings can decide the finish."
        if str(senal).upper() == "AJUSTADA"
        else f"Signal is {senal}, supported by a clear gap in net efficiency and recent 5-game consistency."
    )
    lines = [
        f"QUANTITATIVE MATCHUP DOSSIER — WINOMETRY AI ({deporte})",
        f"Matchup: {vis} at {loc} | Time: {hora} VET",
        f"Model Projection: {gan} | Confidence: {conf}% | Signal: {senal}",
        f"Projected Margin: {margen} | Net Differential (Home vs. Away): {dif_net} | Estimated Total: {tot_est}",
        "",
        "1. TEAM HISTORY & STATISTICAL PROFILE",
        fmt_team(vis, vis_info),
        fmt_team(loc, loc_info),
        "",
        "2. QUANTITATIVE REASONING BEHIND THE PROJECTION",
        f"- Venue & Net Efficiency Balance: {contexto_sede_en}",
        f"- Pace & Combined Scoring: Cross-referencing offensive and defensive averages projects {tot_est} total points.",
        f"- Calibration & Variance Note: {justificacion_en}",
    ]
    if nota_chk:
        lines.extend(["", "3. PRE-GAME VERIFICATION", f"- {nota_chk}"])
    lines.extend(["", "Source: https://sabermetriaia.streamlit.app/"])
    return "\n".join(lines)


# --- CARGA DE DATOS ---
nba_hist = load_csv_safe("historial_efectividad.csv")
nfl_hist = load_csv_safe("nfl_historial_efectividad.csv")
nba_cart = load_csv_safe("cartelera_juegos.csv")
nfl_cart = load_csv_safe("nfl_cartelera_juegos.csv")
nba_ap = load_csv_safe("apuestas_usa.csv")
nfl_ap = load_csv_safe("nfl_apuestas_usa.csv")
nba_chk = load_csv_safe("checklist_ultimo_minuto.csv")
nfl_chk = load_csv_safe("nfl_checklist_ultimo_minuto.csv")
nba_clf = load_csv_safe("clasificacion_nba.csv")
nfl_clf = load_csv_safe("clasificacion_nfl.csv")
nba_news = load_csv_safe("noticias_analisis.csv")
nfl_news = load_csv_safe("nfl_noticias_analisis.csv")
nba_fig = load_csv_safe("jugadores_destacados.csv")
nfl_fig = load_csv_safe("nfl_jugadores_destacados.csv")

nba_a, nba_j, nba_pct = compute_record(nba_hist)
nfl_a, nfl_j, nfl_pct = compute_record(nfl_hist)

if "seccion_activa" not in st.session_state:
    st.session_state.seccion_activa = "cartelera"
if "acceso_privado_habilitado" not in st.session_state:
    st.session_state.acceso_privado_habilitado = False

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
badge_txt = "MODELO SABERMÉTRICO • MÉTRICAS DE RENDIMIENTO Y PROYECCIONES" if es else "QUANTITATIVE MODEL • PERFORMANCE METRICS & PROJECTIONS"
sub_txt = (
    "Analítica deportiva, eficiencia estadística, diferenciales netos y seguimiento auditado."
    if es
    else "Sports analytics, statistical efficiency, net differentials, and audited tracking."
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
ap_activa = nba_ap if deporte == "NBA" else nfl_ap
clf_activa = nba_clf if deporte == "NBA" else nfl_clf
chk_activa = nba_chk if deporte == "NBA" else nfl_chk
juegos_hoy = len(cart_activa)
top_conf = f"{float(cart_activa['confianza'].max()):.1f}%" if not cart_activa.empty and "confianza" in cart_activa.columns else "—"

hist_activa = nba_hist if deporte == "NBA" else nfl_hist
act_a, act_j, act_pct = (nba_a, nba_j, nba_pct) if deporte == "NBA" else (nfl_a, nfl_j, nfl_pct)
prev_a, prev_j, prev_pct, prev_fecha = compute_prev_day_record(hist_activa)
prev_label_main = f"{prev_a}/{prev_j} ({prev_pct}%)" if prev_j > 0 else "—"
prev_delta_txt = f"{prev_fecha}" if prev_fecha and prev_fecha != "—" else ("Jornada ant." if es else "Prev. slate")

stats_visitas = registrar_y_obtener_visitas()
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric(
        f"Efect. Acumulada ({deporte})" if es else f"Cum. Accuracy ({deporte})",
        f"{act_pct}%" if act_j > 0 else "—",
        f"{act_a}/{act_j}" if act_j > 0 else ("NBA " + f"{nba_pct}%" if deporte == "NBA" else "NFL " + f"{nfl_pct}%"),
    )
with k2:
    st.metric(
        f"Jornada Anterior ({deporte})" if es else f"Previous Slate ({deporte})",
        prev_label_main,
        prev_delta_txt,
    )
with k3:
    st.metric(f"Juegos Hoy ({deporte})" if es else f"{deporte} Slate Today", str(juegos_hoy))
with k4:
    st.metric("Señal Máxima Hoy" if es else "Top Signal Today", top_conf)

# --- CONTADOR PERSISTENTE DE VISITAS, UTM Y ANALÍTICA ---
v_c1, v_c2, v_c3 = st.columns([1, 1, 2])
with v_c1:
    st.metric(
        "Visitas Hoy" if es else "Visits Today",
        str(stats_visitas["hoy"]),
        f"Origen: {stats_visitas['origen']}" if es else f"Source: {stats_visitas['origen']}",
    )
with v_c2:
    st.metric(
        "Acumulado Registrado" if es else "Logged Total",
        str(stats_visitas["total"]),
        f"TikTok UTM: {stats_visitas['tiktok']}",
    )
with v_c3:
    st.caption(
        "Registro persistente por día y origen UTM (?utm_source=tiktok) con soporte listo para Google Analytics 4 (GA4_MEASUREMENT_ID)."
        if es
        else "Persistent daily & UTM source (?utm_source=tiktok) counter with built-in Google Analytics 4 (GA4_MEASUREMENT_ID) support."
    )

# --- BARRA DE SECCIONES VISIBLES A SIMPLE VISTA ---
st.markdown(
    f'<div class="section-banner">{"SECCIONES DE LA APLICACIÓN" if es else "APPLICATION SECTIONS"}</div>',
    unsafe_allow_html=True,
)

secciones = [
    ("cartelera", "Cartelera de Hoy" if es else "Today's Slate"),
    ("figuras", "Figuras Clave" if es else "Key Players"),
    ("clasificaciones", "Clasificaciones" if es else "Standings"),
    ("historial", "Historial Auditado" if es else "Audited History"),
    ("boletin", "Boletín y Notas" if es else "Briefing & Notes"),
    ("acceso_privado", "Acceso Privado" if es else "Private Access"),
]

nav_cols = st.columns(len(secciones))
for idx, (key, label) in enumerate(secciones):
    with nav_cols[idx]:
        activo_prefix = "▶ " if st.session_state.seccion_activa == key else ""
        if st.button(f"{activo_prefix}{label}", key=f"btn_{key}"):
            st.session_state.seccion_activa = key

st.markdown("---")
sec = st.session_state.seccion_activa

# --- SECCIÓN 1: CARTELERA DE HOY + ANÁLISIS PROFUNDO EXPORTABLE ---
if sec == "cartelera":
    st.subheader(f"Cartelera de Hoy — {deporte}" if es else f"Today's Slate — {deporte}")
    if cart_activa.empty:
        st.info(
            "No hay partidos programados hoy en esta liga. Revisa la sección de Apuestas USA o Clasificaciones."
            if es
            else "No games scheduled today for this league. Check USA Lines & Totals or Standings."
        )
    else:
        expedientes_jornada = []
        for idx_g, row in cart_activa.iterrows():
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
                    <p style="margin:0; color:#e2e8f0; font-size:0.9rem;">
                        {"Diferencia neta (Local vs. Visitante)" if es else "Net differential (Home vs. Away)"}: <strong>{dif_net}</strong>
                        &nbsp;|&nbsp;
                        {"Total proyectado" if es else "Projected total"}: <strong>{tot_est}</strong>
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            reporte_txt = build_reasoning_report(row, clf_activa, chk_activa, deporte, es)
            expedientes_jornada.append(reporte_txt)

            exp_label = (
                f"Ver análisis completo del razonamiento y exportar: {vis} @ {loc}"
                if es
                else f"View full reasoning breakdown & export: {vis} at {loc}"
            )
            with st.expander(exp_label, expanded=(idx_g == 0)):
                st.markdown(f'<div class="dossier-box"><pre style="white-space:pre-wrap; font-family:inherit; margin:0; color:#f1f5f9;">{reporte_txt}</pre></div>', unsafe_allow_html=True)
                slug = f"{vis}_{loc}".lower().replace(" ", "_")
                st.download_button(
                    label="Descargar expediente del partido (.txt)" if es else "Download matchup dossier (.txt)",
                    data=reporte_txt.encode("utf-8"),
                    file_name=f"analisis_{deporte.lower()}_{slug}.txt",
                    mime="text/plain",
                    key=f"dl_game_{idx_g}_{deporte}",
                )

        if len(expedientes_jornada) > 1:
            paquete_completo = "\n\n" + ("=" * 60) + "\n\n" + "\n\n".join(expedientes_jornada)
            st.download_button(
                label=f"Descargar todos los análisis de la jornada {deporte} (.txt)" if es else f"Download full {deporte} slate dossiers (.txt)",
                data=paquete_completo.encode("utf-8"),
                file_name=f"jornada_completa_{deporte.lower()}.txt",
                mime="text/plain",
                key=f"dl_all_{deporte}",
            )

        if not chk_activa.empty:
            st.markdown("#### " + ("Verificación Previa al Inicio" if es else "Pre-Game Verification"))
            st.dataframe(chk_activa, use_container_width=True, hide_index=True)

# --- SECCIÓN: FIGURAS CLAVE (TOP 5 POR DEFECTO / EXPANDIBLE A TOP 10) ---
elif sec == "figuras":
    st.subheader(f"Figuras Clave — {deporte}" if es else f"Key Players — {deporte}")
    fig_df = nba_fig if deporte == "NBA" else nfl_fig
    if fig_df.empty:
        st.info(
            "No hay fichas de jugadores cargadas hoy para esta liga."
            if es
            else "No player profiles loaded today for this league."
        )
    else:
        f_c1, f_c2 = st.columns([2, 2])
        with f_c1:
            top_n = st.radio(
                "Alcance del ranking" if es else "Ranking scope",
                ["Top 5", "Top 10"],
                horizontal=True,
                key=f"top_n_{deporte}",
            )
        with f_c2:
            solo_hoy = st.checkbox(
                "Solo jugadores en cartelera de hoy" if es else "Only players in today's slate",
                value=False,
                key=f"solo_hoy_{deporte}",
            )

        df_view = fig_df.sort_values("rank").copy()
        if solo_hoy and "en_cartelera_hoy" in df_view.columns:
            df_view = df_view[df_view["en_cartelera_hoy"].astype(str).str.lower().isin(["sí", "si", "yes", "true", "1"])]

        limite = 5 if top_n == "Top 5" else 10
        df_view = df_view.head(limite)

        if df_view.empty:
            st.info(
                "No hay figuras en la cartelera de hoy con el filtro seleccionado."
                if es
                else "No featured players match today's slate filter."
            )
        else:
            resumen_txt = []
            for _, p_row in df_view.iterrows():
                rk = p_row.get("rank", "—")
                nom = p_row.get("jugador", "")
                eq = p_row.get("equipo", "")
                rol = p_row.get("rol", "")
                dato = p_row.get("dato_clave", "")
                nota = p_row.get("hazana_nota", "")
                imp = p_row.get("impacto_juego", "")
                hoy_tag = " • HOY" if str(p_row.get("en_cartelera_hoy", "")).lower() in ["sí", "si", "yes", "true", "1"] else ""

                st.markdown(
                    f"""
                    <div class="match-card">
                        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
                            <strong>#{rk} &nbsp;|&nbsp; {nom} ({eq} — {rol})</strong>
                            <span class="signal-pill">{dato}{hoy_tag}</span>
                        </div>
                        <p style="margin:8px 0 4px 0; font-size:0.96rem;">
                            {nota}
                        </p>
                        <p style="margin:0; color:#e2e8f0; font-size:0.88rem;">
                            <strong>{"Impacto en el juego" if es else "Game impact"}:</strong> {imp}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                resumen_txt.append(f"#{rk} {nom} ({eq}, {rol}) | {dato} | {nota} | Impacto: {imp}")

            export_fig = "\n".join([
                f"{'FIGURAS CLAVE' if es else 'KEY PLAYERS'} ({deporte} - {top_n})",
                "Fuente: https://sabermetriaia.streamlit.app/",
                "",
                *resumen_txt,
            ])
            st.download_button(
                label=f"Exportar {top_n} de figuras ({deporte}) (.txt)" if es else f"Export {top_n} key players ({deporte}) (.txt)",
                data=export_fig.encode("utf-8"),
                file_name=f"figuras_{deporte.lower()}_{top_n.lower().replace(' ', '')}.txt",
                mime="text/plain",
                key=f"dl_fig_{deporte}_{top_n}_{solo_hoy}",
            )

# --- SECCIÓN PRIVADA: SOLICITUD + +18 + WHATSAPP/GMAIL + CLAVE ---
elif sec == "acceso_privado":
    st.subheader("Acceso Privado — Solicitud y Clave" if es else "Private Access — Request & Key")
    st.markdown(
        """
        <div class="match-card">
            <p style="margin:0; font-size:0.95rem;">
                Completa tu solicitud (+18) para quedar registrado y pedir tu clave de activación por WhatsApp o correo. Si ya tienes una clave vigente, valídala a la derecha.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_izq, col_der = st.columns([1, 1])

    with col_izq:
        st.markdown("#### " + ("1. Solicitar Clave de Acceso" if es else "1. Request Access Key"))

        wa_url = _get_secret_or_env("WHATSAPP_URL")
        if wa_url:
            st.link_button(
                "Solicitar activación rápida por WhatsApp" if es else "Request quick activation on WhatsApp",
                wa_url,
                use_container_width=True,
            )
        else:
            st.caption(
                "Tip: configura WHATSAPP_URL en Secrets para activar el botón directo de WhatsApp."
                if es
                else "Tip: set WHATSAPP_URL in Secrets to enable the direct WhatsApp button."
            )

        with st.form("form_solicitud_acceso", clear_on_submit=True):
            nombre_sol = st.text_input("Nombre o alias" if es else "Name or handle")
            correo_sol = st.text_input("Correo electrónico" if es else "Email address")
            liga_sol = st.selectbox("Interés principal" if es else "Primary interest", ["NBA", "NFL", "NBA + NFL"])
            check_18 = st.checkbox(
                "Confirmo que soy mayor de edad (+18) y acepto el uso informativo de este módulo."
                if es
                else "I confirm I am 18+ and accept the informational use of this module."
            )
            enviar_sol = st.form_submit_button("Enviar solicitud" if es else "Submit request")

            if enviar_sol:
                if not correo_sol.strip() or "@" not in correo_sol:
                    st.warning("Ingresa un correo electrónico válido." if es else "Please enter a valid email address.")
                elif not check_18:
                    st.warning("Debes confirmar que eres mayor de edad (+18)." if es else "You must confirm you are 18+.")
                else:
                    fecha_hora_ve = pd.Timestamp.now(tz="America/Caracas").strftime("%Y-%m-%d %H:%M:%S")
                    guardado = _registrar_solicitud_acceso(
                        nombre=nombre_sol,
                        correo=correo_sol,
                        proveedor="Formulario Web",
                        liga_interes=liga_sol,
                        mayor_edad=check_18,
                    )
                    smtp_ok, smtp_msg = _enviar_notificacion_smtp(
                        nombre=nombre_sol,
                        correo=correo_sol.strip().lower(),
                        liga_interes=liga_sol,
                        fecha_hora=fecha_hora_ve,
                    )
                    wh_ok, wh_msg = _enviar_webhook_sheets(
                        {
                            "fecha_hora": fecha_hora_ve,
                            "nombre": nombre_sol.strip(),
                            "correo": correo_sol.strip().lower(),
                            "liga_interes": liga_sol,
                            "mayor_edad_18": "SI",
                        }
                    )
                    if guardado or smtp_ok or wh_ok:
                        detalles = []
                        if smtp_ok:
                            detalles.append("notificación enviada por correo")
                        if wh_ok:
                            detalles.append("guardada en hoja/webhook")
                        extra = f" ({', '.join(detalles)})." if detalles else " (pendiente de revisión manual; configura SMTP o Webhook en Secrets para avisos automáticos)."
                        st.success(
                            f"Solicitud registrada{extra}"
                            if es
                            else f"Request logged{extra}"
                        )
                    else:
                        st.error("No se pudo registrar la solicitud en este momento." if es else "Unable to log request right now.")

    with col_der:
        st.markdown("#### " + ("2. Ingresar Clave Habilitada" if es else "2. Enter Enabled Key"))
        clave_input = st.text_input(
            "Clave de acceso" if es else "Access key",
            type="password",
            key="input_clave_privada",
        )
        if st.button("Validar clave" if es else "Validate key", key="btn_validar_clave"):
            if _validar_clave_acceso(clave_input):
                st.session_state.acceso_privado_habilitado = True
                st.success("Acceso habilitado para esta sesión." if es else "Access enabled for this session.")
            else:
                st.session_state.acceso_privado_habilitado = False
                st.error("Clave no válida o aún no activada." if es else "Invalid or not yet activated key.")

        if st.session_state.acceso_privado_habilitado:
            if st.button("Cerrar sesión privada" if es else "Lock private view", key="btn_lock_privado"):
                st.session_state.acceso_privado_habilitado = False
                st.rerun()

    if st.session_state.acceso_privado_habilitado:
        st.markdown("---")
        st.subheader(f"Datos Privados — {deporte}" if es else f"Private Data — {deporte}")
        if ap_activa.empty:
            st.info("Sin registros cargados para esta liga." if es else "No records loaded for this league.")
        else:
            for _, row in ap_activa.iterrows():
                hora = row.get("hora", "—")
                vis = row.get("equipo1", "")
                loc = row.get("equipo2", "")
                gan = row.get("ganador", "—")
                spread = row.get("spread", "—")
                tot_ou = row.get("total_ou", "—")
                rec_ou = row.get("recomendacion_ou", "—")
                prob = row.get("probabilidad", "—")

                st.markdown(
                    f"""
                    <div class="match-card">
                        <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
                            <strong>{hora} VET &nbsp;|&nbsp; {vis} @ {loc}</strong>
                            <span class="signal-pill">{"Probabilidad" if es else "Probability"}: {prob}%</span>
                        </div>
                        <p style="margin:8px 0 4px 0; font-size:1.02rem;">
                            <strong>{"Proyección" if es else "Projection"}:</strong> {gan}
                            &nbsp;|&nbsp;
                            <strong>Spread:</strong> {spread}
                        </p>
                        <p style="margin:0; color:#e2e8f0; font-size:0.9rem;">
                            <strong>Total / O-U:</strong> {tot_ou}
                            &nbsp;|&nbsp;
                            <strong>{"Lectura O/U" if es else "O/U lean"}:</strong> {rec_ou}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            st.dataframe(ap_activa, use_container_width=True, hide_index=True)

# --- SECCIÓN 3: CLASIFICACIONES ---
elif sec == "clasificaciones":
    st.subheader(f"Clasificaciones — {deporte}" if es else f"Standings — {deporte}")
    if clf_activa.empty:
        st.info("Clasificación no disponible." if es else "Standings not available.")
    else:
        confs = sorted(clf_activa["conferencia"].dropna().unique().tolist())
        conf_sel = st.selectbox("Conferencia" if es else "Conference", confs)
        vista_df = clf_activa[clf_activa["conferencia"] == conf_sel].sort_values("pos")
        st.dataframe(vista_df, use_container_width=True, hide_index=True)

# --- SECCIÓN 4: HISTORIAL AUDITADO ---
elif sec == "historial":
    st.subheader(f"Historial Auditado — {deporte}" if es else f"Audited History — {deporte}")
    hist_df = nba_hist if deporte == "NBA" else nfl_hist
    if hist_df.empty:
        st.info("Historial no disponible." if es else "History not available.")
    else:
        hist_show = hist_df.sort_values("fecha", ascending=False)
        st.dataframe(hist_show, use_container_width=True, hide_index=True)
        chart_df = hist_df.set_index("fecha")[["efectividad"]]
        st.line_chart(chart_df, height=240)

# --- SECCIÓN 5: BOLETÍN Y NOTAS ---
elif sec == "boletin":
    st.subheader(f"Boletín y Notas — {deporte}" if es else f"Briefing & Notes — {deporte}")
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
