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
    # Unidad 6 · Impacto estratégico

    Versión interactiva de la cadena conectada de **CuencaDatos**: **Agro** (`agro/campanas.csv`) → **Tambo** (`tambo/tanque_diario.csv`) → **Planta** (`planta/recepcion_leche.csv`).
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
def _(mo, tabla):
    camp = tabla("agro/campanas")
    tanque = tabla("tambo/tanque_diario", parse_dates=["fecha"])
    recep = tabla("planta/recepcion_leche", parse_dates=["fecha"])
    mo.md(
        f"**Tablas de la cuenca:** `campanas` (**{len(camp)}**), "
        f"`tanque_diario` (**{len(tanque)}** días), "
        f"`recepcion_leche` (**{len(recep)}** entregas de **{recep['tambo_id'].nunique()}** tambos)."
    )
    return camp, recep, tanque


@app.cell
def _(mo):
    eslabon = mo.ui.radio(
        ["1 · Agro (sequía 2022/23)", "2 · Tambo (remisión y brote)", "3 · Planta (rechazos por tambo)"],
        value="1 · Agro (sequía 2022/23)",
        label="Eslabón de la cadena",
    )
    eslabon
    return (eslabon,)


@app.cell
def _(camp, eslabon, mo, plt, recep, tanque):
    fig, ax = plt.subplots(figsize=(8.6, 3.5))

    if eslabon.value.startswith("1"):
        res = camp[camp["cultivo"] == "maiz"].groupby("campana")[["lluvia_ciclo_mm", "rinde_kg_ha"]].mean().round(1).reset_index()
        colores = ["#C2412D" if c == "2022/23" else "#3E8E5F" for c in res["campana"]]
        ax.bar(res["campana"], res["rinde_kg_ha"], color=colores)
        ax.set_ylabel("rinde maíz (kg/ha)")
        ax.set_title("Agro · Impacto de la sequía 2022/23 en maíz (Los Talas)")
        resumen_txt = "En 2022/23 la lluvia promedio cayó a **176,3 mm** y el maíz bajó a **5.414,6 kg/ha**."
    elif eslabon.value.startswith("2"):
        mensual = tanque.assign(mes=tanque["fecha"].dt.to_period("M").astype(str)).groupby("mes")[["litros_remitidos", "rcs_tanque"]].mean().round(1).reset_index()
        res = mensual
        ax.plot(range(len(mensual)), mensual["litros_remitidos"], color="#4A82C6", linewidth=2)
        ax.set_xticks(range(0, len(mensual), 6))
        ax.set_xticklabels(mensual["mes"].iloc[::6])
        ax.set_ylabel("litros/día promedio")
        ax.set_title("Tambo El Ombú · remisión mensual (verano 22/23 cae a ~4.152 L/día)")
        resumen_txt = "Días con `rcs_tanque > 500`: **70** días en 2024 (rechazo usina)."
    else:
        rech = recep[~recep["aceptada"]]
        res = rech.groupby("tambo_id").agg(rechazos=("litros", "count"), litros_rechazados=("litros", "sum")).sort_values("rechazos", ascending=False).reset_index()
        ax.bar(res["tambo_id"], res["litros_rechazados"], color="#C2412D")
        ax.set_ylabel("litros rechazados")
        ax.set_title("Planta Lácteos del Arroyo · litros rechazados por tambo")
        resumen_txt = f"Total rechazado en planta: **{len(rech)}** entregas (**{rech['litros'].sum():,.0f} L**); **70** de `T07`."

    fig.tight_layout()
    mo.vstack([mo.md(resumen_txt), mo.ui.table(res, selection=None), fig])
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** ¿Qué pasaría si la planta láctea analizara sus rechazos sin cruzarlos nunca con la evolución de los tambos remitentes y las campañas forrajeras?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    precio = mo.ui.slider(0.20, 0.60, step=0.05, value=0.35, label="Precio estimado del litro (USD)")
    reduccion = mo.ui.slider(10, 90, step=10, value=50, label="% de rechazos evitados con alerta temprana")
    mo.hstack([precio, reduccion], justify="start", gap=2)
    return precio, reduccion


@app.cell
def _(mo, precio, recep, reduccion):
    litros_t07 = recep[(~recep["aceptada"]) & (recep["tambo_id"] == "T07")]["litros"].sum()
    perdida_base = litros_t07 * precio.value
    ahorro = perdida_base * (reduccion.value / 100)
    mo.md(
        f"**Estimación anti-humo sobre línea base real (`T07` = {litros_t07:,.0f} L rechazados):** "
        f"pérdida histórica = **USD {perdida_base:,.0f}** · "
        f"ahorro si evitás **{reduccion.value}%** = **USD {ahorro:,.0f}**."
    )
    return


if __name__ == "__main__":
    app.run()
