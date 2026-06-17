"""
Kenya Institutions Mapping Dashboard
─────────────────────────────────────
A professional Streamlit dashboard mapping training institutions across Kenya.
Run: streamlit run app.py
"""

import os
import io
import sys

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from streamlit_folium import st_folium

# ─── Path setup ───────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from utils.data_loader import load_data, get_kpi_stats, get_data_quality
from utils.map_utils import build_cluster_map, build_heat_map

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Kenya Institutions Mapping Dashboard",
    page_icon="🇰🇪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Kenya-themed palette ─────────────────────────────────────────────────────
GREEN  = "#006600"
RED    = "#BB0000"
BLACK  = "#1A1A1A"
GOLD   = "#D4AF37"
LIGHT  = "#F0F4F0"

# ─── Global CSS ───────────────────────────────────────────────────────────────
st.markdown(
    f"""
    <style>
    /* ── Base ── */
    [data-testid="stAppViewContainer"] {{
        background: #F4F6F4;
    }}
    [data-testid="stSidebar"] {{
        background: {BLACK};
        color: white;
    }}
    [data-testid="stSidebar"] * {{ color: white !important; }}
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stMultiSelect label,
    [data-testid="stSidebar"] .stTextInput label {{ color: #ccc !important; font-size: 13px; }}

    /* ── KPI cards ── */
    .kpi-card {{
        background: white;
        border-radius: 12px;
        padding: 20px 24px;
        text-align: center;
        box-shadow: 0 1px 4px rgba(0,0,0,.08);
        border-top: 4px solid {GREEN};
        transition: transform .15s;
    }}
    .kpi-card:hover {{ transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,.12); }}
    .kpi-number {{ font-size: 36px; font-weight: 800; color: {GREEN}; line-height: 1; }}
    .kpi-label  {{ font-size: 13px; color: #666; margin-top: 6px; text-transform: uppercase; letter-spacing: .05em; }}

    /* ── Section headers ── */
    .section-header {{
        display: flex; align-items: center; gap: 10px;
        font-size: 20px; font-weight: 700; color: {BLACK};
        margin: 28px 0 16px;
        border-left: 4px solid {GREEN};
        padding-left: 12px;
    }}

    /* ── Quality badge ── */
    .quality-box {{
        background: white; border-radius: 10px; padding: 16px 20px;
        box-shadow: 0 1px 4px rgba(0,0,0,.07);
    }}
    .quality-label {{ color: #555; font-size: 13px; font-weight: 600; }}
    .quality-val   {{ font-size: 26px; font-weight: 800; }}
    .bad  {{ color: {RED}; }}
    .ok   {{ color: {GREEN}; }}

    /* ── Data table ── */
    .stDataFrame {{ border-radius: 8px; overflow: hidden; }}

    /* ── Hero banner ── */
    .hero {{
        background: linear-gradient(135deg, {GREEN} 0%, #003d00 60%, {BLACK} 100%);
        color: white; border-radius: 16px; padding: 36px 40px; margin-bottom: 28px;
        position: relative; overflow: hidden;
    }}
    .hero::after {{
        content: "🇰🇪";
        position: absolute; right: 32px; top: 50%; transform: translateY(-50%);
        font-size: 72px; opacity: .25;
    }}
    .hero h1 {{ margin: 0 0 8px; font-size: 30px; letter-spacing: -.5px; }}
    .hero p  {{ margin: 0; opacity: .8; font-size: 15px; }}

    /* ── Tab tweaks ── */
    .stTabs [role="tab"] {{ font-weight: 600; font-size: 14px; }}
    .stTabs [aria-selected="true"] {{ color: {GREEN} !important; border-bottom-color: {GREEN} !important; }}

    /* ── Plotly chart ── */
    .js-plotly-plot .plotly .modebar {{ display: none !important; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Load data ────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading institution data…")
def _load():
    return load_data()

df_all = _load()

# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🇰🇪 Kenya Institutions")
    st.markdown("---")

    # County filter
    counties = ["All Counties"] + sorted(df_all["county"].dropna().unique().tolist())
    sel_county = st.selectbox("📍 County", counties)

    # Type filter
    types = ["All Types"] + sorted(df_all["institution_type"].dropna().unique().tolist())
    sel_type = st.selectbox("🏛️ Institution Type", types)

    # Name search
    name_search = st.text_input("🔍 Search Institution Name", placeholder="e.g. Nairobi University")

    st.markdown("---")
    st.caption(f"**{len(df_all)}** institutions loaded")

    # Dark mode hint
    with st.expander("⚙️ Display Settings"):
        st.caption("Toggle dark mode from Streamlit settings (⋮ → Settings).")

# ─── Apply filters ────────────────────────────────────────────────────────────
df = df_all.copy()
if sel_county != "All Counties":
    df = df[df["county"] == sel_county]
if sel_type != "All Types":
    df = df[df["institution_type"] == sel_type]
if name_search:
    df = df[df["institution_name"].str.contains(name_search, case=False, na=False)]

# ─── Hero banner ─────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="hero">
      <h1>Kenya Institutions Mapping Dashboard</h1>
      <p>Explore universities, TVETs, and colleges across all 47 counties of Kenya.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── KPI Row ─────────────────────────────────────────────────────────────────
kpi = get_kpi_stats(df)
cols = st.columns(5)
kpi_data = [
    ("📊", kpi["total"],      "Total Institutions"),
    ("🗺️", kpi["counties"],   "Counties Covered"),
    ("🎓", kpi["universities"],"Universities"),
    ("🔧", kpi["tvets"],       "TVETs"),
    ("📚", kpi["colleges"],    "Colleges"),
]
for col, (icon, num, label) in zip(cols, kpi_data):
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
              <div style="font-size:26px">{icon}</div>
              <div class="kpi-number">{num:,}</div>
              <div class="kpi-label">{label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

# ─── Tabs ─────────────────────────────────────────────────────────────────────
tab_map, tab_heat, tab_county, tab_contacts, tab_quality = st.tabs([
    "🗺️  Interactive Map",
    "🌡️  Heat Map",
    "📊  County Analysis",
    "📋  Contact Directory",
    "🔍  Data Quality",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 – INTERACTIVE MAP
# ══════════════════════════════════════════════════════════════════════════════
with tab_map:
    st.markdown('<div class="section-header">🗺️ Institution Locations</div>', unsafe_allow_html=True)
    if df.empty:
        st.warning("No institutions match the current filters.")
    else:
        st.caption(
            f"Showing **{len(df)}** institutions. Click any marker for full details."
        )
        cluster_map = build_cluster_map(df)
        st_folium(cluster_map, width="100%", height=580, returned_objects=[])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 – HEAT MAP
# ══════════════════════════════════════════════════════════════════════════════
with tab_heat:
    st.markdown('<div class="section-header">🌡️ Institution Density Heat Map</div>', unsafe_allow_html=True)
    st.caption("Brighter areas indicate higher concentrations of training institutions.")
    if df.dropna(subset=["latitude", "longitude"]).empty:
        st.warning("No coordinates available to render the heat map.")
    else:
        heat_map = build_heat_map(df)
        st_folium(heat_map, width="100%", height=560, returned_objects=[])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 – COUNTY ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
with tab_county:
    st.markdown('<div class="section-header">📊 County-Level Distribution</div>', unsafe_allow_html=True)

    county_counts = (
        df.groupby("county").size().reset_index(name="count").sort_values("count", ascending=False)
    )

    col_top, col_bot = st.columns(2)

    with col_top:
        top10 = county_counts.head(10)
        fig_top = px.bar(
            top10, x="count", y="county", orientation="h",
            title="Top 10 Counties by Institution Count",
            color="count", color_continuous_scale=[[0, "#a8d5a2"], [1, GREEN]],
            text="count",
        )
        fig_top.update_layout(
            yaxis=dict(autorange="reversed"),
            showlegend=False,
            coloraxis_showscale=False,
            plot_bgcolor="white", paper_bgcolor="white",
            font=dict(family="Segoe UI"),
            margin=dict(l=0, r=20, t=40, b=0),
        )
        fig_top.update_traces(textposition="outside")
        st.plotly_chart(fig_top, use_container_width=True)

    with col_bot:
        bot10 = county_counts.tail(10).sort_values("count")
        fig_bot = px.bar(
            bot10, x="count", y="county", orientation="h",
            title="Bottom 10 Counties",
            color="count", color_continuous_scale=[[0, "#f5c6c6"], [1, RED]],
            text="count",
        )
        fig_bot.update_layout(
            showlegend=False, coloraxis_showscale=False,
            plot_bgcolor="white", paper_bgcolor="white",
            font=dict(family="Segoe UI"),
            margin=dict(l=0, r=20, t=40, b=0),
        )
        fig_bot.update_traces(textposition="outside")
        st.plotly_chart(fig_bot, use_container_width=True)

    # ── Institution type pie ────────────────────────────────────────────────
    st.markdown("---")
    col_pie, col_tbl = st.columns([1, 1.4])

    with col_pie:
        type_counts = df["institution_type"].value_counts().reset_index()
        type_counts.columns = ["Type", "Count"]
        pie = px.pie(
            type_counts, values="Count", names="Type",
            title="Institution Type Distribution",
            color="Type",
            color_discrete_map={"University": "#1565C0", "TVET": "#2E7D32", "College": "#E65100"},
            hole=0.45,
        )
        pie.update_layout(font=dict(family="Segoe UI"), margin=dict(t=40, b=0))
        st.plotly_chart(pie, use_container_width=True)

    with col_tbl:
        st.subheader("County Summary Table")
        show_df = county_counts.rename(columns={"county": "County", "count": "Institutions"})
        st.dataframe(show_df, use_container_width=True, hide_index=True, height=340)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 – CONTACT DIRECTORY
# ══════════════════════════════════════════════════════════════════════════════
with tab_contacts:
    st.markdown('<div class="section-header">📋 Contact Directory</div>', unsafe_allow_html=True)

    dir_cols = ["institution_name", "institution_type", "county", "contact_person", "phone", "email", "website"]
    dir_df = df[dir_cols].copy()
    dir_df.columns = ["Institution", "Type", "County", "Contact Person", "Phone", "Email", "Website"]

    # Replace empty strings with em-dash for display
    for c in ["Phone", "Email", "Website"]:
        dir_df[c] = dir_df[c].replace({"": "—", "nan": "—"})

    st.dataframe(dir_df, use_container_width=True, hide_index=True, height=420)
    st.caption(f"{len(dir_df)} institutions shown.")

    # ── Export CSV ─────────────────────────────────────────────────────────
    csv_buf = io.StringIO()
    dir_df.to_csv(csv_buf, index=False)
    st.download_button(
        "⬇️ Download Filtered Directory (CSV)",
        data=csv_buf.getvalue(),
        file_name="kenya_institutions_filtered.csv",
        mime="text/csv",
    )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 – DATA QUALITY
# ══════════════════════════════════════════════════════════════════════════════
with tab_quality:
    st.markdown('<div class="section-header">🔍 Data Quality Report</div>', unsafe_allow_html=True)
    dq = get_data_quality(df)

    q_cols = st.columns(4)
    quality_items = [
        ("Missing Emails",       dq["missing_email"],  "📧"),
        ("Missing Phone Numbers",dq["missing_phone"],   "📞"),
        ("Missing Coordinates",  dq["missing_coords"],  "📍"),
        ("Duplicate Institutions",dq["duplicates"],     "🔁"),
    ]
    for col, (label, info, icon) in zip(q_cols, quality_items):
        with col:
            badge = "bad" if info["count"] > 0 else "ok"
            st.markdown(
                f"""
                <div class="quality-box">
                  <div style="font-size:24px">{icon}</div>
                  <div class="quality-label">{label}</div>
                  <div class="quality-val {badge}">{info['count']}</div>
                  <div style="color:#999;font-size:12px">{info['pct']}% of {dq['total']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("---")

    # ── Completeness bar chart ─────────────────────────────────────────────
    total = dq["total"]
    metrics = {
        "Has Email":       total - dq["missing_email"]["count"],
        "Has Phone":       total - dq["missing_phone"]["count"],
        "Has Coordinates": total - dq["missing_coords"]["count"],
    }
    fig_q = go.Figure(go.Bar(
        x=list(metrics.values()),
        y=list(metrics.keys()),
        orientation="h",
        marker_color=[GREEN, GREEN, GREEN],
        text=[f"{v}/{total} ({round(v/total*100,1)}%)" for v in metrics.values()],
        textposition="outside",
    ))
    fig_q.update_layout(
        title="Data Completeness Overview",
        xaxis=dict(range=[0, total * 1.15]),
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(family="Segoe UI"),
        margin=dict(l=0, r=20, t=40, b=0),
        height=240,
    )
    st.plotly_chart(fig_q, use_container_width=True)

    # ── Duplicate list ─────────────────────────────────────────────────────
    if dq["duplicates"]["count"] > 0:
        st.subheader("🔁 Potential Duplicates")
        dupes = df[df.duplicated(subset=["institution_name"], keep=False)].sort_values("institution_name")
        st.dataframe(dupes[["institution_name", "county", "institution_type"]].rename(
            columns={"institution_name": "Name", "county": "County", "institution_type": "Type"}
        ), use_container_width=True, hide_index=True)

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f"""
    <div style="text-align:center;color:#888;font-size:13px;padding:16px 0 8px">
      🇰🇪 Kenya Institutions Mapping Dashboard &nbsp;·&nbsp;
      Data updated dynamically from <code>data/institutions.csv</code> &nbsp;·&nbsp;
      Built with Streamlit & Folium
    </div>
    """,
    unsafe_allow_html=True,
)
