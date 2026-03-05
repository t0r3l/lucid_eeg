"""
.lucid — EEG Attention Tracking Dashboard
Built with Streamlit + Plotly
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import timedelta, date
import calendar as cal_mod
import base64
from pathlib import Path
from PIL import Image

# ─── Page Config ───────────────────────────────────────────
_logo_path = Path(__file__).parent / "lucid_logo.jpeg"
_favicon = Image.open(_logo_path) if _logo_path.exists() else "🧠"
st.set_page_config(
    page_title=".lucid — Attention Dashboard",
    page_icon=_favicon,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Theme Colors ──────────────────────────────────────────
COLORS = {
    "bg_primary": "#0a0e17",
    "bg_card": "#1a2235",
    "bg_input": "#0f1623",
    "border": "#2a3650",
    "text_primary": "#e8ecf4",
    "text_secondary": "#8899b4",
    "text_muted": "#5a6a84",
    "accent": "#63c89c",
    "accent_light": "#6dd49a",
    "accent_dark": "#4ba87e",
    "success": "#6dd49a",
    "warning": "#fdcb6e",
    "danger": "#e17055",
    "info": "#74b9ff",
    "grid": "rgba(42, 54, 80, 0.5)",
}

MONTHS_FR = [
    "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
    "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre",
]
DAYS_FR = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
DAYS_FR_MINI = ["L", "M", "M", "J", "V", "S", "D"]


# ─── Custom CSS ────────────────────────────────────────────
def inject_css():
    logo_path = Path(__file__).parent / "lucid_logo.jpeg"
    logo_b64 = ""
    if logo_path.exists():
        logo_b64 = base64.b64encode(logo_path.read_bytes()).decode()

    accent = COLORS["accent"]
    accent_light = COLORS["accent_light"]
    bg_primary = COLORS["bg_primary"]
    bg_card = COLORS["bg_card"]
    bg_input = COLORS["bg_input"]
    border = COLORS["border"]
    text_primary = COLORS["text_primary"]
    text_secondary = COLORS["text_secondary"]
    text_muted = COLORS["text_muted"]
    success = COLORS["success"]
    danger = COLORS["danger"]
    warning = COLORS["warning"]
    info = COLORS["info"]

    st.markdown(f"""
    <style>
        .stApp {{ background-color: {bg_primary}; }}
        #MainMenu {{visibility: hidden;}}
        header {{visibility: hidden;}}
        footer {{visibility: hidden;}}

        /* Header */
        .lucid-header {{
            display: flex; align-items: center; gap: 16px;
            padding: 20px 0 24px 0;
            border-bottom: 1px solid {border};
            margin-bottom: 24px;
        }}
        .lucid-logo {{ width: 48px; height: 48px; border-radius: 12px; object-fit: cover; }}
        .lucid-brand {{ font-size: 2rem; font-weight: 700; color: #ffffff; letter-spacing: -0.03em; }}
        .new-session-btn {{
            margin-left: auto;
            display: flex; align-items: center; gap: 8px;
            background: {accent}; color: {bg_primary};
            border: none; border-radius: 10px;
            padding: 10px 20px; font-size: 0.9rem; font-weight: 600;
            cursor: pointer; text-decoration: none;
            transition: background 0.2s, box-shadow 0.2s;
        }}
        .new-session-btn:hover {{
            background: {accent_light};
            box-shadow: 0 0 16px rgba(99,200,156,0.35);
        }}
        .new-session-btn img {{
            width: 22px; height: 22px; border-radius: 6px; object-fit: cover;
        }}

        /* KPI cards */
        .kpi-card {{
            background: {bg_card}; border: 1px solid {border};
            border-radius: 14px; padding: 20px; text-align: center;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 20px rgba(99, 200, 156, 0.1);
        }}
        .kpi-label {{
            font-size: 0.72rem; font-weight: 600; text-transform: uppercase;
            letter-spacing: 0.06em; color: {text_muted}; margin-bottom: 6px;
        }}
        .kpi-value {{ font-size: 1.8rem; font-weight: 700; color: {text_primary}; line-height: 1.2; }}
        .kpi-detail {{ font-size: 0.8rem; color: {text_secondary}; margin-top: 4px; }}
        .kpi-value.green {{ color: {success}; }}
        .kpi-value.red {{ color: {danger}; }}
        .kpi-value.orange {{ color: {warning}; }}
        .kpi-value.blue {{ color: {info}; }}
        .kpi-value.accent {{ color: {accent}; }}

        /* Section titles */
        .section-title {{
            font-size: 1.1rem; font-weight: 600; color: {text_primary};
            margin: 8px 0 16px 0; display: flex; align-items: center; gap: 8px;
        }}
        .section-title .icon {{ color: {accent}; }}

        /* Calendar header */
        .cal-hdr {{
            text-align: center; font-size: 0.72rem; font-weight: 700;
            color: {text_muted}; text-transform: uppercase;
            letter-spacing: 0.05em; padding: 6px 0;
        }}
        .cal-hdr-mini {{
            text-align: center; font-size: 0.58rem; font-weight: 700;
            color: {text_muted}; text-transform: uppercase;
            padding: 2px 0;
        }}

        /* ── Calendar button styles (month/week) ── */
        .cal-session-btn > div > button,
        .cal-empty-btn > div > button,
        .cal-selected-btn > div > button,
        .cal-today-btn > div > button,
        .cal-outside-btn > div > button {{
            width: 100% !important;
            min-height: 64px !important;
            height: auto !important;
            border-radius: 10px !important;
            font-size: 0.78rem !important;
            font-weight: 600 !important;
            padding: 6px 2px !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 2px !important;
            white-space: pre-line !important;
            line-height: 1.3 !important;
        }}
        .cal-session-btn > div > button {{
            background: rgba(99,200,156,0.08) !important;
            border: 1.5px solid {accent} !important;
            color: {accent_light} !important;
        }}
        .cal-session-btn > div > button:hover {{
            background: rgba(99,200,156,0.22) !important;
            border-color: {accent_light} !important;
            box-shadow: 0 0 16px rgba(99,200,156,0.25) !important;
        }}
        .cal-empty-btn > div > button {{
            background: {bg_input} !important;
            border: 1px solid {border} !important;
            color: {text_muted} !important;
        }}
        .cal-selected-btn > div > button {{
            background: rgba(99,200,156,0.28) !important;
            border: 2px solid {accent_light} !important;
            color: #fff !important;
            box-shadow: 0 0 20px rgba(99,200,156,0.3) !important;
        }}
        .cal-today-btn.cal-empty-btn > div > button {{
            border-color: {accent} !important;
        }}
        .cal-outside-btn > div > button {{
            opacity: 0.15 !important;
        }}

        /* ── Mini calendar button styles (year) ── */
        .mini-session-btn > div > button,
        .mini-empty-btn > div > button,
        .mini-selected-btn > div > button,
        .mini-outside-btn > div > button {{
            width: 100% !important;
            min-height: 0 !important;
            height: 26px !important;
            border-radius: 5px !important;
            font-size: 0.58rem !important;
            font-weight: 600 !important;
            padding: 0 !important;
            line-height: 1 !important;
        }}
        .mini-session-btn > div > button {{
            background: rgba(99,200,156,0.15) !important;
            border: 1px solid {accent} !important;
            color: {accent_light} !important;
        }}
        .mini-session-btn > div > button:hover {{
            background: rgba(99,200,156,0.35) !important;
            box-shadow: 0 0 10px rgba(99,200,156,0.25) !important;
        }}
        .mini-empty-btn > div > button {{
            background: {bg_input} !important;
            border: 1px solid {border} !important;
            color: {text_muted} !important;
        }}
        .mini-selected-btn > div > button {{
            background: rgba(99,200,156,0.35) !important;
            border: 1.5px solid {accent_light} !important;
            color: #fff !important;
            box-shadow: 0 0 12px rgba(99,200,156,0.3) !important;
        }}
        .mini-outside-btn > div > button {{
            opacity: 0.1 !important;
        }}

        /* Month block title in year view */
        .month-block-title {{
            font-size: 0.82rem;
            font-weight: 600;
            color: {text_secondary};
            margin-bottom: 4px;
            padding-left: 2px;
        }}

        /* Plotly chart */
        .stPlotlyChart {{ border-radius: 12px; overflow: hidden; }}
        [data-testid="stMetricValue"] {{ color: {accent} !important; }}
    </style>
    """, unsafe_allow_html=True)

    # Header
    if logo_b64:
        st.markdown(f"""
        <div class="lucid-header">
            <img src="data:image/jpeg;base64,{logo_b64}" class="lucid-logo" alt="logo">
            <span class="lucid-brand">.lucid</span>
            <a class="new-session-btn" href="#" onclick="return false;">
                <img src="data:image/jpeg;base64,{logo_b64}" alt="">
                Nouvelle session
            </a>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="lucid-header">
            <span class="lucid-brand">.lucid</span>
            <a class="new-session-btn" href="#" onclick="return false;">
                🧠 Nouvelle session
            </a>
        </div>
        """, unsafe_allow_html=True)


# ─── Mock Data Generation ──────────────────────────────────
@st.cache_data
def generate_mock_sessions():
    np.random.seed(42)
    sessions = {}
    today = date.today()
    start_date = today - timedelta(days=420)
    trend_attention = 45.0
    current = start_date

    while current <= today:
        if np.random.random() < 0.6:
            trend_attention += (np.random.random() - 0.45) * 2
            trend_attention = float(np.clip(trend_attention, 20, 90))
            duration_min = int(np.random.randint(15, 60))
            n_samples = duration_min * 4

            attention = np.zeros(n_samples)
            current_att = trend_attention + (np.random.random() - 0.5) * 20
            for i in range(n_samples):
                drift = (np.random.random() - 0.5) * 1.5
                oscillation = np.sin(i / 10) * 5 * np.random.random()
                noise = (np.random.random() - 0.5) * 8
                fatigue = -0.02 * i / n_samples * 10
                current_att += drift + fatigue
                attention[i] = np.clip(current_att + oscillation + noise, 0, 100)

            attention = np.round(attention, 1)
            sessions[current.isoformat()] = {
                "date": current,
                "duration": duration_min,
                "samples": attention.tolist(),
                "times": [i * 15 for i in range(n_samples)],
                "median": round(float(np.median(attention)), 1),
                "mean": round(float(np.mean(attention)), 1),
                "std": round(float(np.std(attention)), 1),
                "max": round(float(np.max(attention)), 1),
                "min": round(float(np.min(attention)), 1),
            }
        current += timedelta(days=1)

    return sessions


# ─── Utility Functions ─────────────────────────────────────
def format_date_fr(d: date) -> str:
    return f"{d.day} {MONTHS_FR[d.month - 1]} {d.year}"


def start_of_week(d: date) -> date:
    return d - timedelta(days=d.weekday())


def get_period_range(period: str, ref_date: date, sessions: dict):
    if period == "Semaine":
        s = start_of_week(ref_date)
        e = s + timedelta(days=6)
        label = f"Semaine du {format_date_fr(s)}"
    elif period == "Mois":
        s = ref_date.replace(day=1)
        last_day = cal_mod.monthrange(ref_date.year, ref_date.month)[1]
        e = ref_date.replace(day=last_day)
        label = f"{MONTHS_FR[ref_date.month - 1]} {ref_date.year}"
    elif period == "Année":
        s = date(ref_date.year, 1, 1)
        e = date(ref_date.year, 12, 31)
        label = str(ref_date.year)
    else:
        all_dates = [v["date"] for v in sessions.values()]
        if all_dates:
            s, e = min(all_dates), max(all_dates)
        else:
            s = e = ref_date
        label = "Toutes les sessions"
    return s, e, label


def get_sessions_in_range(sessions, start, end):
    return sorted(
        [s for s in sessions.values() if start <= s["date"] <= end],
        key=lambda x: x["date"],
    )


def compute_median(values):
    if not values:
        return 0
    s = sorted(values)
    mid = len(s) // 2
    return s[mid] if len(s) % 2 else (s[mid - 1] + s[mid]) / 2


# ─── Interactive Calendar (Week) ──────────────────────────
def render_week_calendar(sessions, week_start, selected_date, key_prefix="wk"):
    """Render exactly 7 day squares for the given week. Returns clicked date or None."""
    today = date.today()
    clicked_date = None

    header_cols = st.columns(7, gap="small")
    for i, d in enumerate(DAYS_FR):
        header_cols[i].markdown(f"<div class='cal-hdr'>{d}</div>", unsafe_allow_html=True)

    cols = st.columns(7, gap="small")
    for di in range(7):
        d = week_start + timedelta(days=di)
        with cols[di]:
            session = sessions.get(d.isoformat())
            is_today = d == today
            is_selected = selected_date and d == selected_date

            if session:
                if is_selected:
                    css = "cal-selected-btn"
                else:
                    css = "cal-session-btn"
                if is_today and not is_selected:
                    css += " cal-today-btn"
                st.markdown(f"<div class='{css}'>", unsafe_allow_html=True)
                if st.button(str(d.day), key=f"{key_prefix}_{di}"):
                    clicked_date = d
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                css = "cal-today-btn cal-empty-btn" if is_today else "cal-empty-btn"
                st.markdown(f"<div class='{css}'>", unsafe_allow_html=True)
                st.button(str(d.day), key=f"{key_prefix}_{di}", disabled=True)
                st.markdown("</div>", unsafe_allow_html=True)

    return clicked_date


# ─── Interactive Calendar (Month) ─────────────────────────
def render_calendar(sessions, year, month, selected_date, key_prefix="cal"):
    """Full-size month calendar with uniform clickable square buttons. Returns clicked date or None."""
    today = date.today()
    c = cal_mod.Calendar(firstweekday=0)
    weeks = c.monthdayscalendar(year, month)
    clicked_date = None

    # Day headers
    header_cols = st.columns(7, gap="small")
    for i, d in enumerate(DAYS_FR):
        header_cols[i].markdown(f"<div class='cal-hdr'>{d}</div>", unsafe_allow_html=True)

    # Day cells — all show just the day number for uniform height
    for wi, week in enumerate(weeks):
        cols = st.columns(7, gap="small")
        for di, day_num in enumerate(week):
            with cols[di]:
                if day_num == 0:
                    st.markdown("<div class='cal-outside-btn'>", unsafe_allow_html=True)
                    st.button("·", key=f"{key_prefix}_e{wi}{di}", disabled=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    d = date(year, month, day_num)
                    session = sessions.get(d.isoformat())
                    is_today = d == today
                    is_selected = selected_date and d == selected_date

                    if session:
                        if is_selected:
                            css = "cal-selected-btn"
                        else:
                            css = "cal-session-btn"
                        if is_today and not is_selected:
                            css += " cal-today-btn"
                        st.markdown(f"<div class='{css}'>", unsafe_allow_html=True)
                        if st.button(str(day_num), key=f"{key_prefix}_{wi}{di}"):
                            clicked_date = d
                        st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        css = "cal-today-btn cal-empty-btn" if is_today else "cal-empty-btn"
                        st.markdown(f"<div class='{css}'>", unsafe_allow_html=True)
                        st.button(str(day_num), key=f"{key_prefix}_{wi}{di}", disabled=True)
                        st.markdown("</div>", unsafe_allow_html=True)

    return clicked_date


# ─── Mini Calendar for Year View ──────────────────────────
def render_mini_calendar(sessions, year, month, selected_date, key_prefix="mini"):
    """Compact month calendar for year view. Returns clicked date or None."""
    c = cal_mod.Calendar(firstweekday=0)
    weeks = c.monthdayscalendar(year, month)
    clicked_date = None

    st.markdown(f"<div class='month-block-title'>{MONTHS_FR[month - 1]}</div>",
                unsafe_allow_html=True)

    # Mini headers
    hdr_cols = st.columns(7, gap="small")
    for i, d in enumerate(DAYS_FR_MINI):
        hdr_cols[i].markdown(f"<div class='cal-hdr-mini'>{d}</div>", unsafe_allow_html=True)

    for wi, week in enumerate(weeks):
        cols = st.columns(7, gap="small")
        for di, day_num in enumerate(week):
            with cols[di]:
                if day_num == 0:
                    st.markdown("<div class='mini-outside-btn'>", unsafe_allow_html=True)
                    st.button("·", key=f"{key_prefix}_e{wi}{di}", disabled=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    d = date(year, month, day_num)
                    session = sessions.get(d.isoformat())
                    is_selected = selected_date and d == selected_date

                    if session:
                        if is_selected:
                            css = "mini-selected-btn"
                        else:
                            css = "mini-session-btn"
                        st.markdown(f"<div class='{css}'>", unsafe_allow_html=True)
                        if st.button(str(day_num), key=f"{key_prefix}_{wi}{di}"):
                            clicked_date = d
                        st.markdown("</div>", unsafe_allow_html=True)
                    else:
                        st.markdown("<div class='mini-empty-btn'>", unsafe_allow_html=True)
                        st.button(str(day_num), key=f"{key_prefix}_{wi}{di}", disabled=True)
                        st.markdown("</div>", unsafe_allow_html=True)

    return clicked_date


# ─── Total Interactive Grid (Scatter + Range Slider) ──────
def create_total_grid(sessions):
    """Interactive scatter grid with horizontal range slider.
    Each session is a clickable square marker; customdata holds ISO dates."""
    all_sessions = sorted(sessions.values(), key=lambda s: s["date"])

    if not all_sessions:
        fig = go.Figure()
        fig.update_layout(paper_bgcolor=COLORS["bg_card"], plot_bgcolor=COLORS["bg_card"], height=100)
        fig.add_annotation(text="Aucune session", xref="paper", yref="paper",
                           x=0.5, y=0.5, showarrow=False,
                           font=dict(color=COLORS["text_muted"], size=14))
        return fig

    first = all_sessions[0]["date"]
    last = all_sessions[-1]["date"]
    first_monday = first - timedelta(days=first.weekday())
    max_week = (last - first_monday).days // 7 + 1

    # Separate session days (clickable) from empty days (background)
    sess_x, sess_y, sess_colors, sess_texts, sess_cd = [], [], [], [], []
    empty_x, empty_y, empty_texts = [], [], []

    current = first
    while current <= last:
        week_idx = (current - first_monday).days // 7
        dow = current.weekday()
        session = sessions.get(current.isoformat())

        if session:
            sess_x.append(week_idx)
            sess_y.append(dow)
            med = session["median"]
            alpha = max(0.20, min(1.0, med / 100))
            sess_colors.append(f"rgba(99,200,156,{alpha:.2f})")
            sess_texts.append(
                f"{format_date_fr(current)}<br>"
                f"Concentration: {round(med)}%<br>"
                f"Durée: {session['duration']} min"
            )
            sess_cd.append(current.isoformat())
        else:
            empty_x.append(week_idx)
            empty_y.append(dow)
            empty_texts.append(format_date_fr(current))

        current += timedelta(days=1)

    fig = go.Figure()

    # Empty days (non-interactive background squares)
    if empty_x:
        fig.add_trace(go.Scatter(
            x=empty_x, y=empty_y, mode="markers",
            marker=dict(symbol="square", size=13,
                        color="rgba(42,54,80,0.25)", line=dict(width=0)),
            text=empty_texts, hoverinfo="text",
            showlegend=False, name="",
        ))

    # Session days (clickable squares)
    fig.add_trace(go.Scatter(
        x=sess_x, y=sess_y, mode="markers",
        marker=dict(symbol="square", size=13,
                    color=sess_colors,
                    line=dict(width=1, color="rgba(99,200,156,0.4)")),
        text=sess_texts, hoverinfo="text",
        customdata=sess_cd,
        showlegend=False, name="Sessions",
    ))

    # Month labels on x-axis
    month_positions, month_labels = [], []
    cur = date(first.year, first.month, 1)
    while cur <= last:
        week_idx = (cur - first_monday).days // 7
        lbl = MONTHS_FR[cur.month - 1][:3]
        if cur.month == 1:
            lbl += f" {cur.year}"
        month_positions.append(week_idx)
        month_labels.append(lbl)
        m = cur.month + 1 if cur.month < 12 else 1
        y = cur.year if cur.month < 12 else cur.year + 1
        cur = date(y, m, 1)

    visible_weeks = min(30, max_week)
    text_muted = COLORS["text_muted"]

    fig.update_layout(
        paper_bgcolor=COLORS["bg_card"],
        plot_bgcolor=COLORS["bg_card"],
        font=dict(family="Inter, sans-serif", color=COLORS["text_secondary"]),
        height=300,
        margin=dict(l=40, r=20, t=10, b=10),
        dragmode=False,
        yaxis=dict(
            tickvals=list(range(7)), ticktext=DAYS_FR,
            tickfont=dict(size=10, color=text_muted),
            autorange="reversed", showgrid=False,
            fixedrange=True,
        ),
        xaxis=dict(
            tickvals=month_positions, ticktext=month_labels,
            tickfont=dict(size=9, color=text_muted),
            showgrid=False,
            range=[max(0, max_week - visible_weeks) - 0.5, max_week + 0.5],
            rangeslider=dict(
                visible=True,
                thickness=0.12,
                bgcolor=COLORS["bg_input"],
                bordercolor=COLORS["border"],
                borderwidth=1,
            ),
        ),
    )

    return fig


# ─── Plotly Chart Helpers ──────────────────────────────────
CHART_LAYOUT = dict(
    paper_bgcolor=COLORS["bg_card"],
    plot_bgcolor=COLORS["bg_card"],
    font=dict(family="Inter, sans-serif", color=COLORS["text_secondary"], size=12),
    margin=dict(l=50, r=20, t=40, b=50),
    xaxis=dict(gridcolor=COLORS["grid"], zerolinecolor=COLORS["grid"],
               title_font=dict(color=COLORS["text_muted"]),
               tickfont=dict(color=COLORS["text_muted"], size=10)),
    yaxis=dict(gridcolor=COLORS["grid"], zerolinecolor=COLORS["grid"],
               title_font=dict(color=COLORS["text_muted"]),
               tickfont=dict(color=COLORS["text_muted"], size=10)),
    legend=dict(font=dict(color=COLORS["text_secondary"], size=11), bgcolor="rgba(0,0,0,0)"),
    hoverlabel=dict(bgcolor=COLORS["bg_card"], bordercolor=COLORS["border"],
                    font=dict(color=COLORS["text_primary"])),
)


def create_session_chart(session):
    times = session["times"]
    attention = session["samples"]
    labels = [f"{t // 60}:{t % 60:02d}" for t in times]
    att_arr = np.array(attention)
    moving_avg = pd.Series(att_arr).rolling(window=8, center=True, min_periods=1).mean().values

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=labels, y=attention, mode="lines", name="Attention (brut)",
        line=dict(color="rgba(99,200,156,0.25)", width=1),
        fill="tozeroy", fillcolor="rgba(99,200,156,0.05)",
        hovertemplate="%{y:.1f}%<extra>Brut</extra>",
    ))
    fig.add_trace(go.Scatter(
        x=labels, y=moving_avg, mode="lines", name="Attention (lissé)",
        line=dict(color=COLORS["accent_light"], width=2.5),
        hovertemplate="%{y:.1f}%<extra>Lissé</extra>",
    ))
    med_str = str(session["median"])
    fig.add_trace(go.Scatter(
        x=[labels[0], labels[-1]], y=[session["median"], session["median"]],
        mode="lines", name=f"Médiane ({med_str}%)",
        line=dict(color=COLORS["info"], width=1.5, dash="dash"),
        hovertemplate=f"{med_str}%<extra>Médiane</extra>",
    ))
    fig.update_layout(**CHART_LAYOUT, height=350,
                      xaxis_title="Temps (min:sec)",
                      yaxis_title="Niveau d'attention (%)",
                      yaxis_range=[0, 100], yaxis_ticksuffix="%")
    return fig


def create_trend_chart(period_sessions):
    if not period_sessions:
        fig = go.Figure()
        fig.update_layout(**CHART_LAYOUT, height=300)
        fig.add_annotation(text="Aucune donnée pour cette période",
                           xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
                           font=dict(color=COLORS["text_muted"], size=14))
        return fig

    dates = [s["date"].strftime("%d/%m/%Y") for s in period_sessions]
    medians = [s["median"] for s in period_sessions]
    global_med = compute_median(medians)
    bar_colors = []
    for m in medians:
        if m >= 70:
            bar_colors.append(COLORS["success"])
        elif m >= 50:
            bar_colors.append(COLORS["accent"])
        elif m >= 30:
            bar_colors.append(COLORS["warning"])
        else:
            bar_colors.append(COLORS["danger"])

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=dates, y=medians, name="Concentration médiane (%)",
        marker=dict(color=bar_colors, line=dict(width=0), cornerradius=4),
        hovertemplate="%{x}<br>%{y:.1f}%<extra></extra>",
    ))
    gm = f"{global_med:.1f}"
    fig.add_trace(go.Scatter(
        x=[dates[0], dates[-1]], y=[global_med, global_med],
        mode="lines", name=f"Médiane période ({gm}%)",
        line=dict(color="rgba(109,212,154,0.6)", width=2, dash="dash"),
        hovertemplate=f"{gm}%<extra>Médiane période</extra>",
    ))
    fig.update_layout(**CHART_LAYOUT, height=300,
                      xaxis_title="Sessions", yaxis_title="Concentration médiane (%)",
                      yaxis_range=[0, 100], yaxis_ticksuffix="%", bargap=0.3)
    return fig


# ─── KPI Card ─────────────────────────────────────────────
def kpi_card(label, value, detail="", color_class=""):
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value {color_class}">{value}</div>
        <div class="kpi-detail">{detail}</div>
    </div>
    """, unsafe_allow_html=True)


# ─── Main App ─────────────────────────────────────────────
def main():
    inject_css()
    sessions = generate_mock_sessions()

    if "ref_date" not in st.session_state:
        st.session_state.ref_date = date.today()
    if "selected_session_key" not in st.session_state:
        st.session_state.selected_session_key = None

    # ── Period Selector ──
    period_options = ["Semaine", "Mois", "Année", "Total"]
    cols_period = st.columns([3, 1, 1])

    with cols_period[0]:
        period = st.radio("Période", period_options, index=1, horizontal=True,
                          label_visibility="collapsed")

    ref_date = st.session_state.ref_date

    with cols_period[1]:
        if period != "Total":
            if st.button("◀ Précédent", use_container_width=True):
                if period == "Semaine":
                    st.session_state.ref_date -= timedelta(weeks=1)
                elif period == "Mois":
                    m = ref_date.month - 1 or 12
                    y = ref_date.year if ref_date.month > 1 else ref_date.year - 1
                    st.session_state.ref_date = ref_date.replace(year=y, month=m, day=1)
                elif period == "Année":
                    st.session_state.ref_date = ref_date.replace(year=ref_date.year - 1)
                st.session_state.selected_session_key = None
                st.rerun()

    with cols_period[2]:
        if period != "Total":
            if st.button("Suivant ▶", use_container_width=True):
                if period == "Semaine":
                    st.session_state.ref_date += timedelta(weeks=1)
                elif period == "Mois":
                    m = ref_date.month + 1 if ref_date.month < 12 else 1
                    y = ref_date.year if ref_date.month < 12 else ref_date.year + 1
                    st.session_state.ref_date = ref_date.replace(year=y, month=m, day=1)
                elif period == "Année":
                    st.session_state.ref_date = ref_date.replace(year=ref_date.year + 1)
                st.session_state.selected_session_key = None
                st.rerun()

    ref_date = st.session_state.ref_date
    start, end, period_label = get_period_range(period, ref_date, sessions)

    text_primary = COLORS["text_primary"]
    st.markdown(
        f"<p style='text-align:center;font-size:1.1rem;font-weight:600;"
        f"color:{text_primary};margin:8px 0 20px;'>{period_label}</p>",
        unsafe_allow_html=True,
    )

    # ── Calendar Section ──
    st.markdown(
        '<div class="section-title"><span class="icon">📅</span> Calendrier des sessions</div>',
        unsafe_allow_html=True,
    )

    selected_session = None
    selected_key = st.session_state.selected_session_key
    selected_date = date.fromisoformat(selected_key) if selected_key else None

    if period == "Semaine":
        ws = start_of_week(ref_date)
        clicked = render_week_calendar(
            sessions, ws, selected_date,
            key_prefix=f"w{ws.isoformat()}"
        )
        if clicked and clicked.isoformat() in sessions:
            st.session_state.selected_session_key = clicked.isoformat()
            st.rerun()

        if selected_key and selected_key in sessions:
            selected_session = sessions[selected_key]

    elif period == "Mois":
        cal_year, cal_month = ref_date.year, ref_date.month

        clicked = render_calendar(
            sessions, cal_year, cal_month, selected_date,
            key_prefix=f"c{cal_year}{cal_month}"
        )
        if clicked and clicked.isoformat() in sessions:
            st.session_state.selected_session_key = clicked.isoformat()
            st.rerun()

        if selected_key and selected_key in sessions:
            selected_session = sessions[selected_key]

    elif period == "Année":
        # 12 mini calendars in a 4×3 grid
        clicked_year = None
        for row in range(3):
            row_cols = st.columns(4, gap="medium")
            for col_idx in range(4):
                month = row * 4 + col_idx + 1
                with row_cols[col_idx]:
                    clicked = render_mini_calendar(
                        sessions, ref_date.year, month, selected_date,
                        key_prefix=f"y{ref_date.year}m{month}"
                    )
                    if clicked:
                        clicked_year = clicked

        if clicked_year and clicked_year.isoformat() in sessions:
            st.session_state.selected_session_key = clicked_year.isoformat()
            st.rerun()

        if selected_key and selected_key in sessions:
            selected_session = sessions[selected_key]

    else:  # Total — interactive grid with horizontal slider
        fig_total = create_total_grid(sessions)
        event = st.plotly_chart(
            fig_total, width="stretch",
            config={"displayModeBar": False, "scrollZoom": False},
            on_select="rerun",
            selection_mode="points",
            key="total_grid",
        )

        # Handle click on a session square
        if event and event.selection and event.selection.points:
            for pt in event.selection.points:
                cd = pt.get("customdata")
                if isinstance(cd, list):
                    cd = cd[0] if cd else None
                if cd and cd in sessions:
                    if st.session_state.selected_session_key != cd:
                        st.session_state.selected_session_key = cd
                        st.rerun()
                    break

        if selected_key and selected_key in sessions:
            selected_session = sessions[selected_key]

    # ── Session Detail Graph ──
    if selected_session:
        st.markdown("---")
        sess_title = format_date_fr(selected_session["date"])
        sess_dur = selected_session["duration"]
        st.markdown(
            f'<div class="section-title"><span class="icon">📈</span> '
            f'Session du {sess_title} — {sess_dur} min</div>',
            unsafe_allow_html=True,
        )
        fig = create_session_chart(selected_session)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

        mc = st.columns(5)
        with mc[0]:
            kpi_card("Médiane", f"{selected_session['median']}%", "", "accent")
        with mc[1]:
            kpi_card("Moyenne", f"{selected_session['mean']}%")
        with mc[2]:
            kpi_card("Maximum", f"{selected_session['max']}%", "", "green")
        with mc[3]:
            kpi_card("Minimum", f"{selected_session['min']}%", "", "red")
        with mc[4]:
            kpi_card("Écart-type", f"{selected_session['std']}")

    # ── Period Metrics Dashboard ──
    st.markdown("---")
    st.markdown(
        '<div class="section-title"><span class="icon">📊</span> Métriques de la période</div>',
        unsafe_allow_html=True,
    )

    period_sessions = get_sessions_in_range(sessions, start, end)
    if not period_sessions:
        st.info("Aucune session pour cette période.")
    else:
        medians = [s["median"] for s in period_sessions]
        first_med = period_sessions[0]["median"]
        last_med = period_sessions[-1]["median"]
        trend_diff = last_med - first_med
        trend_pct = ((trend_diff / first_med) * 100) if first_med > 0 else 0
        best = max(period_sessions, key=lambda s: s["median"])
        worst = min(period_sessions, key=lambda s: s["median"])
        med_val = compute_median(medians)
        mean_val = sum(medians) / len(medians)
        std_val = (sum((m - mean_val) ** 2 for m in medians) / len(medians)) ** 0.5

        c1, c2, c3 = st.columns(3)
        with c1:
            trend_color = "green" if trend_diff >= 0 else "red"
            trend_sign = "+" if trend_diff >= 0 else ""
            trend_icon = "📈" if trend_diff >= 0 else "📉"
            kpi_card(f"{trend_icon} Tendance de concentration",
                     f"{trend_sign}{trend_pct:.1f}%",
                     f"{round(first_med)}% → {round(last_med)}%", trend_color)
        with c2:
            kpi_card("🏆 Meilleure session", f"{round(best['median'])}%",
                     format_date_fr(best["date"]), "green")
        with c3:
            kpi_card("⬇ Plus mauvaise session", f"{round(worst['median'])}%",
                     format_date_fr(worst["date"]), "red")

        c4, c5, c6 = st.columns(3)
        with c4:
            kpi_card("📏 Médiane", f"{med_val:.1f}%", "", "accent")
        with c5:
            kpi_card("📐 Moyenne", f"{mean_val:.1f}%", "", "orange")
        with c6:
            kpi_card("📊 Écart-type", f"{std_val:.1f}", "", "blue")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            '<div class="section-title"><span class="icon">📉</span> '
            'Évolution de la concentration médiane par session</div>',
            unsafe_allow_html=True,
        )
        fig_trend = create_trend_chart(period_sessions)
        st.plotly_chart(fig_trend, width="stretch", config={"displayModeBar": False})

    # Footer
    footer_muted = COLORS["text_muted"]
    footer_border = COLORS["border"]
    st.markdown(
        f"<p style='text-align:center;color:{footer_muted};font-size:0.8rem;"
        f"margin-top:3rem;padding:1rem;border-top:1px solid {footer_border};'>"
        f".lucid Dashboard © 2026 — Données simulées à des fins de démonstration</p>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
