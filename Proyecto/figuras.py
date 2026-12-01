"""Exporta las gráficas de la presentación (PNG) con los mismos módulos y modelos del notebook.

Uso: python figuras.py [carpeta_salida]   (por defecto Proyecto/figuras/)
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import plotly.express as px, plotly.graph_objects as go
import statsmodels.formula.api as smf
from sklearn.model_selection import train_test_split
from lifelines import KaplanMeierFitter, CoxPHFitter

PROY = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else PROY / "figuras"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(PROY))
from src import limpieza, variables, evaluacion

DARK, MUTED, BG = "#1B1F3B", "#5A6072", "#F7F5F0"
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
CANAL = {"organic": "Orgánico", "paid_ads": "Anuncios", "referral": "Referido"}
COL_CANAL = {"Orgánico": BLUE, "Anuncios": ORANGE, "Referido": AQUA}

def estilo(fig, w, h):
    fig.update_layout(width=w, height=h, paper_bgcolor=BG, plot_bgcolor=BG, font=dict(family="Arial", size=22, color=DARK),
                      margin=dict(l=90, r=30, t=30, b=80), showlegend=fig.layout.showlegend)
    fig.update_xaxes(gridcolor="#E3E0D8", linecolor="#B9B5AA", title_font=dict(size=22, color=MUTED))
    fig.update_yaxes(gridcolor="#E3E0D8", linecolor="#B9B5AA", title_font=dict(size=22, color=MUTED))
    return fig

def guarda(fig, nombre, w, h):
    estilo(fig, w, h).write_image(OUT / f"{nombre}.png", scale=2)

datos, _ = limpieza.limpia_todo(PROY)
jug, ses, com = datos["jugadores"], datos["sesiones"], datos["compras"]

# 1. instalaciones vs ingreso por canal
ing = jug.player_id.map(com.groupby("player_id").amount_mxn.sum()).fillna(0)
t = pd.DataFrame({"Instalaciones": jug.acquisition_channel.value_counts(normalize=True),
                  "Ingreso": ing.groupby(jug.acquisition_channel).sum() / ing.sum()}).rename(index=CANAL).reset_index(names="canal")
t = t.melt("canal", var_name="medida", value_name="pct")
fig = px.bar(t, x="canal", y="pct", color="medida", barmode="group", text=t.pct.map("{:.0%}".format),
             color_discrete_map={"Instalaciones": "#B9B5AA", "Ingreso": BLUE},
             category_orders={"canal": ["Anuncios", "Orgánico", "Referido"]}, labels={"canal": "", "pct": "% del total", "medida": ""})
fig.update_traces(textposition="outside", textfont_size=24); fig.update_yaxes(tickformat=".0%", range=[0, 0.55])
fig.update_layout(legend=dict(orientation="h", y=1.08, x=0))
guarda(fig, "f1_canal", 1000, 640)

# 2. P1: % que paga por días activos
p1 = variables.primera_semana(jug, ses, com)
t = p1.groupby("dias_activos").paga.mean().reset_index()
fig = px.bar(t, x="dias_activos", y="paga", text=t.paga.map("{:.0%}".format), color_discrete_sequence=[BLUE],
             labels={"dias_activos": "Días que volvió en su primera semana", "paga": "% que paga (días 7-29)"})
fig.update_traces(textposition="outside", textfont_size=24); fig.update_yaxes(tickformat=".0%", range=[0, t.paga.max() * 1.2])
guarda(fig, "f2_p1_dias", 960, 620)

# 3. P1: ganancia vs umbral
F1 = ("paga ~ dias_activos + horas + niveles + amigos + C(device, Treatment('Android')) + C(acquisition_channel, Treatment('organic'))"
      " + C(country, Treatment('MX')) + C(age_group, Treatment('18-24')) + post_t3")
tr, te = train_test_split(p1, test_size=0.3, random_state=42, stratify=p1.paga)
pt = smf.logit(F1, tr).fit(disp=0).predict(te)
c = evaluacion.ganancia_por_umbral(te.paga, pt, np.linspace(0, 0.6, 121))
fig = px.line(c, x="umbral", y="ganancia", color_discrete_sequence=[BLUE],
              labels={"umbral": "Umbral de probabilidad para mandar la oferta", "ganancia": "Ganancia en prueba (MXN)"})
fig.update_traces(line_width=4)
for u, txt, pos in [(0.03, "3%: $33,480", "top right"), (0.5, "50%: $10,180", "bottom left")]:
    y = c.loc[(c.umbral - u).abs().idxmin(), "ganancia"]
    fig.add_scatter(x=[u], y=[y], mode="markers+text", text=[txt], textposition=pos, marker=dict(size=16, color=ORANGE),
                    textfont=dict(size=24, color=DARK), showlegend=False)
fig.update_xaxes(tickformat=".0%"); fig.update_yaxes(tickprefix="$", tickformat=",")
fig.update_layout(showlegend=False)
guarda(fig, "f3_p1_ganancia", 960, 620)

# 4. P2: ingreso por instalación (90 días)
b90 = jug[jug.install_date <= limpieza.INSTALA_90].copy()
b90["ing"] = b90.player_id.map(com[com.dia < 90].groupby("player_id").amount_mxn.sum()).fillna(0)
t = b90.groupby("acquisition_channel").ing.mean().rename(index=CANAL).reindex(["Anuncios", "Orgánico", "Referido"]).reset_index()
fig = px.bar(t, x="acquisition_channel", y="ing", color="acquisition_channel", color_discrete_map=COL_CANAL,
             text=t.ing.map("${:.0f}".format), labels={"acquisition_channel": "", "ing": "MXN por jugador instalado (90 días)"})
fig.update_traces(textposition="outside", textfont_size=28); fig.update_yaxes(tickprefix="$", range=[0, 120])
fig.update_layout(showlegend=False)
guarda(fig, "f4_p2_instalacion", 760, 620)

# 5. P2: gasto por pagador (caja, escala log)
p2 = variables.gasto_90(jug, ses, com, limpieza.INSTALA_90); p2 = p2[p2.gasto > 0]
p2["canal"] = p2.acquisition_channel.map(CANAL)
fig = px.box(p2, x="canal", y="gasto", color="canal", color_discrete_map=COL_CANAL, log_y=True, points="all",
             category_orders={"canal": ["Anuncios", "Orgánico", "Referido"]}, labels={"canal": "", "gasto": "Gasto por pagador, 90 días (MXN, log)"})
fig.update_traces(marker=dict(size=6, opacity=0.4)); fig.update_layout(showlegend=False)
guarda(fig, "f5_p2_gasto", 760, 620)

def bosque(df, nombre, xlab, bueno_si_positivo, w=1000, h=560):
    """Barras horizontales de % de cambio con su IC 95%."""
    df = df.iloc[::-1]
    col = [BLUE if (v > 0) == bueno_si_positivo else ORANGE for v in df.efecto]  # azul = bueno para el negocio
    fig = go.Figure(go.Bar(y=df.index, x=df.efecto, orientation="h", marker_color=col,
                           error_x=dict(type="data", symmetric=False, array=df.alto - df.efecto, arrayminus=df.efecto - df.bajo, color=MUTED, thickness=2)))
    pos = df.efecto > 0
    fig.add_scatter(y=df.index, x=np.where(pos, df.alto + 2, df.bajo - 2), mode="text", text=df.efecto.map("{:+.0f}%".format),
                    textposition=np.where(pos, "middle right", "middle left"), textfont=dict(size=26, color=DARK), showlegend=False)
    lim = max(df.alto.max(), -df.bajo.min()) + 30
    fig.update_xaxes(range=[-lim, lim]); fig.update_layout(bargap=0.3)
    fig.add_vline(x=0, line_color=MUTED)
    fig.update_xaxes(title=xlab, ticksuffix="%"); fig.update_layout(showlegend=False, margin=dict(l=380))
    guarda(fig, nombre, w, h)

# 6. P3: IRR
p3 = variables.sesiones_semanas_2a5(jug, ses, limpieza.CORTE)
F3 = ("sesiones ~ amigos_s1 + niveles_por_sesion + min_sesion_10 + C(device, Treatment('Android')) + C(country, Treatment('MX'))"
      " + C(acquisition_channel, Treatment('organic')) + C(age_group, Treatment('18-24')) + post_t3")
tr3, _ = train_test_split(p3, test_size=0.3, random_state=42)
nb = smf.negativebinomial(F3, tr3, offset=np.log(tr3.exposicion)).fit(disp=0, maxiter=500, method="bfgs")
ic = nb.conf_int()
sel = {"min_sesion_10": "+10 min por sesión", "niveles_por_sesion": "+1 nivel por sesión", "amigos_s1": "+1 amigo",
       "C(acquisition_channel, Treatment('organic'))[T.paid_ads]": "Llegó por anuncio", "post_t3": "Después de T3"}
t = pd.DataFrame({"efecto": (np.exp(nb.params) - 1) * 100, "bajo": (np.exp(ic[0]) - 1) * 100, "alto": (np.exp(ic[1]) - 1) * 100}).loc[list(sel)].rename(index=sel)
bosque(t, "f6_p3_irr", "Cambio en sesiones de las semanas 2-5 (IC 95%)", True)

# 7. P4: KM antes / después de T3
p4 = variables.supervivencia(jug, ses, limpieza.CORTE).merge(p3[["player_id", "niveles_por_sesion", "min_sesion_10"]], on="player_id")
fig = go.Figure()
for g, nombre, color in [(0, "Antes de T3 (mediana 25 días)", BLUE), (1, "Después de T3 (mediana 16 días)", ORANGE)]:
    x = p4[p4.post_t3 == g]
    km = KaplanMeierFitter().fit(x.tiempo, x.perdido); ci = km.confidence_interval_
    fig.add_scatter(x=list(ci.index) + list(ci.index[::-1]), y=list(ci.iloc[:, 1]) + list(ci.iloc[::-1, 0]), fill="toself",
                    fillcolor=color, opacity=0.18, line=dict(width=0), showlegend=False)
    fig.add_scatter(x=km.survival_function_.index, y=km.survival_function_.iloc[:, 0], name=nombre, line=dict(shape="hv", color=color, width=4))
fig.add_vline(x=30, line_dash="dash", line_color=MUTED)
fig.update_xaxes(range=[0, 120], title="Días desde la instalación"); fig.update_yaxes(tickformat=".0%", title="% que sigue jugando")
fig.update_layout(legend=dict(orientation="h", y=1.1, x=0), showlegend=True)
guarda(fig, "f7_p4_km", 1000, 640)

# 8. P4: HR del Cox
X = pd.get_dummies(p4[["acquisition_channel", "device", "country", "age_group"]], dtype=float).drop(
    columns=["acquisition_channel_organic", "device_Android", "country_MX", "age_group_18-24"])
X = pd.concat([p4[["tiempo", "perdido", "post_t3", "niveles_por_sesion", "min_sesion_10"]], X], axis=1)
tr4, _ = train_test_split(X, test_size=0.3, random_state=42, stratify=X.perdido)
s = CoxPHFitter().fit(tr4, "tiempo", "perdido").summary
sel = {"post_t3": "Después de T3", "acquisition_channel_paid_ads": "Llegó por anuncio", "device_iOS": "iOS (vs Android)",
       "niveles_por_sesion": "+1 nivel por sesión", "min_sesion_10": "+10 min por sesión", "acquisition_channel_referral": "Llegó referido"}
t = pd.DataFrame({"efecto": (s["exp(coef)"] - 1) * 100, "bajo": (s["exp(coef) lower 95%"] - 1) * 100,
                  "alto": (s["exp(coef) upper 95%"] - 1) * 100}).loc[list(sel)].rename(index=sel)
bosque(t, "f8_p4_hr", "Cambio en el riesgo diario de perderse (IC 95%)", False)
print("listo", sorted(p.name for p in OUT.glob("*.png")))
