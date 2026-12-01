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


def curvas_km(df, grupo, titulo, tiempo="tiempo", evento="perdido", etiquetas=None):
    """Curvas de Kaplan-Meier por grupo, con banda de confianza al 95%."""
    from lifelines import KaplanMeierFitter
    fig = go.Figure()
    for k, (nombre, g) in enumerate(df.groupby(grupo, observed=True)):
        km = KaplanMeierFitter().fit(g[tiempo], g[evento])
        ic, color = km.confidence_interval_, PALETA[k % len(PALETA)]
        nombre = (etiquetas or {}).get(nombre, nombre)
        fig.add_scatter(x=list(ic.index) + list(ic.index[::-1]), y=list(ic.iloc[:, 1]) + list(ic.iloc[::-1, 0]),
                        fill="toself", fillcolor=color, opacity=0.15, line=dict(width=0), showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=km.survival_function_.index, y=km.survival_function_.iloc[:, 0], line=dict(shape="hv", color=color, width=2),
                        name=f"{nombre} (n={len(g)}, mediana={km.median_survival_time_:.0f} d)")
    fig.update_layout(title=titulo, xaxis_title="Días desde la instalación", yaxis_title="% que sigue jugando",
                      yaxis_tickformat=".0%", legend=dict(orientation="h", y=-0.2))
    return fig
