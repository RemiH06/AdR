"""Genera la presentación PixelForge_Presentacion.pptx.

Uso: python figuras.py && python presentacion.py
Las gráficas salen de figuras/ (las genera figuras.py con los mismos modelos del notebook).
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

PROY = Path(__file__).resolve().parent
FIG = PROY / "figuras"
SALIDA = PROY / "PixelForge_Presentacion.pptx"

DARK, LIGHT, LIGHT2 = "1B1F3B", "F7F5F0", "ECE8DF"
ACCENT_TXT, BLUE_TXT, BODY, MUTED = "B4471A", "1B64BE", "4A5068", "646876"
PEACH, SOFT_ORANGE, DARK_BODY = "FBE0D2", "F7A479", "C9CCD8"
FONT = "Arial"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
n_slide = 0


def rgb(h):
    return RGBColor.from_string(h)


def texto(s, x, y, w, h, partes, size=18, color=BODY, bold=False, anchor=MSO_ANCHOR.TOP, spacing=1.15):
    """Caja de texto. `partes` es un str o una lista de párrafos; cada párrafo, str o lista de (texto, bold)."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    parrafos = [partes] if isinstance(partes, str) else partes
    for i, par in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = spacing
        if i:
            p.space_before = Pt(size * 0.5)
        for t, b in ([(par, bold)] if isinstance(par, str) else par):
            r = p.add_run()
            r.text = t
            r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), b, rgb(color)
    return tb


def caja(s, x, y, w, h, fill, radio=0.08):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = radio
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    sh.line.fill.background(); sh.shadow.inherit = False
    return sh


def tarjeta(s, x, y, w, h, num, lbl, num_color=DARK, num_size=36, fill=LIGHT2):
    caja(s, x, y, w, h, fill)
    texto(s, x + 0.22, y + 0.18, w - 0.44, 0.6, num, num_size, num_color, True)
    texto(s, x + 0.22, y + 0.18 + num_size / 72 * 1.25, w - 0.44, h - 0.9, lbl, 14, BODY)


def reco(s, x, y, w, h, tag, txt):
    caja(s, x, y, w, h, DARK)
    texto(s, x + 0.25, y + 0.2, w - 0.5, 0.3, tag.upper(), 13, SOFT_ORANGE, True)
    texto(s, x + 0.25, y + 0.55, w - 0.5, h - 0.7, txt, 16, LIGHT)


def figura(s, nombre, x, y, w, alt):
    pic = s.shapes.add_picture(str(FIG / f"{nombre}.png"), Inches(x), Inches(y), width=Inches(w))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def tabla(s, x, y, w, filas, anchos, size=14, alto_fila=0.4):
    t = s.shapes.add_table(len(filas), len(filas[0]), Inches(x), Inches(y), Inches(w), Inches(alto_fila * len(filas))).table
    for j, a in enumerate(anchos):
        t.columns[j].width = Inches(w * a)
    t.rows[0].height = Inches(0.45)
    for i, fila in enumerate(filas):
        for j, val in enumerate(fila):
            c = t.cell(i, j)
            c.fill.solid(); c.fill.fore_color.rgb = rgb(LIGHT2 if i == 0 else LIGHT)
            c.margin_left = c.margin_right = Inches(0.1); c.margin_top = c.margin_bottom = Inches(0.05)
            tf = c.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            for k, (txt, b) in enumerate([(val, i == 0)] if isinstance(val, str) else val):
                r = p.add_run(); r.text = txt
                r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), b, rgb(DARK)
    return t


def diapositiva(eyebrow, titulo, pie, notas, fondo=LIGHT, oscuro=False):
    global n_slide
    n_slide += 1
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(fondo)
    if eyebrow:
        texto(s, 0.6, 0.45, 12.1, 0.3, eyebrow.upper(), 13, "8DBBF2" if oscuro else BLUE_TXT, True)
    if titulo:
        texto(s, 0.6, 0.8, 12.1, 0.9, titulo, 34, LIGHT if oscuro else DARK, True)
    if pie:
        col = "A9ADBD" if oscuro else MUTED
        texto(s, 0.6, 6.95, 9, 0.3, f"PixelForge Studios · {pie}", 12, col)
        texto(s, 11.7, 6.95, 1.0, 0.3, str(n_slide), 12, col).text_frame.paragraphs[0].alignment = 3  # derecha
    s.notes_slide.notes_text_frame.text = notas
    return s


# 1. Portada
s = diapositiva(None, None, None, "Presentación para la dirección de PixelForge. Cuatro preguntas de cuatro áreas (Monetización, Marketing, Engagement y Producto), cada una resuelta con un modelo distinto. Cada conclusión trae cuánto cambia el resultado y qué tanta confianza tenemos.", DARK, True)
texto(s, 0.9, 2.3, 11, 0.4, "ANÁLISIS DE REGRESIÓN · ITESO · EQUIPO 1", 14, "8DBBF2", True)
texto(s, 0.9, 2.75, 11.5, 1.0, "PixelForge Studios", 56, LIGHT, True)
texto(s, 0.9, 3.95, 10, 1.0, "Por qué cada vez cuesta más crecer, y qué hacer: cuatro problemas de negocio resueltos con datos", 24, "E6E3DA")
texto(s, 0.9, 5.2, 11, 0.4, "[Integrantes del equipo] · 3 de diciembre de 2026", 16, "A9ADBD")

# 2. La empresa
s = diapositiva("La empresa", "Los anuncios traen jugadores, pero poco dinero", "La empresa",
                "PixelForge es un estudio mexicano con un juego móvil gratuito; vive solo de compras dentro del juego (skins, pase de temporada, monedas). El director está preocupado porque cada vez cuesta más conseguir jugadores y el ingreso por jugador no crece. La gráfica resume el problema: los anuncios traen casi la mitad de los jugadores (46%) pero solo una cuarta parte del ingreso (25%). Los referidos traen 19% y dejan 36%. Y desde marzo, la Temporada 3 cambió el sistema de progresión. Las cuatro preguntas que siguen salen de aquí.")
for k, (num, lbl) in enumerate([("3,015", "jugadores nuevos entre junio de 2025 y agosto de 2026, en MX, CO, AR y CL"),
                                ("16%", "han pagado algo; todas las compras ocurren en su primer mes"),
                                ("$191,125", "de ingreso neto. El 1 de marzo de 2026, la Temporada 3 cambió la progresión")]):
    tarjeta(s, 0.6, 1.9 + k * 1.6, 4.2, 1.45, num, lbl)
figura(s, "f1_canal", 5.3, 1.95, 7.4, "Instalaciones y porcentaje del ingreso por canal: anuncios traen 46% de las instalaciones y 25% del ingreso; orgánico 35% y 39%; referido 19% y 36%")

# 3. Datos
s = diapositiva("Los datos", "Antes de modelar: los sistemas traían errores", "Preparación de datos",
                "La decisión más importante es la de los minutos imposibles: la sesión sí ocurrió (tiene fecha y niveles), solo la duración está mal registrada. Si la borrábamos, bajaba artificialmente el número de sesiones (problema 3) y alteraba el tiempo de vida (problema 4). Los valores 600, 900 y 1440 son exactamente 10, 15 y 24 horas: son valores que pone el sistema cuando la sesión no se cerró bien. Los reembolsos coinciden uno a uno con una compra previa, así que el gasto es neto. A quien le falta la edad lo dejamos como categoría propia para no inventar datos ni perder jugadores.")
tabla(s, 0.6, 1.9, 12.1, [
    ["Problema encontrado", "Registros", "Qué hicimos"],
    ["Jugadores duplicados (copias exactas)", "20", "Quitados"],
    ["País escrito de 10 formas («México», «mexico », con acento mal codificado…)", "368", "Unificado a MX, CO, AR, CL"],
    ["Dispositivo con mayúsculas mezcladas", "346", "Unificado a Android / iOS"],
    ["Fechas de instalación en DD/MM/AAAA", "90", "Leídas como día/mes"],
    ["Sesiones duplicadas", "2,022", "Quitadas"],
    ["Minutos imposibles: negativos, 0, o 600/900/1440 exactos", "950", "Se conserva la sesión; la duración queda como faltante"],
    ["Montos con «$» y reembolsos negativos", "55 y 22", "Gasto = compras − reembolsos"],
    ["Edad faltante", "135", "Categoría «Desconocido»"]], [0.5, 0.12, 0.38], 15, 0.44)
texto(s, 0.6, 6.25, 12.1, 0.4, "Todas las decisiones, con sus alternativas, están en la bitácora del notebook (D1 a D28).", 13, MUTED)

# 4. P1 datos
s = diapositiva("Problema 1 · Monetización", "¿A quién le mandamos la oferta del día 8?", "Problema 1 · Monetización",
                "Definimos el problema así: el día 8 la empresa ya sabe quién pagó en la primera semana (181 jugadores), así que no tiene sentido ofertarles. Nos quedamos con los 2,834 que no han pagado y predecimos si pagan entre el día 7 y el 29, usando solo lo que se sabe el día 7. La gráfica muestra la señal más fuerte: quien vuelve más días en su primera semana paga muchísimo más. Y la cuenta de negocio: si la oferta cuesta 8 pesos y un pagador vale 420, basta 1.9% de probabilidad para que valga la pena mandarla. Eso ya nos dice que el umbral va a ser bajo.")
texto(s, 0.6, 1.95, 5.2, 1.1, [[("De los 2,834 jugadores que no pagaron en su primera semana, ", False), ("314 (11%)", True), (" pagan entre el día 7 y el 29.", False)]], 18)
tarjeta(s, 0.6, 3.25, 2.5, 1.3, "$8", "costo de cada oferta")
tarjeta(s, 3.3, 3.25, 2.5, 1.3, "$420", "vale un pagador")
tarjeta(s, 0.6, 4.75, 5.2, 1.6, "p > 1.9%", "basta esa probabilidad de pagar para que una oferta se pague sola (8 ÷ 420)", ACCENT_TXT)
figura(s, "f2_p1_dias", 6.2, 2.0, 6.5, "Porcentaje que paga según los días que volvió en su primera semana: sube de casi 0 con 1 día a más de 40% con 7 días")

# 5. P1 modelo
s = diapositiva("Problema 1 · Monetización", "Lo que distingue a quien paga: volver y tener amigos", "Problema 1 · Monetización",
                "Por qué logística: la respuesta es binaria (paga o no paga) y la necesitamos para dos cosas, entender qué distingue a quien paga y tener una probabilidad por jugador. Los cuatro efectos significativos al 5%: cada día adicional que vuelve en su primera semana multiplica sus momios de pagar por 1.73; cada amigo, por 1.47; iOS por 2.6; referido por 1.6. Horas jugadas y niveles dejan de importar una vez que sabemos cuántos días volvió: lo que cuenta es la constancia, no el maratón. Supuestos revisados: una fila por jugador, sin multicolinealidad (quitamos sesiones porque tenía VIF de 12.9 y repetía las horas), linealidad del logit por deciles y 14.7 eventos por parámetro.")
texto(s, 0.6, 1.9, 12.1, 0.8, [[("Modelo: regresión logística. ", True), ("La respuesta es sí/no; da el efecto de cada factor (en momios) y una probabilidad por jugador para decidir a quién ofertar.", False)]], 18)
for k, (num, lbl) in enumerate([("+73%", "momios de pagar por cada día que vuelve en la semana 1 (IC 95%: +45% a +106%)"),
                                ("+47%", "por cada amigo que agrega en la semana 1 (+24% a +76%)"),
                                ("×2.6", "si juega en iOS en vez de Android (×1.9 a ×3.7)"),
                                ("+62%", "si llegó referido en vez de orgánico (+6% a +147%)")]):
    tarjeta(s, 0.6 + k * 3.075, 2.85, 2.875, 2.1, num, lbl)
texto(s, 0.6, 5.2, 12.1, 0.8, [[("En probabilidad: un jugador de Android que llegó solo y volvió 2 días paga con ", False), ("1.5%", True), ("; uno de iOS referido que volvió 5 días, con ", False), ("25.5%", True), (".", False)]], 18)
texto(s, 0.6, 6.15, 12.1, 0.5, "No influyen (p > 0.05): horas jugadas, niveles, país, edad ni la Temporada 3. Modelo significativo en conjunto: razón de verosimilitud p ≈ 10⁻⁷⁶.", 13, MUTED)

# 6. P1 umbral
s = diapositiva("Problema 1 · Monetización", "Umbral de 3%: más ganancia con 37% menos ofertas", "Problema 1 · Monetización",
                "Comparamos umbrales por la ganancia de la campaña en datos de prueba: pagadores alcanzados por 420 menos ofertas por 8. El umbral de 0.5, el que usa cualquier clasificador por defecto, solo encuentra a 1 de cada 4 pagadores y deja 23 mil pesos sobre la mesa. Como la oferta es barata y el pagador vale mucho, conviene equivocarse por exceso: con 3% se alcanza al 96% de los que pagarán y se ahorran 311 ofertas frente a mandarla a todos. La curva es plana entre 2% y 5%, así que la decisión no depende de un número exacto. Limitación: suponemos que el pagador vale 420 gracias a la oferta; si iba a pagar de todos modos, el beneficio real es menor. Por eso proponemos un grupo de control.")
figura(s, "f3_p1_ganancia", 0.6, 2.0, 6.6, "Ganancia de la campaña según el umbral en datos de prueba: máxima en 3% con 33,480 pesos; con 50% cae a 10,180")
tabla(s, 7.5, 1.95, 5.2, [["Umbral", "Ofertas", "Pagadores", "Ganancia"], ["A todos", "851", "94", "$32,672"],
                          [[("3%", True)], "540", "90", "$33,480"], ["50%", "40", "25", "$10,180"]], [0.22, 0.22, 0.29, 0.27], 15, 0.42)
texto(s, 7.5, 3.85, 5.2, 0.8, "Datos de prueba: 851 jugadores que el modelo no vio. AUC = 0.86: ordena bien a 86 de cada 100 pares pagador/no pagador.", 13, MUTED)
reco(s, 7.5, 4.75, 5.2, 1.6, "Recomendación", "Ofertar el día 8 a quien tenga 3% o más de probabilidad: 63% de los jugadores, 96% de los que pagarán.")

# 7. P2 datos
s = diapositiva("Problema 2 · Marketing", "¿Los jugadores de anuncios gastan menos?", "Problema 2 · Marketing",
                "Marketing dice que los de anuncios gastan igual; Finanzas dice que menos. Tomamos a los pagadores que ya tienen 90 días completos (instalaron antes del 2 de julio) y usamos el gasto neto, compras menos reembolsos. El gasto está muy sesgado (media 361, mediana 199), por eso trabajamos en logaritmo. El ANOVA ya rechaza que los tres canales gasten igual y Tukey dice que la diferencia está en anuncios. Supuestos: Levene no rechaza varianzas iguales (p = 0.20); Shapiro rechaza normalidad, pero con 411 jugadores y asimetría en log casi cero, el ANOVA es robusto. Pero el ANOVA no controla nada: falta ver si la diferencia es del canal o de quién llega por él.")
figura(s, "f5_p2_gasto", 0.6, 1.95, 5.3, "Cajas del gasto a 90 días por canal en escala logarítmica: anuncios con la mediana más baja")
texto(s, 6.4, 1.95, 6.3, 0.5, "Gasto mediano de 411 pagadores (90 días):", 18)
for k, (num, lbl, col) in enumerate([("$149", "Anuncios", ACCENT_TXT), ("$208", "Orgánico", DARK), ("$298", "Referido", DARK)]):
    tarjeta(s, 6.4 + k * 2.15, 2.55, 2.0, 1.2, num, lbl, col)
texto(s, 6.4, 4.05, 6.3, 0.8, [[("ANOVA ", True), ("(H₀: los tres canales gastan igual): F = 9.4, p < 0.001, ", False), ("se rechaza.", True)]], 18)
texto(s, 6.4, 4.95, 6.3, 1.2, [[("Tukey: ", True), ("anuncios gasta 33% menos que orgánico (p = 0.004) y menos que referido (p < 0.001); orgánico y referido no difieren.", False)]], 18)

# 8. P2 modelo
s = diapositiva("Problema 2 · Marketing", "Finanzas tiene razón, aun con el mismo perfil", "Problema 2 · Marketing",
                "La regresión responde lo que el ANOVA no puede: si la diferencia es del canal o de quién llega por él. Con dispositivo, país, edad, temporada y actividad fijos, el efecto de anuncios se mantiene en −35%, casi igual que en el ANOVA (−33%). Eso pasa porque los de anuncios no son distintos en dispositivo ni país. Prueba de una cola, H₀: anuncios gasta igual que orgánico (Marketing); H₁: gasta menos (Finanzas); t = −2.90, p = 0.002, se rechaza H₀. En pesos, con la corrección de Duan, 260 contra 400. Por qué log: con el gasto en pesos fallan RESET, Breusch-Pagan y Jarque-Bera; en log pasan los tres, Durbin-Watson de 2.1 y VIF máximo de 2.2. Si preguntan por el R² bajo: la pregunta es comparar grupos, no pronosticar a cada jugador, y para eso el modelo sí es confiable.")
texto(s, 0.6, 1.9, 5.6, 1.3, "−35%", 96, ACCENT_TXT, True)
texto(s, 0.6, 3.35, 5.6, 1.7, "gastan los pagadores de anuncios frente a los orgánicos con el mismo dispositivo, país, edad, temporada y actividad (IC 95%: −13% a −52%; p = 0.002).", 18)
texto(s, 0.6, 5.2, 5.6, 0.5, [[("≈ $260 contra $400", True), (" por pagador en 90 días.", False)]], 18)
texto(s, 6.6, 1.95, 6.1, 1.1, [[("Modelo: regresión lineal sobre log(gasto). ", True), ("En pesos falla tres supuestos; en log los cumple todos y cada efecto se lee como %.", False)]], 18)
tarjeta(s, 6.6, 3.2, 2.95, 1.5, "+70%", "iOS frente a Android (+32% a +119%)")
tarjeta(s, 9.75, 3.2, 2.95, 1.5, "−29%", "Colombia frente a México (−3% a −48%)")
texto(s, 6.6, 4.95, 6.1, 1.3, "Jugar más días o tener más amigos no cambia cuánto gastan. R² = 0.13: el modelo compara bien grupos, pero no predice a un jugador (en prueba, MAE de $266 contra $275 del promedio).", 14, MUTED)

# 9. P2 conclusión
s = diapositiva("Problema 2 · Marketing", "Cada instalación por anuncio deja la mitad", "Problema 2 · Marketing",
                "Juntando los problemas 1 y 2: el ingreso a 90 días por cada jugador instalado, pague o no. Este número es el techo de lo que vale la pena pagar por conseguir un jugador en cada canal. Si hoy el costo por instalación en anuncios es mayor que 33 pesos, cada jugador de anuncios se paga con pérdida. Un referido deja 100 pesos, tres veces más. La recomendación es mover presupuesto hacia referidos y, lo que quede en anuncios, segmentarlo hacia iOS, que gasta 70% más.")
figura(s, "f4_p2_instalacion", 0.6, 1.95, 5.3, "Ingreso a 90 días por jugador instalado: anuncios 33 pesos, orgánico 63, referido 100")
texto(s, 6.4, 1.95, 6.3, 1.3, [[("Los de anuncios pagan con menos frecuencia (12% contra 16% de los orgánicos) ", False), ("y", True), (", cuando pagan, gastan menos. Por cada jugador instalado, en 90 días:", False)]], 18)
texto(s, 6.4, 3.4, 6.3, 0.5, "Anuncios $33 · Orgánico $63 · Referido $100", 20, DARK, True)
reco(s, 6.4, 4.2, 6.3, 2.1, "Recomendación para Marketing", "No pagar más de ≈ $33 por instalación en anuncios; mover presupuesto a un programa de referidos, que vale 3 veces más por jugador; si se compran anuncios, segmentarlos hacia iOS.")

# 10. P3 datos y modelo
s = diapositiva("Problema 3 · Engagement", "¿Qué hace que un jugador regrese?", "Problema 3 · Engagement",
                "El equipo quiere rediseñar las primeras semanas. Para no confundir causa con efecto separamos los periodos: lo que hizo en la semana 1 explica cuántas veces regresa en las semanas 2 a 5. Si contáramos sesiones y amigos de la misma semana, más sesiones darían más amigos por pura oportunidad. El offset es el logaritmo de los días observados: 23 jugadores instalaron a finales de agosto y su ventana se corta antes. Usamos niveles y minutos POR SESIÓN, no totales, para medir ritmo y duración, que es lo que el diseño controla. Poisson supone media igual a varianza; aquí la varianza es 12 veces la media. La prueba de razón de verosimilitud entre Poisson y binomial negativa da p ≈ 0: hace falta el parámetro de dispersión.")
for k, (num, lbl, col) in enumerate([("24%", "no regresa ni una vez en las semanas 2 a 5", ACCENT_TXT),
                                     ("12.2", "sesiones en promedio en las semanas 2 a 5", DARK),
                                     ("×12", "la varianza frente a la media: hay mucha diferencia entre jugadores", DARK)]):
    tarjeta(s, 0.6 + k * 4.1, 1.9, 3.9, 1.4, num, lbl, col)
caja(s, 0.6, 3.55, 5.6, 1.5, LIGHT2)
texto(s, 0.85, 3.7, 5.1, 0.3, "LO QUE EXPLICA", 13, BLUE_TXT, True)
texto(s, 0.85, 4.05, 5.1, 0.8, "Semana 1 (días 0-6): amigos, niveles por sesión, minutos por sesión, canal, dispositivo, país, edad, temporada", 15, DARK)
flecha = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.35), Inches(4.05), Inches(0.6), Inches(0.35))
flecha.fill.solid(); flecha.fill.fore_color.rgb = rgb(BLUE_TXT); flecha.line.fill.background()
caja(s, 7.1, 3.55, 5.6, 1.5, PEACH)
texto(s, 7.35, 3.7, 5.1, 0.3, "LO QUE CONTAMOS", 13, BLUE_TXT, True)
texto(s, 7.35, 4.05, 5.1, 0.8, "Sesiones de las semanas 2 a 5 (días 7-34), por día observado", 15, DARK)
texto(s, 0.6, 5.3, 12.1, 1.4, [[("Modelo: binomial negativa con offset. ", True), ("Es un conteo con muchos ceros. Poisson no sirve porque su varianza real es 9 veces la que supone (χ²/gl = 9.1), y eso inflaría las significancias. La binomial negativa la corrige (0.57) y baja el AIC de 29,189 a 14,407.", False)]], 18)

# 11. P3 resultados
s = diapositiva("Problema 3 · Engagement", "Avanzar y jugar más por sesión al inicio hace volver", "Problema 3 · Engagement",
                "Los efectos son razones de tasas: cuántas veces cambia el número esperado de sesiones. Todo con IC al 95% y p menor a 0.01. Lo que más pesa es sentir avance: un nivel más por sesión, +54%; diez minutos más por sesión, +58%. Los de anuncios regresan 19% menos y los que llegaron después de la Temporada 3, 16% menos, aunque su primera semana es idéntica a la de antes: mismo ritmo, misma duración, mismos amigos. La caída llega después, y eso lo medimos en el problema 4. Sobre los amigos: si además controlamos por las sesiones de la semana 1, su efecto baja a +1.6% y deja de ser significativo. Quien agrega amigos es quien ya juega seguido. Limitación: es observacional; validar cada cambio con una prueba A/B. Poisson predice casi igual en promedio, pero subestima los errores estándar; por eso interpretamos con la binomial negativa.")
figura(s, "f6_p3_irr", 0.6, 2.05, 6.5, "Cambio en sesiones de las semanas 2 a 5: +58% por 10 minutos más por sesión, +54% por un nivel más por sesión, +19% por un amigo, −19% si llegó por anuncio, −16% después de T3")
texto(s, 7.4, 1.95, 5.3, 1.1, [[("Para el jugador promedio, ", False), ("un nivel más por sesión", True), (" en la semana 1 son ", False), ("≈ 6.6 sesiones más", True), (" en el mes siguiente.", False)]], 18)
texto(s, 7.4, 3.2, 5.3, 1.6, "Dispositivo, país y edad no influyen. El efecto de los amigos desaparece si se controla por cuánto jugó la semana 1: va de la mano del hábito temprano. En prueba, error medio de 8.6 sesiones contra 9.8 del promedio.", 14, MUTED)
reco(s, 7.4, 4.85, 5.3, 1.5, "Recomendación para el rediseño", "Que cada sesión de la semana 1 termine con un nivel nuevo, sesiones iniciales más largas y amigos como parte del hábito.")

# 12. P4 datos
s = diapositiva("Problema 4 · Producto", "Desde la Temporada 3 se pierden más rápido", "Problema 4 · Producto",
                "Construimos para cada jugador cuántos días siguió jugando y si ya se perdió. Se pierde si pasan más de 14 días entre una sesión y la siguiente, o si su última sesión fue más de 14 días antes del corte. Los que siguen activos están censurados: no sabemos cuándo se irán, y Kaplan-Meier lo toma en cuenta. Decisión clave: 308 jugadores (10%) regresan después de perderse. Contamos su primera pérdida porque es la definición de la empresa: a los 14 días ya se le trata como perdido. Ignorar el hueco alargaría su tiempo artificialmente. En general, un jugador nuevo dura una mediana de 22 días y al día 90 queda el 17%. La diferencia entre antes y después de la Temporada 3 es grande y muy significativa.")
figura(s, "f7_p4_km", 0.6, 1.95, 6.6, "Curvas de Kaplan-Meier: después de la Temporada 3 la proporción que sigue jugando cae más rápido; al día 30, 35% contra 45%")
tarjeta(s, 7.5, 1.95, 2.5, 1.35, "25 → 16", "días de vida mediana")
tarjeta(s, 10.2, 1.95, 2.5, 1.35, "−10 pts", "siguen jugando al día 30: 45% → 35%")
tarjeta(s, 7.5, 3.5, 5.2, 1.35, "≈ 100", "jugadores menos activos al mes por cada 1,000 instalaciones", ACCENT_TXT)
texto(s, 7.5, 5.1, 5.2, 1.2, "Perdido = más de 14 días sin jugar. 226 siguen activos (censurados). Log-rank, H₀: curvas iguales: χ² = 40.8, p ≈ 10⁻¹⁰, se rechaza.", 14, MUTED)

# 13. P4 Cox
s = diapositiva("Problema 4 · Producto", "Con todo lo demás igual, T3 sube 30% el riesgo", "Problema 4 · Producto",
                "Kaplan-Meier compara grupos de uno en uno; Cox mide el efecto de cada factor controlando los demás y usa la información de los censurados. Un HR de 1.30 significa que, en cualquier día, un jugador que llegó después de T3 tiene 30% más riesgo de perderse que uno de antes con el mismo canal, dispositivo, país, edad y forma de jugar. La primera semana se juega igual antes y después (problema 3): el golpe llega desde la semana 2, cuando entra la nueva progresión. Supuesto de riesgos proporcionales: las curvas log-log son paralelas y Schoenfeld no lo rechaza para ningún factor de la conclusión; solo Argentina y edad desconocida, que son menores. C-index de 0.62: moderado, pero estable entre entrenamiento y prueba (sin sobreajuste). Limitación: comparamos por fecha de instalación; los de antes que seguían activos en marzo también vivieron T3, así que el efecto real puede ser mayor. El 10% regresa por su cuenta: hay jugadores recuperables.")
figura(s, "f8_p4_hr", 0.6, 2.05, 6.5, "Cambio en el riesgo diario de perderse: +30% después de T3, +27% si llegó por anuncio, −17% iOS, −26% por un nivel más por sesión, −28% por 10 minutos más por sesión, −37% si llegó referido")
texto(s, 7.4, 1.95, 5.3, 0.8, [[("Modelo: regresión de Cox. ", True), ("Mide cada factor a la vez y respeta a los jugadores que siguen activos.", False)]], 17)
texto(s, 7.4, 2.85, 5.3, 1.1, [[("T3: ", False), ("HR = 1.30", True), (" (IC 95%: 1.18 a 1.43). No es por quién llegó: canal, dispositivo y forma de jugar están controlados.", False)]], 17)
texto(s, 7.4, 4.05, 5.3, 0.9, "Riesgos proporcionales: se cumplen (Schoenfeld p = 0.68 para T3). C-index de 0.62 en prueba, igual que en entrenamiento; separa 3 grupos de riesgo (p ≈ 10⁻²⁷).", 13, MUTED)
reco(s, 7.4, 5.0, 5.3, 1.35, "Recomendación para Producto", "Revisar la dificultad de T3 a partir de la semana 2 y alertar a quien lleva 7 a 10 días sin jugar.")

# 14. Estrategias
s = diapositiva("Estrategias", "Cinco estrategias con presupuesto ilimitado", "Estrategias",
                "Cada estrategia sale de un resultado con número. La 1 y la 2 son las de mayor impacto: la 1 ataca que se compran jugadores que valen menos; la 2, que desde la Temporada 3 se pierden más rápido. La 3 se puede lanzar mañana y, con el grupo de control, resuelve nuestra principal limitación del problema 1. La 4 y la 5 son de producto y sirven para validar con pruebas A/B que las asociaciones que encontramos sí son causales.", LIGHT2)
tabla(s, 0.6, 1.85, 12.1, [
    ["Estrategia", "Qué la respalda"],
    [[("1. Pasar presupuesto de anuncios a referidos", True), (", con recompensa para quien invita y para el invitado", False)],
     "Un referido deja $100 en 90 días contra $33 de un anuncio (P2); dura 40 días contra 15 (P4) y tiene +62% de momios de pagar (P1)"],
    [[("2. Rediseñar la progresión de T3 desde la semana 2", True), (": dificultad más suave y un nivel nuevo por sesión", False)],
     "T3 sube 30% el riesgo de perderse y la semana 1 no cambió (P3, P4); cada nivel más por sesión: −26% de riesgo y +54% de sesiones"],
    [[("3. Oferta del día 8 con umbral de 3% y grupo de control", True), (" (10% de los elegibles sin oferta)", False)],
     "Máxima ganancia en prueba y 96% de los pagadores alcanzados (P1); el control mide cuánto pago provoca la oferta"],
    [[("4. Una primera semana que cree el hábito", True), (": recompensa por volver cada día y por invitar amigos", False)],
     "Cada día que vuelve en la semana 1: +73% de momios de pagar (P1); el hábito temprano se arrastra a las semanas 2 a 5 (P3)"],
    [[("5. Reactivar antes del día 14", True), (": notificaciones o regalos a los 7 a 10 días sin jugar", False)],
     "10% regresa solo después de perderse (P4): hay jugadores recuperables"]], [0.44, 0.56], 15, 0.8)

# 15. Cierre
s = diapositiva("Para llevarse", "Pagar por referidos y suavizar la Temporada 3", "Cierre",
                "Resumen en una frase por área. Monetización: ofertar con umbral de 3%. Marketing: Finanzas tiene razón; mover presupuesto a referidos. Engagement: ritmo de niveles y duración por sesión al inicio. Producto: T3 cuesta jugadores desde la semana 2. Limitaciones honestas: es observacional, el valor del pagador es un supuesto y el modelo de gasto no predice individuos. Todo el código y la bitácora de decisiones están en el notebook.", DARK, True)
texto(s, 0.6, 2.0, 5.8, 0.5, "Lo que sabemos", 22, LIGHT, True)
texto(s, 0.6, 2.6, 5.8, 2.2, "Anuncios: −35% de gasto y +27% de riesgo de perderse. T3: +30% de riesgo. La constancia de la semana 1 predice el pago y el regreso.", 18, DARK_BODY)
texto(s, 6.9, 2.0, 5.8, 0.5, "Limitaciones", 22, LIGHT, True)
texto(s, 6.9, 2.6, 5.8, 2.6, "Datos observacionales: asociaciones, no causas, así que cada cambio va con prueba A/B. El valor de $420 supone que la oferta provoca el pago. El modelo de gasto compara grupos, no predice jugadores.", 18, DARK_BODY)
texto(s, 0.6, 5.4, 6, 0.7, "Preguntas", 32, SOFT_ORANGE, True)

prs.save(SALIDA)
print(f"Guardado {SALIDA.name} con {len(prs.slides)} diapositivas")
