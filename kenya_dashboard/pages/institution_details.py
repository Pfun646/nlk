"""
Institution Details page – rendered when user selects an institution.
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from streamlit_folium import st_folium
from utils.data_loader import load_data
from utils.map_utils import build_single_marker_map

st.set_page_config(page_title="Institution Details · Kenya Mapping", layout="wide")

# ─── Load data ─────────────────────────────────────────────────────────────────
df = load_data()

st.markdown(
    """
    <style>
    .detail-card {
        background: linear-gradient(135deg, #006600 0%, #004d00 100%);
        color: white; border-radius: 12px; padding: 28px 32px; margin-bottom: 24px;
    }
    .detail-card h1 { margin: 0 0 6px; font-size: 26px; }
    .detail-card .subtitle { opacity: .8; font-size: 15px; }
    .info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 24px; }
    .info-item { background: #f8f9fa; border-radius: 8px; padding: 14px 18px; }
    .info-label { color: #666; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; }
    .info-value { color: #1a1a1a; font-size: 15px; margin-top: 4px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🏛️ Institution Details")
st.caption("Search and explore full details for any institution in the registry.")

# ─── Search ────────────────────────────────────────────────────────────────────
search_term = st.selectbox(
    "Select or search for an institution:",
    options=[""] + sorted(df["institution_name"].tolist()),
)

if not search_term:
    st.info("👆 Use the dropdown above to find an institution.")
    st.stop()

row = df[df["institution_name"] == search_term].iloc[0]


def val(key):
    v = str(row.get(key, ""))
    return v if v not in ("", "nan") else "—"


# ─── Header card ───────────────────────────────────────────────────────────────
TYPE_EMOJIS = {"university": "🎓", "tvet": "🔧", "college": "📚"}
emoji = TYPE_EMOJIS.get(val("institution_type").lower(), "🏛️")

st.markdown(
    f"""
    <div class="detail-card">
      <h1>{emoji} {val('institution_name')}</h1>
      <div class="subtitle">{val('institution_type')} &nbsp;·&nbsp; {val('county')} County</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ─── Two-column layout ─────────────────────────────────────────────────────────
left, right = st.columns([1.1, 1])

with left:
    st.subheader("📋 Institution Information")

    def info_row(label, value):
        st.markdown(
            f"""
            <div class="info-item" style="margin-bottom:10px">
              <div class="info-label">{label}</div>
              <div class="info-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    info_row("Institution Type", val("institution_type"))
    info_row("County", val("county"))
    info_row("Sub-County", val("sub_county"))
    info_row("Contact Person", val("contact_person"))

    phone = val("phone")
    phone_html = f'<a href="tel:{phone}" style="color:#006600">{phone}</a>' if phone != "—" else "—"
    info_row("Phone Number", phone_html)

    email = val("email")
    email_html = f'<a href="mailto:{email}" style="color:#006600">{email}</a>' if email != "—" else "—"
    info_row("Email Address", email_html)

    website = val("website")
    web_html = f'<a href="{website}" target="_blank" style="color:#006600">{website}</a>' if website != "—" else "—"
    info_row("Website", web_html)

with right:
    st.subheader("📍 Location Map")
    lat = row.get("latitude")
    lon = row.get("longitude")
    if pd.notna(lat) and pd.notna(lon):
        import pandas as pd  # already imported above but being safe
        m = build_single_marker_map(float(lat), float(lon), val("institution_name"), val("institution_type"))
        st_folium(m, width=None, height=380)
        st.caption(f"📌 Coordinates: {lat:.5f}, {lon:.5f}")
    else:
        st.warning("No geographic coordinates available for this institution.")

# ─── Back button ───────────────────────────────────────────────────────────────
st.divider()
if st.button("← Back to Dashboard"):
    st.switch_page("app.py")

import pandas as pd  # noqa – already imported, harmless re-import for guard above
