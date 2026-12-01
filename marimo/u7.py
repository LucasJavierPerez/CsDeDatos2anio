import marimo

__generated_with = "0.23.8"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import matplotlib.pyplot as plt

    return mo, pd, plt


@app.cell
def _(mo):
    mo.md(r"""
    # Unidad 7 · Analítica predictiva

    Versión interactiva sobre **Lácteos del Arroyo** (`planta/sensores_envasadora.csv` y `planta/fallas_equipos.csv`). Analizás la envasadora `ENV-2`, el desbalanceo de clases y el costo económico según el umbral de alerta.
    """)
    return


@app.cell
def _(pd):
    import gzip
    import io
    from urllib.request import urlopen

    BASE = "https://lucasjavierperez.github.io/CuencaDatos/datos/"

    def tabla(nombre, version="limpio", **kw):
        data = urlopen(f"{BASE}{version}/{nombre}.csv").read()
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        return pd.read_csv(io.BytesIO(data), **kw)

    return (tabla,)


@app.cell
def _(mo, pd, tabla):
    sens = tabla("planta/sensores_envasadora", parse_dates=["fecha_hora"])
    fallas = tabla("planta/fallas_equipos", parse_dates=["fecha_hora"])

    env2 = sens[sens["equipo_id"] == "ENV-2"].sort_values("fecha_hora").copy()
    f_env2 = fallas[fallas["equipo_id"] == "ENV-2"].sort_values("fecha_hora")
    pre = pd.Series(False, index=env2.index)
    for ts in f_env2["fecha_hora"]:
        pre |= (env2["fecha_hora"] > ts - pd.Timedelta(hours=6)) & (env2["fecha_hora"] <= ts)
    env2["pre_falla_6h"] = pre

    mo.md(
        f"`ENV-2` cargado: **{len(env2):,}** lecturas horarias y **{len(f_env2)}** fallas registradas."
    )
    return (env2,)


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** ¿Por qué un modelo con 98 % de aciertos podría no servir para el mantenimiento?"),
        kind="warn",
    )
    return


@app.cell
def _(mo):
    umbral = mo.ui.slider(3.0, 6.0, step=0.1, value=4.3, label="Umbral de vibración (mm/s)")
    costo_fp = mo.ui.slider(40, 400, step=20, value=120, label="Costo falsa alarma FP (USD)")
    costo_fn = mo.ui.slider(500, 5000, step=100, value=2500, label="Costo parada FN (USD)")
    evaluar = mo.ui.run_button(label="Evaluar sobre ENV-2")
    mo.vstack([
        mo.hstack([umbral, costo_fp, costo_fn], justify="start", gap=2),
        evaluar,
    ])
    return costo_fn, costo_fp, evaluar, umbral


@app.cell
def _(costo_fn, costo_fp, env2, evaluar, mo, pd, plt, umbral):
    mo.stop(
        not evaluar.value,
        mo.md("Anotá primero tu respuesta a la pregunta de arriba y después apretá **Evaluar sobre ENV-2**."),
    )
    test = env2[env2["fecha_hora"] >= pd.Timestamp("2024-07-01")].copy()
    tasa_pos = env2["pre_falla_6h"].mean()
    trivial_acc = (1 - tasa_pos) * 100

    pred = test["vibracion_mm_s"] >= umbral.value
    y = test["pre_falla_6h"]
    vp = int((pred & y).sum())
    fp = int((pred & ~y).sum())
    fn = int((~pred & y).sum())
    vn = int((~pred & ~y).sum())
    acc = (vp + vn) / len(test) * 100
    rec = vp / (vp + fn) * 100
    costo_tot = fp * costo_fp.value + fn * costo_fn.value

    tabla_mat = pd.DataFrame([
        {"Métrica": "Acierto modelo trivial ('nunca alerta')", "Valor": f"{trivial_acc:.2f} % (detecta 0 % de fallas)"},
        {"Métrica": f"Umbral {umbral.value:.1f} mm/s — Acierto global", "Valor": f"{acc:.2f} %"},
        {"Métrica": "Fallas detectadas (Recall)", "Valor": f"{rec:.1f} % ({vp} de {vp + fn})"},
        {"Métrica": "Falsas alarmas (FP) / Paradas sorpresa (FN)", "Valor": f"FP = {fp} · FN = {fn}"},
        {"Métrica": "Costo total de errores en test", "Valor": f"USD {costo_tot:,.0f}"},
    ])

    fig, ax = plt.subplots(figsize=(8.0, 3.3))
    ax.hist(env2[~env2["pre_falla_6h"]]["vibracion_mm_s"], bins=35, alpha=0.65, density=True, label="Normal", color="#4A82C6")
    ax.hist(env2[env2["pre_falla_6h"]]["vibracion_mm_s"], bins=30, alpha=0.7, density=True, label="Pre-falla 6h", color="#C2412D")
    ax.axvline(umbral.value, color="#161A22", linestyle="--", linewidth=1.8, label=f"Umbral {umbral.value:.1f}")
    ax.set_xlabel("vibracion_mm_s")
    ax.set_title("Separación de vibración normal vs pre-falla en ENV-2")
    ax.legend()
    fig.tight_layout()

    mo.vstack([
        mo.md(f"**Desbalanceo global en ENV-2:** solo **{int(env2['pre_falla_6h'].sum())}** de **{len(env2):,}** horas son pre-falla (**{tasa_pos:.2%}**)."),
        mo.ui.table(tabla_mat, selection=None),
        fig,
    ])
    return


if __name__ == "__main__":
    app.run()
