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
