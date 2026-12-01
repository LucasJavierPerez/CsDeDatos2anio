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
    # Unidad 4 · Tableros para decidir

    Versión interactiva sobre `tambo/tanque_diario.csv` (El Ombú). Arrancá mirando la vista mensual y después cambiá a la vista diaria para comparar cuándo aparece la alarma.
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
def _(tabla):
    tanque = tabla("tambo/tanque_diario", parse_dates=["fecha"])
    return (tanque,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 a 3. Granularidad y umbrales en el tablero del tambo

    La Unión Europea fija como referencia de calidad **400 miles/ml** de RCS, y la usina rechaza la leche con **RCS > 500** o **UFC > 200**. Cambiá la granularidad del gráfico para ver cómo cambia la detección.
    """)
    return


@app.cell
def _(mo):
    vista = mo.ui.radio(
        ["Mensual (toda la serie)", "Diaria (abr–jul 2024)"],
        value="Mensual (toda la serie)",
        label="Granularidad del gráfico",
    )
    mostrar_500 = mo.ui.switch(value=True, label="Mostrar línea de rechazo usina (500)")
    mo.hstack([vista, mostrar_500], justify="start", gap=2)
    return mostrar_500, vista


@app.cell
def _(mo, mostrar_500, plt, tanque, vista):
    if vista.value.startswith("Mensual"):
        s = tanque.set_index("fecha")["rcs_tanque"].resample("MS").mean()
        titulo = "RCS promedio mensual del tanque"
        etq_x = "mes"
    else:
        sub = tanque[(tanque["fecha"] >= "2024-04-01") & (tanque["fecha"] <= "2024-07-15")]
        s = sub.set_index("fecha")["rcs_tanque"]
        titulo = "RCS diario del tanque (abr–jul 2024)"
        etq_x = "fecha"

    sobre_400 = s[s > 400]
    primer_txt = str(sobre_400.index[0].date()) if len(sobre_400) else "ninguno"

    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.plot(s.index, s.values, marker="o" if len(s) <= 45 else None, markersize=4)
    ax.axhline(400, color="#E0972E", linestyle="--", linewidth=1.6, label="Umbral UE (400)")
    if mostrar_500.value:
        ax.axhline(500, color="#C2412D", linestyle=":", linewidth=1.6, label="Rechazo usina (500)")
    ax.set_title(titulo)
    ax.set_xlabel(etq_x)
    ax.set_ylabel("rcs_tanque (miles/ml)")
    ax.legend(loc="upper right")
    fig.tight_layout()

    mo.vstack([
        mo.md(f"**Primer punto > 400 en esta vista:** `{primer_txt}` · **Máximo mostrado:** `{s.max():.1f}` miles/ml."),
        fig,
    ])
    return


@app.cell
def _(mo):
    mo.callout(
        mo.md("**Pensalo:** ¿Por qué el tablero mostró el brote de mastitis tarde?"),
        kind="info",
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Bloque de detalle accionable (días en alerta)

    En un tablero operativo bien diseñado, debajo del gráfico aparece solo la lista de días que requieren acción.
    """)
    return


@app.cell
def _(mo):
    ver_alertas = mo.ui.run_button(label="Ver días en alerta (RCS > 400)")
    ver_alertas
    return (ver_alertas,)


@app.cell
def _(mo, tanque, ver_alertas):
    mo.stop(
        not ver_alertas.value,
        mo.md("Respondé primero la pregunta anterior y después apretá **Ver días en alerta**."),
    )
    alertas = tanque[tanque["rcs_tanque"] > 400].sort_values("fecha")
    mo.vstack([
        mo.md(f"Se registraron **{len(alertas)} días** con `rcs_tanque > 400` entre `{alertas['fecha'].min().date()}` y `{alertas['fecha'].max().date()}`."),
        mo.ui.table(alertas.head(15), selection=None),
    ])
    return


if __name__ == "__main__":
    app.run()
