"""Plantilla única de Plotly para todas las figuras (paleta categórica validada, en orden fijo)."""
import plotly.graph_objects as go
import plotly.io as pio

PALETA = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]

pio.templates["pixelforge"] = go.layout.Template(layout=dict(
    colorway=PALETA, font=dict(family="Arial", size=13, color="#333"),
    plot_bgcolor="white", paper_bgcolor="white",
    xaxis=dict(gridcolor="#eee", linecolor="#999"), yaxis=dict(gridcolor="#eee", linecolor="#999"),
    margin=dict(t=60, l=60, r=20, b=50)))
pio.templates.default = "plotly_white+pixelforge"
