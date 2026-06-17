"""
Map building utilities using Folium for Kenya Institutions Dashboard.
"""

import folium
from folium.plugins import MarkerCluster, HeatMap
import pandas as pd

# ─── Colour scheme ─────────────────────────────────────────────────────────────
TYPE_COLORS = {
    "university": "#1565C0",   # deep blue
    "tvet":       "#2E7D32",   # forest green
    "college":    "#E65100",   # burnt orange
}
DEFAULT_COLOR = "#6D4C41"

# Kenya geographic centre
KENYA_CENTER = (-0.0236, 37.9062)
DEFAULT_ZOOM = 6


def _type_color(institution_type: str) -> str:
    return TYPE_COLORS.get(institution_type.lower(), DEFAULT_COLOR)


def _make_popup(row: pd.Series) -> str:
    website = row.get("website", "")
    website_html = (
        f'<a href="{website}" target="_blank" style="color:#1565C0;">{website}</a>'
        if website and website not in ("", "nan")
        else "N/A"
    )
    color = _type_color(str(row.get("institution_type", "")))
    return f"""
    <div style="font-family:'Segoe UI',sans-serif;min-width:220px;max-width:280px;padding:4px">
      <h4 style="margin:0 0 6px;color:{color};font-size:13px;line-height:1.3">
        {row.get('institution_name','N/A')}
      </h4>
      <table style="font-size:12px;border-collapse:collapse;width:100%">
        <tr><td style="color:#666;padding:2px 4px 2px 0;font-weight:600">Type</td>
            <td>{row.get('institution_type','N/A')}</td></tr>
        <tr><td style="color:#666;padding:2px 4px 2px 0;font-weight:600">County</td>
            <td>{row.get('county','N/A')}</td></tr>
        <tr><td style="color:#666;padding:2px 4px 2px 0;font-weight:600">Sub-County</td>
            <td>{row.get('sub_county','N/A')}</td></tr>
        <tr><td style="color:#666;padding:2px 4px 2px 0;font-weight:600">Contact</td>
            <td>{row.get('contact_person','N/A')}</td></tr>
        <tr><td style="color:#666;padding:2px 4px 2px 0;font-weight:600">Phone</td>
            <td>{row.get('phone','N/A') or 'N/A'}</td></tr>
        <tr><td style="color:#666;padding:2px 4px 2px 0;font-weight:600">Email</td>
            <td>{row.get('email','N/A') or 'N/A'}</td></tr>
        <tr><td style="color:#666;padding:2px 4px 2px 0;font-weight:600">Website</td>
            <td>{website_html}</td></tr>
      </table>
    </div>
    """


def build_cluster_map(df: pd.DataFrame, height: int = 550) -> folium.Map:
    """Build a clustered marker map coloured by institution type."""
    m = folium.Map(
        location=KENYA_CENTER,
        zoom_start=DEFAULT_ZOOM,
        tiles="CartoDB positron",
        prefer_canvas=True,
    )

    # Add fullscreen control
    from folium.plugins import Fullscreen
    Fullscreen(position="topright").add_to(m)

    cluster = MarkerCluster(name="Institutions").add_to(m)

    valid = df.dropna(subset=["latitude", "longitude"])
    for _, row in valid.iterrows():
        color = _type_color(str(row.get("institution_type", "")))
        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=7,
            color="white",
            weight=1.5,
            fill=True,
            fill_color=color,
            fill_opacity=0.85,
            popup=folium.Popup(_make_popup(row), max_width=300),
            tooltip=folium.Tooltip(
                f"<b>{row.get('institution_name','')}</b><br>{row.get('institution_type','')} · {row.get('county','')}",
                sticky=True,
            ),
        ).add_to(cluster)

    # Legend
    legend_html = """
    <div style="position:fixed;bottom:30px;left:30px;z-index:1000;background:white;
                border-radius:8px;padding:12px 16px;box-shadow:0 2px 8px rgba(0,0,0,.2);
                font-family:'Segoe UI',sans-serif;font-size:13px">
      <b style="display:block;margin-bottom:8px;color:#333">Institution Type</b>
      <span style="display:flex;align-items:center;gap:8px;margin-bottom:4px">
        <span style="width:14px;height:14px;border-radius:50%;background:#1565C0;display:inline-block"></span>University
      </span>
      <span style="display:flex;align-items:center;gap:8px;margin-bottom:4px">
        <span style="width:14px;height:14px;border-radius:50%;background:#2E7D32;display:inline-block"></span>TVET
      </span>
      <span style="display:flex;align-items:center;gap:8px">
        <span style="width:14px;height:14px;border-radius:50%;background:#E65100;display:inline-block"></span>College
      </span>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    return m


def build_heat_map(df: pd.DataFrame) -> folium.Map:
    """Build a geographic heat map of institution density."""
    m = folium.Map(
        location=KENYA_CENTER,
        zoom_start=DEFAULT_ZOOM,
        tiles="CartoDB dark_matter",
    )

    from folium.plugins import Fullscreen
    Fullscreen(position="topright").add_to(m)

    valid = df.dropna(subset=["latitude", "longitude"])
    heat_data = list(zip(valid["latitude"], valid["longitude"]))
    if heat_data:
        HeatMap(
            heat_data,
            radius=20,
            blur=18,
            min_opacity=0.4,
            gradient={0.2: "#00BFFF", 0.5: "#00FF7F", 0.8: "#FFD700", 1.0: "#FF4500"},
        ).add_to(m)

    return m


def build_single_marker_map(lat: float, lon: float, name: str, itype: str) -> folium.Map:
    """Build a small map for institution detail view."""
    m = folium.Map(location=[lat, lon], zoom_start=13, tiles="CartoDB positron")
    color = _type_color(itype)
    folium.Marker(
        location=[lat, lon],
        popup=folium.Popup(f"<b>{name}</b>", max_width=200),
        icon=folium.Icon(color="blue", icon="university", prefix="fa"),
    ).add_to(m)
    return m
