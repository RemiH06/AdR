"""Métricas de negocio para los modelos."""
import numpy as np
import pandas as pd


def ganancia_por_umbral(y, p, umbrales, valor=420, costo=8) -> pd.DataFrame:
    """Ganancia de mandar la oferta a quien tenga p >= umbral.

    Cada oferta cuesta `costo`; cada pagador que la recibe vale `valor`.
    """
    y, p = np.asarray(y), np.asarray(p)
    filas = []
    for u in umbrales:
        envia = p >= u
        vp, fp = int((envia & (y == 1)).sum()), int((envia & (y == 0)).sum())
        filas.append(dict(umbral=u, ofertas=vp + fp, pagadores_alcanzados=vp,
                          pct_pagadores=vp / y.sum(), precision=vp / max(vp + fp, 1),
                          costo=(vp + fp) * costo, ingreso=vp * valor,
                          ganancia=vp * valor - (vp + fp) * costo))
    return pd.DataFrame(filas)
