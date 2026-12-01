"""Variables por jugador que necesita cada problema."""
import pandas as pd


def primera_semana(jug: pd.DataFrame, ses: pd.DataFrame, com: pd.DataFrame) -> pd.DataFrame:
    """P1: comportamiento de los días 0-6 y si paga entre el día 7 y el 29.

    Solo entran quienes no pagaron en la primera semana: el día 8 la empresa ya
    sabe quién pagó y no necesita ofertarle.
    """
    s1 = ses[ses.dia < 7].groupby("player_id").agg(
        sesiones=("dia", "size"), dias_activos=("dia", "nunique"),
        minutos=("minutes_played", "sum"), niveles=("levels_completed", "sum"),
        amigos=("friends_added", "sum"))
    primer_pago = com[com.item_type != "refund"].groupby("player_id").dia.min()

    df = jug.set_index("player_id").join(s1).fillna({c: 0 for c in s1.columns})
    df["horas"] = df.pop("minutos") / 60
    df["primer_pago"] = primer_pago
    df = df[~(df.primer_pago < 7)]
    df["paga"] = df.primer_pago.between(7, 29).astype(int)
    return df.drop(columns="primer_pago").reset_index()


def sesiones_semanas_2a5(jug: pd.DataFrame, ses: pd.DataFrame, corte: pd.Timestamp) -> pd.DataFrame:
    """P3: sesiones de los días 7-34 explicadas por cómo se jugó la semana 1 (días 0-6).

    `exposicion` = días de la ventana observados antes del corte (28, o menos si instaló tarde).
    """
    s1 = ses[ses.dia < 7].groupby("player_id").agg(
        sesiones_s1=("dia", "size"), niveles=("levels_completed", "sum"),
        amigos_s1=("friends_added", "sum"), minutos_sesion=("minutes_played", "mean"))
    y = ses[ses.dia.between(7, 34)].groupby("player_id").size().rename("sesiones")
    df = jug.set_index("player_id").join(s1).join(y).fillna(0)
    df["niveles_por_sesion"] = (df.niveles / df.sesiones_s1).fillna(0)
    df["min_sesion_10"] = df.minutos_sesion / 10
    df["exposicion"] = ((corte - df.install_date).dt.days - 6).clip(upper=28)
    return df.drop(columns=["niveles", "minutos_sesion"]).reset_index()


def supervivencia(jug: pd.DataFrame, ses: pd.DataFrame, corte: pd.Timestamp, umbral: int = 14) -> pd.DataFrame:
    """P4: días que siguió jugando y si ya se perdió (más de `umbral` días sin jugar).

    Cuenta la PRIMERA pérdida: si hay un hueco de más de `umbral` días, su tiempo termina en
    la última sesión antes del hueco aunque después regrese (`regresa` = 1).
    """
    d = ses[["player_id", "dia"]].drop_duplicates().sort_values(["player_id", "dia"])
    d["hueco"] = d.groupby("player_id").dia.shift(-1) - d.dia
    antes_del_hueco = d[d.hueco > umbral].groupby("player_id").dia.min()
    ultima = d.groupby("player_id").dia.max()

    df = jug.set_index("player_id")
    dias_al_corte = (corte - df.install_date).dt.days
    df["regresa"] = df.index.isin(antes_del_hueco.index).astype(int)
    df["perdido"] = ((df.regresa == 1) | (dias_al_corte - ultima > umbral) | ultima.reindex(df.index).isna()).astype(int)
    df["tiempo"] = antes_del_hueco.reindex(df.index).fillna(ultima).fillna(0)
    df.loc[df.perdido == 0, "tiempo"] = dias_al_corte
    return df.reset_index()


def gasto_90(jug: pd.DataFrame, ses: pd.DataFrame, com: pd.DataFrame, instala_hasta: pd.Timestamp) -> pd.DataFrame:
    """P2: gasto neto (compras menos reembolsos) de los días 0-89 de cada pagador.

    Solo entran jugadores con sus 90 días completos antes del corte.
    """
    c90 = com[com.dia < 90]
    pagadores = c90[c90.item_type != "refund"].player_id.unique()
    gasto = c90[c90.player_id.isin(pagadores)].groupby("player_id").amount_mxn.sum().rename("gasto")
    act = ses[ses.dia < 90].groupby("player_id").agg(dias_activos=("dia", "nunique"),
                                                      amigos=("friends_added", "sum"))
    df = jug.set_index("player_id").join(gasto, how="inner").join(act).fillna({"dias_activos": 0, "amigos": 0})
    return df[df.install_date <= instala_hasta].reset_index()
