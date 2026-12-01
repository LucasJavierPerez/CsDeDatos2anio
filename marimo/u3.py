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
    # Unidad 3 · BI y KPIs

    Versión interactiva con los datos industriales de **Lácteos del Arroyo** (`planta/produccion_turnos.csv` y `planta/fallas_equipos.csv`). La teoría completa está en la página de la unidad.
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
def _(mo):
    mo.md(r"""
    ## 1 y 2. De la operación (OLTP) al BI descriptivo y diagnóstico

    Elegí cómo agrupar `produccion_turnos.csv` para comparar la tasa de defectos entre turnos o meses.
    """)
    return


@app.cell
def _(mo):
    corte = mo.ui.radio(["turno", "mes"], value="turno", label="Agrupar defectos por")
    corte
    return (corte,)


@app.cell
def _(corte, mo, plt, tabla):
    prod = tabla("planta/produccion_turnos", parse_dates=["fecha"])
    fallas = tabla("planta/fallas_equipos", parse_dates=["fecha_hora"])

    if corte.value == "turno":
        grp = prod.groupby("turno")[["unidades_producidas", "defectuosos"]].sum()
        serie = (grp["defectuosos"] / grp["unidades_producidas"]) * 100
        titulo = "Tasa de defectuosos (%) por turno"
    else:
        tmp = prod.assign(mes=prod["fecha"].dt.to_period("M").astype(str))
        grp = tmp.groupby("mes")[["unidades_producidas", "defectuosos"]].sum()
        serie = (grp["defectuosos"] / grp["unidades_producidas"]) * 100
        titulo = "Tasa de defectuosos (%) por mes"

    fig1, ax1 = plt.subplots(figsize=(8.5, 3.6))
    serie.plot(kind="bar" if corte.value == "turno" else "line", ax=ax1)
    ax1.set_ylabel("defectuosos (%)")
    ax1.set_title(titulo)
    fig1.tight_layout()

    mo.vstack([
        mo.md(f"`produccion_turnos.csv`: **{len(prod)}** filas · `fallas_equipos.csv`: **{len(fallas)}** eventos."),
        fig1,
    ])
    return (prod,)


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** Si el reporte descriptivo muestra que un turno tiene más defectos que los demás, ¿alcanza ese promedio para saber qué hay que corregir en la planta?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Métrica de vanidad vs. KPI accionable

    Compará el acumulado de unidades producidas (siempre sube) contra el promedio mensual de minutos de parada.
    """)
    return


@app.cell
def _(plt, prod):
    mensual_k = prod.assign(mes=prod["fecha"].dt.to_period("M").astype(str)).groupby("mes").agg(
        unidades=("unidades_producidas", "sum"),
        parada_media=("minutos_parada", "mean"),
    )
    mensual_k["acumulado_millones"] = mensual_k["unidades"].cumsum() / 1e6

    fig2, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(9.5, 3.3))
    ax_a.plot(mensual_k["acumulado_millones"].values)
    ax_a.set_title("Métrica de vanidad: acumulado (M)")
    ax_a.set_ylabel("millones de unidades")
    ax_b.plot(mensual_k["parada_media"].values, color="#C2412D")
    ax_b.set_title("KPI operativo: parada media (min/turno)")
    ax_b.set_ylabel("minutos")
    fig2.tight_layout()
    fig2
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5. OEE en planta industrial

    Primero probá la fórmula con un turno simulado (`480 min` a `50 u/min`), y después calculá el OEE real de las tres líneas de `produccion_turnos.csv`.
    """)
    return


@app.cell
def _(mo):
    s_parada = mo.ui.slider(0, 120, step=2, value=24, label="Minutos de parada")
    s_rend = mo.ui.slider(70, 100, step=1, value=93, label="Rendimiento (%)")
    s_def = mo.ui.slider(0.0, 5.0, step=0.1, value=0.5, label="Defectos (%)")
    mo.hstack([s_parada, s_rend, s_def], justify="start", gap=2)
    return s_def, s_parada, s_rend


@app.cell
def _(mo, s_def, s_parada, s_rend):
    disp_s = (480 - s_parada.value) / 480
    rend_s = s_rend.value / 100
    cal_s = 1 - s_def.value / 100
    oee_s = disp_s * rend_s * cal_s
    mo.md(
        f"**Simulador:** Disponibilidad = **{disp_s:.1%}** · "
        f"Rendimiento = **{rend_s:.1%}** · "
        f"Calidad = **{cal_s:.2%}** → **OEE = {oee_s:.1%}**"
    )
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Antes de ejecutar:** ¿qué línea creés que tiene el peor OEE, y por cuál de sus tres factores?"),
        kind="warn",
    )
    return


@app.cell
def _(mo):
    calcular_oee = mo.ui.run_button(label="Calcular OEE por línea")
    calcular_oee
    return (calcular_oee,)


@app.cell
def _(calcular_oee, mo, plt, prod):
    mo.stop(
        not calcular_oee.value,
        mo.md("Anotá primero tu predicción y después apretá **Calcular OEE por línea**."),
    )
    res = prod.groupby("linea").agg(
        turnos=("fecha", "count"),
        u_plan=("unidades_planificadas", "sum"),
        u_prod=("unidades_producidas", "sum"),
        parada=("minutos_parada", "sum"),
        defectos=("defectuosos", "sum"),
    )
    t_plan = res["turnos"] * 480
    t_op = t_plan - res["parada"]
    res["disponibilidad_pct"] = (t_op / t_plan * 100).round(2)
    res["rendimiento_pct"] = (res["u_prod"] / (t_op * 50) * 100).round(2)
    res["calidad_pct"] = ((res["u_prod"] - res["defectos"]) / res["u_prod"] * 100).round(2)
    res["oee_pct"] = (
        (t_op / t_plan)
        * (res["u_prod"] / (t_op * 50))
        * ((res["u_prod"] - res["defectos"]) / res["u_prod"])
        * 100
    ).round(2)

    tabla_oee = res[["disponibilidad_pct", "rendimiento_pct", "calidad_pct", "oee_pct"]].reset_index()

    fig3, ax3 = plt.subplots(figsize=(7.5, 3.3))
    colores = ["#C2412D" if v == tabla_oee["oee_pct"].min() else "#4A82C6" for v in tabla_oee["oee_pct"]]
    ax3.bar(tabla_oee["linea"].astype(str), tabla_oee["oee_pct"], color=colores)
    ax3.set_ylim(80, 92)
    ax3.set_xlabel("línea")
    ax3.set_ylabel("OEE (%)")
    ax3.set_title("OEE real por línea (Lácteos del Arroyo)")
    fig3.tight_layout()

    mo.vstack([
        mo.ui.table(tabla_oee, selection=None),
        fig3,
    ])
    return


if __name__ == "__main__":
    app.run()
