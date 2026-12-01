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
    # Unidad 1 · Datos, información y organizaciones

    Versión interactiva con los registros del tambo El Ombú. Movés los controles y las tablas y los gráficos cambian. La teoría completa y los pasos están en la página de la unidad.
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
    ## 1. De dato a decisión

    La pirámide DIKW ordena lo que sabemos en cuatro niveles: **dato** (un valor sin interpretar), **información** (datos con contexto), **conocimiento** (información más experiencia y reglas) y **sabiduría** (criterio para elegir entre alternativas). El contexto de un dato se guarda como **metadato**: qué se midió, cuándo, de quién y en qué unidad.
    """)
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Pensalo:** ¿Por qué 790 solo no le dice nada al tambero?"), kind="info")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. El tambo como organización

    Los datos los producen y los consumen personas con funciones distintas, en tres niveles de decisión: operativo (diario), táctico (semanas o meses) y estratégico (años). Cada nivel usa un sistema de información: TPS, MIS o DSS.
    """)
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Pensalo:** ¿Quién decide con el RCS del tanque y quién con el RCS de cada vaca?"), kind="info")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Proceso, dato, decisión

    Cada tabla es la huella de un proceso. Elegí una tabla para ver su forma, sus primeras filas y qué proceso la genera. Con el interruptor cambiás a la versión cruda, con errores de carga.
    """)
    return


@app.cell
def _(mo):
    tabla_sel = mo.ui.dropdown(
        ["vacas", "control_lechero", "tanque_diario", "sanidad", "recepcion_leche"],
        value="vacas",
        label="Tabla",
    )
    crudo = mo.ui.switch(label="Ver versión cruda")
    mo.hstack([tabla_sel, crudo], justify="start", gap=2)
    return crudo, tabla_sel


@app.cell
def _(crudo, mo, tabla, tabla_sel):
    DESCRIPCION = {
        "vacas": ("tambo/vacas", "Reproducción: se genera en cada parto. La usa el encargado y decide cuándo secar e inseminar."),
        "control_lechero": ("tambo/control_lechero", "Control lechero: se genera una vez por mes. Lo usan el encargado y el veterinario, y deciden qué vacas revisar o tratar."),
        "tanque_diario": ("tambo/tanque_diario", "Ordeñe: se genera todos los días. Lo usan el encargado y la planta, y deciden cuánta leche se remite y si la calidad del día está bien."),
        "sanidad": ("tambo/sanidad", "Sanidad: se genera cuando hay un caso o un test. Lo usan el veterinario y el encargado, y deciden tratar, separar la leche o descartar una vaca."),
        "recepcion_leche": ("planta/recepcion_leche", "Venta a la usina: se genera en cada entrega. La usa la planta y decide aceptar o rechazar la leche y cuánto pagar."),
    }
    ruta, texto = DESCRIPCION[tabla_sel.value]
    version = "crudo" if crudo.value else "limpio"
    df = tabla(ruta, version)
    mo.vstack([
        mo.md(f"**{tabla_sel.value}** ({version}): {df.shape[0]} filas × {df.shape[1]} columnas"),
        mo.md(texto),
        mo.ui.table(df.head(8), selection=None),
    ])
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Pensalo:** ¿Qué pasaría si la planta no recibiera el RCS del tanque?"), kind="info")
    return


@app.cell
def _(mo):
    mo.md(r"""
    Del dato a la información: el RCS del tanque se registra todos los días. Elegí cómo agruparlo.
    """)
    return


@app.cell
def _(mo):
    escala = mo.ui.radio(["día", "semana", "mes"], value="día", label="Agrupar por")
    escala
    return (escala,)


@app.cell
def _(escala, mo, plt, tabla):
    REGLA = {"día": "D", "semana": "W", "mes": "MS"}
    tanque = tabla("tambo/tanque_diario", parse_dates=["fecha"]).set_index("fecha")
    serie = tanque.rcs_tanque.resample(REGLA[escala.value]).mean()
    fig1, ax1 = plt.subplots(figsize=(9, 3.5))
    ax1.plot(serie.index, serie.values)
    ax1.set_xlabel("fecha")
    ax1.set_ylabel("rcs_tanque (miles/ml)")
    ax1.set_title(f"RCS del tanque, promedio por {escala.value} ({len(serie)} puntos)")
    fig1.tight_layout()
    fig1
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Problemáticas y calidad de los datos

    La calidad se evalúa en cinco dimensiones: exactitud, completitud, consistencia, oportunidad y unicidad.
    """)
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Antes de ejecutar:** ¿cuántas razas distintas va a dar la versión cruda?"), kind="info")
    return


@app.cell
def _(mo):
    graficar = mo.ui.run_button(label="Graficar")
    graficar
    return (graficar,)


@app.cell
def _(graficar, mo, pd, plt, tabla):
    mo.stop(not graficar.value, mo.md("Apretá **Graficar** cuando hayas pensado tu respuesta."))
    limpio = tabla("tambo/vacas").raza.value_counts()
    crudo_r = tabla("tambo/vacas", "crudo").raza.value_counts()
    comp = pd.DataFrame({"limpio": limpio, "crudo": crudo_r}).fillna(0).sort_index()
    fig2, ax2 = plt.subplots(figsize=(9, 3.8))
    comp.plot.bar(ax=ax2)
    ax2.set_xlabel("raza (entre comillas, para ver los espacios)")
    ax2.set_ylabel("cantidad de vacas")
    ax2.set_title("Raza en la versión limpia y en la cruda")
    ax2.set_xticks(range(len(comp)))
    ax2.set_xticklabels([f'"{r}"' for r in comp.index], rotation=30, ha="right")
    fig2.tight_layout()
    fig2
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5. Conocimiento del dominio

    El dominio es un contenido: se relevan actores, procesos, vocabulario y reglas del negocio. Sin eso no sabés qué valor es raro ni qué decisión importa.
    """)
    return


@app.cell
def _(mo):
    mo.callout(mo.md("**Pensalo:** ¿Por qué no alcanza con leer el diccionario de datos para entender el tambo?"), kind="info")
    return


if __name__ == "__main__":
    app.run()
