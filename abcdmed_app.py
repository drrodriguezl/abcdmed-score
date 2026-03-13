import streamlit as st
import math

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ABCDMed Score",
    page_icon="🫁",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0d1117;
    color: #e6edf3;
}

.main .block-container {
    padding: 2.5rem 2rem 4rem 2rem;
    max-width: 680px;
}

h1.title {
    font-family: 'DM Serif Display', serif;
    font-size: 2.6rem;
    line-height: 1.1;
    color: #e6edf3;
    margin-bottom: 0.2rem;
}

.subtitle {
    color: #8b949e;
    font-size: 0.95rem;
    margin-bottom: 2rem;
    font-weight: 300;
}

.section-label {
    font-size: 0.72rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #58a6ff;
    font-weight: 600;
    margin-bottom: 0.6rem;
    margin-top: 1.6rem;
}

/* Input overrides */
label { color: #c9d1d9 !important; font-size: 0.93rem !important; }
.stSlider > div { padding-top: 0.2rem; }

/* Risk card */
.risk-card {
    border-radius: 12px;
    padding: 1.6rem 2rem;
    margin-top: 2rem;
    border: 1px solid;
    animation: fadeUp 0.4s ease;
}
.risk-low    { background: #0d2818; border-color: #238636; }
.risk-mod    { background: #1a2a0d; border-color: #3fb950; }
.risk-high   { background: #2d1e00; border-color: #d29922; }
.risk-vhigh  { background: #2d0e0e; border-color: #f85149; }

.risk-label {
    font-family: 'DM Serif Display', serif;
    font-size: 1.7rem;
    margin-bottom: 0.3rem;
}
.risk-prob {
    font-size: 3rem;
    font-weight: 600;
    letter-spacing: -0.03em;
    line-height: 1;
}
.risk-desc {
    font-size: 0.88rem;
    color: #8b949e;
    margin-top: 0.6rem;
    line-height: 1.5;
}
.eq-box {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 0.8rem 1.2rem;
    font-size: 0.78rem;
    color: #8b949e;
    font-family: 'DM Sans', monospace;
    margin-top: 2.2rem;
    line-height: 1.7;
}
.eq-box span { color: #79c0ff; }
.citation {
    font-size: 0.72rem;
    color: #484f58;
    margin-top: 2rem;
    line-height: 1.6;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown('<h1 class="title">ABCDMed Score</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Predicción de falla de extubación en UCI · '
    'Rodríguez-Lima et al., <em>Neth J Crit Care</em> 2022</p>',
    unsafe_allow_html=True,
)

# ── Inputs ────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">A — Acid-base status</div>', unsafe_allow_html=True)
ph = st.slider("pH arterial", min_value=7.00, max_value=7.70, value=7.40, step=0.01,
               help="Se transforma internamente como exp(pH)")

st.markdown('<div class="section-label">B — Breathing index (RSBI)</div>', unsafe_allow_html=True)
rsbi = st.slider("RSBI (resp/min/L)", min_value=0, max_value=150, value=36, step=1,
                 help="Índice de respiración superficial rápida: FR / VT(L)")

st.markdown('<div class="section-label">C — Cough effectiveness</div>', unsafe_allow_html=True)
cough = st.radio("¿Tos efectiva?", ["Sí", "No"], horizontal=True,
                 help="Tos audible con fuerza suficiente para expulsar secreciones")

st.markdown('<div class="section-label">D — Death probability</div>', unsafe_allow_html=True)
prob_death = st.slider("Probabilidad de muerte % (APACHE II o EuroSCORE II)",
                       min_value=0, max_value=100, value=16, step=1)

st.markdown('<div class="section-label">Med — Patient type</div>', unsafe_allow_html=True)
patient_type = st.radio("Tipo de paciente", ["Médico", "Quirúrgico"], horizontal=True)

# ── Calculation ───────────────────────────────────────────────────────────────
cough_val   = 1 if cough == "Sí" else 0
medical_val = 1 if patient_type == "Médico" else 0

logit = (
    -6.6
    + rsbi * 0.0175
    + math.exp(ph) * 0.0022
    - 1.2733 * cough_val
    + prob_death * 0.0110
    + 0.3873 * medical_val
)
prob_ef = 1 / (1 + math.exp(-logit))
prob_pct = prob_ef * 100

# ABCDMed integer score (from Table 5)
def get_ph_score(pH):
    if pH <= 7.250: return 0.0
    elif pH <= 7.30: return 1.7
    elif pH <= 7.35: return 3.5
    elif pH <= 7.40: return 5.4
    elif pH <= 7.45: return 7.4
    elif pH <= 7.50: return 9.5
    elif pH <= 7.55: return 11.7
    else: return 14.0

def get_rsbi_score(rsbi):
    if rsbi <= 19: return 0
    elif rsbi <= 29: return 1.5
    elif rsbi <= 39: return 3.0
    elif rsbi <= 49: return 4.5
    elif rsbi <= 59: return 6.25
    elif rsbi <= 69: return 8.0
    elif rsbi <= 79: return 9.5
    elif rsbi <= 89: return 11.0
    elif rsbi <= 99: return 12.75
    else: return 14.25

def get_death_score(p):
    if p <= 10: return 0
    elif p <= 20: return 1.0
    elif p <= 30: return 2.25
    elif p <= 40: return 3.25
    elif p <= 50: return 4.5
    elif p <= 60: return 5.5
    elif p <= 70: return 6.5
    elif p <= 80: return 7.75
    else: return 8.75

score = (
    get_ph_score(ph)
    + get_rsbi_score(rsbi)
    + (-11.5 if cough_val == 1 else 0)
    + get_death_score(prob_death)
    + (3.5 if medical_val == 1 else 0)
)

# Risk category
if score <= 0:
    risk_class = "risk-low"
    risk_label = "Riesgo Bajo"
    risk_color = "#3fb950"
    obs_range  = "Incidencia observada: 4.1%"
elif score <= 4.5:
    risk_class = "risk-mod"
    risk_label = "Riesgo Moderado"
    risk_color = "#56d364"
    obs_range  = "Incidencia observada: 8.1%"
elif score <= 9.0:
    risk_class = "risk-high"
    risk_label = "Riesgo Alto"
    risk_color = "#e3b341"
    obs_range  = "Incidencia observada: 11.5%"
else:
    risk_class = "risk-vhigh"
    risk_label = "Riesgo Muy Alto"
    risk_color = "#f85149"
    obs_range  = "Incidencia observada: 22.7%"

rec_map = {
    "risk-low":   "Avanzar con la extubación es razonable.",
    "risk-mod":   "Avanzar con precaución; considerar VNI profiláctica.",
    "risk-high":  "Evaluar factores corregibles antes de extubar.",
    "risk-vhigh": "Evitar extubación; optimizar condición del paciente.",
}

# ── Result card ───────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="risk-card {risk_class}">
  <div class="risk-label" style="color:{risk_color}">{risk_label}</div>
  <div class="risk-prob" style="color:{risk_color}">{prob_pct:.1f}%</div>
  <div style="color:#8b949e; font-size:0.85rem; margin-top:0.3rem">
      Probabilidad estimada de falla de extubación &nbsp;·&nbsp; Score: <strong style="color:{risk_color}">{score:.1f} pts</strong>
  </div>
  <hr style="border-color:#30363d; margin: 0.9rem 0;">
  <div style="font-size:0.9rem; color:#c9d1d9">
      <strong>Recomendación:</strong> {rec_map[risk_class]}
  </div>
  <div class="risk-desc">{obs_range} en la cohorte de derivación (n=800, Méderi 2017–2019)</div>
</div>
""", unsafe_allow_html=True)

# ── Equation box ──────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="eq-box">
  <strong style="color:#c9d1d9">Ecuación shrunk (Ecuación 1):</strong><br>
  P(FE) = 1 / [1 + exp(–(<span>–6.6</span>
    + RSBI×<span>0.0175</span>
    + exp(pH)×<span>0.0022</span>
    – <span>1.2733</span>×tos_efectiva
    + P_muerte×<span>0.0110</span>
    + <span>0.3873</span>×pac_médico))]<br><br>
  <strong style="color:#c9d1d9">Valores ingresados:</strong><br>
  pH = {ph} &nbsp;→&nbsp; exp(pH) = {math.exp(ph):.4f}<br>
  RSBI = {rsbi} &nbsp;·&nbsp; Tos efectiva = {cough} &nbsp;·&nbsp;
  P_muerte = {prob_death}% &nbsp;·&nbsp; {patient_type}<br>
  <strong>Logit = {logit:.4f} &nbsp;→&nbsp; P = {prob_pct:.2f}%</strong>
</div>
""", unsafe_allow_html=True)

# ── Score table reference ─────────────────────────────────────────────────────
with st.expander("Ver tabla de puntuación ABCDMed (Tabla 5)"):
    st.markdown("""
| Variable | Rango | Puntos |
|---|---|---|
| **pH** | ≤7.250 | 0 ⚠️ |
| | 7.251–7.30 | 1.7 |
| | 7.301–7.35 | 3.5 |
| | 7.351–7.40 | 5.4 |
| | 7.401–7.45 | 7.4 |
| | 7.451–7.50 | 9.5 |
| | 7.511–7.55 | 11.7 |
| | 7.551–7.60 | 14.0 |
| **RSBI** | ≤19 | 0 |
| | 20–29 | 1.5 |
| | 30–39 | 3.0 |
| | 40–49 | 4.5 |
| | 50–59 | 6.25 |
| | 60–69 | 8.0 |
| | 70–79 | 9.5 |
| | 80–89 | 11.0 |
| | 90–99 | 12.75 |
| | ≥100 | 14.25 |
| **Tos efectiva** | Sí | −11.5 |
| **P. muerte** | ≤10% | 0 |
| | 10.1–20% | 1.0 |
| | 20.1–30% | 2.25 |
| | 30.1–40% | 3.25 |
| | 40.1–50% | 4.5 |
| | 50.1–60% | 5.5 |
| | 60.1–70% | 6.5 |
| | 70.1–80% | 7.75 |
| | >80.1% | 8.75 |
| **Paciente médico** | Sí | 3.5 |

**Grupos de riesgo:** Bajo ≤0 · Moderado 0.1–4.5 · Alto 4.6–9.0 · Muy alto >9.1
    """)

# ── Footer / citation ─────────────────────────────────────────────────────────
st.markdown("""
<div class="citation">
⚠️ Esta herramienta es de apoyo clínico. No reemplaza el juicio del médico tratante.<br>
La decisión de extubación debe integrar evaluación clínica individualizada.<br><br>
<strong>Citar como:</strong> Rodríguez-Lima DR, Navarrete Aldana N, et al. Derivation and validation of the ABCDMed 
clinical score to estimate the probability of extubation failure in intensive care units. 
<em>Neth J Crit Care.</em> 2022;30:58–66. · 
AUC 0.695 (bootstrap) · Brier 0.091 · n=800 pacientes · Hospital Universitario Mayor Méderi, Bogotá
</div>
""", unsafe_allow_html=True)
