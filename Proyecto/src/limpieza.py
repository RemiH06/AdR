"""Carga y limpieza de los tres archivos de PixelForge.

Cada función regresa el DataFrame limpio y un diccionario con lo que cambió,
para poder documentar cada decisión en el notebook.
"""
from pathlib import Path
import unicodedata

import numpy as np
import pandas as pd

CORTE = pd.Timestamp("2026-09-30")
TEMPORADA_3 = pd.Timestamp("2026-03-01")
INSTALA_90 = pd.Timestamp("2026-07-02")  # última instalación con 90 días completos antes del corte

# Duraciones que el sistema registra cuando la sesión no se cerró bien:
# nadie juega exactamente 10, 15 o 24 horas seguidas, y solo aparecen estos tres valores.
MINUTOS_CENTINELA = [600.0, 900.0, 1440.0]

PAISES = {"mx": "MX", "mexico": "MX", "mxico": "MX",
          "co": "CO", "colombia": "CO",
          "ar": "AR", "argentina": "AR",
          "cl": "CL", "chile": "CL"}


def _normaliza_texto(x: str) -> str:
    """minúsculas, sin espacios ni acentos, y sin caracteres mal codificados."""
    x = unicodedata.normalize("NFKD", str(x).strip().lower())
    return "".join(ch for ch in x if ch.isascii() and ch.isalpha())


def _fecha_mixta(col: pd.Series) -> pd.Series:
    """Fechas ISO (AAAA-MM-DD) y algunas en formato DD/MM/AAAA."""
    iso = pd.to_datetime(col, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(col, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(dmy)


def carga(data_dir: Path, prefijo: str = "Equipo1_") -> dict[str, pd.DataFrame]:
    return {n: pd.read_csv(Path(data_dir) / f"{prefijo}{n}.csv", dtype=str)
            for n in ("jugadores", "sesiones", "compras")}


def limpia_jugadores(j: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    log = {"filas_originales": len(j)}
    j = j.copy()
    log["duplicados_exactos"] = int(j.duplicated().sum())
    j = j.drop_duplicates()
    assert not j.player_id.duplicated().any(), "quedan player_id repetidos con datos distintos"

    log["fechas_dd_mm"] = int(pd.to_datetime(j.install_date, format="%Y-%m-%d", errors="coerce").isna().sum())
    j["install_date"] = _fecha_mixta(j.install_date)

    log["paises_crudos"] = j.country.value_counts().to_dict()
    j["country"] = j.country.map(_normaliza_texto).map(PAISES)
    assert j.country.notna().all(), "país sin mapear"

    log["devices_crudos"] = j.device.value_counts().to_dict()
    j["device"] = j.device.str.strip().str.lower().map({"android": "Android", "ios": "iOS"})

    log["edad_faltante"] = int(j.age_group.isna().sum())
    j["age_group"] = j.age_group.fillna("Desconocido")

    j["post_t3"] = (j.install_date >= TEMPORADA_3).astype(int)
    log["filas_finales"] = len(j)
    return j.reset_index(drop=True), log


def limpia_sesiones(s: pd.DataFrame, jugadores: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    log = {"filas_originales": len(s)}
    s = s.copy()
    log["duplicados_exactos"] = int(s.duplicated().sum())
    s = s.drop_duplicates()

    s["session_date"] = pd.to_datetime(s.session_date)
    for c in ("minutes_played", "levels_completed", "friends_added"):
        s[c] = pd.to_numeric(s[c])

    # Minutos imposibles: la sesión sí ocurrió (tiene fecha y niveles), solo el registro
    # de duración está mal. Se conserva la sesión y el minuto se deja como faltante.
    neg = s.minutes_played < 0
    cero = s.minutes_played == 0
    cent = s.minutes_played.isin(MINUTOS_CENTINELA)
    log.update(minutos_negativos=int(neg.sum()), minutos_cero=int(cero.sum()),
               minutos_centinela=int(cent.sum()))
    s.loc[neg | cero | cent, "minutes_played"] = np.nan

    s = s.merge(jugadores[["player_id", "install_date"]], on="player_id", how="inner")
    antes = s.session_date < s.install_date
    log["sesiones_antes_de_instalar"] = int(antes.sum())
    s = s[~antes]
    s["dia"] = (s.session_date - s.install_date).dt.days
    log["filas_finales"] = len(s)
    return s.drop(columns="install_date").reset_index(drop=True), log


def limpia_compras(c: pd.DataFrame, jugadores: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    log = {"filas_originales": len(c)}
    c = c.copy()
    con_signo = c.amount_mxn.str.contains(r"\$", regex=True)
    log["montos_con_signo_pesos"] = int(con_signo.sum())
    c["amount_mxn"] = pd.to_numeric(c.amount_mxn.str.replace("$", "", regex=False))
    c["purchase_date"] = pd.to_datetime(c.purchase_date)
    log["reembolsos"] = int((c.item_type == "refund").sum())
    log["monto_reembolsado"] = float(c.loc[c.item_type == "refund", "amount_mxn"].sum())
    c = c.merge(jugadores[["player_id", "install_date"]], on="player_id", how="inner")
    c["dia"] = (c.purchase_date - c.install_date).dt.days
    log["filas_finales"] = len(c)
    return c.drop(columns="install_date").reset_index(drop=True), log


def tabla_limpieza(logs: dict[str, dict]) -> pd.DataFrame:
    """Los conteos del log en una tabla: archivo, problema, filas afectadas."""
    filas = [(archivo, k, v) for archivo, log in logs.items() for k, v in log.items()
             if not isinstance(v, dict)]
    return pd.DataFrame(filas, columns=["archivo", "concepto", "valor"])


def limpia_todo(data_dir: Path) -> tuple[dict[str, pd.DataFrame], dict[str, dict]]:
    crudo = carga(data_dir)
    j, lj = limpia_jugadores(crudo["jugadores"])
    s, ls = limpia_sesiones(crudo["sesiones"], j)
    c, lc = limpia_compras(crudo["compras"], j)
    lj["sin_sesiones"] = int((~j.player_id.isin(s.player_id)).sum())
    return {"jugadores": j, "sesiones": s, "compras": c}, {"jugadores": lj, "sesiones": ls, "compras": lc}
