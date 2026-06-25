import pygame
import random
import math
import sys
import os
import numpy as np
from pygame.locals import *

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

ANCHO = 900
ALTO = 680
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Bluey - La Aventura")
reloj = pygame.time.Clock()

NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
AZUL = (83, 168, 226)
AZUL_CLARO = (137, 207, 240)
AZUL_BLUEY = (137, 196, 244)
AZUL_OSCURO = (0, 82, 136)
NARANJA = (255, 140, 50)
NARANJA_CHILLI = (245, 155, 85)
ROJO = (220, 50, 50)
VERDE = (50, 200, 100)
VERDE_HIERBA = (80, 180, 60)
AMARILLO = (255, 215, 0)
MARRON = (139, 90, 43)
MARRON_BANDIT = (120, 85, 45)
ROSADO = (255, 150, 200)
ROSADO_BINGO = (255, 160, 180)
CELESTE = (173, 216, 230)
CIELO = (150, 210, 250)
GRIS = (200, 200, 200)
VIOLETA = (147, 112, 219)
PIEL = (255, 220, 180)

FUENTE_TITULO = pygame.font.SysFont("Arial Black", 48)
FUENTE_SUBTITULO = pygame.font.SysFont("Arial", 28)
FUENTE_TEXTO = pygame.font.SysFont("Arial", 22)
FUENTE_DIALOGO = pygame.font.SysFont("Arial", 20)
FUENTE_PEQ = pygame.font.SysFont("Arial", 16)
FUENTE_INSTRUCCIONES = pygame.font.SysFont("Arial", 18)

class Sonidos:
    def __init__(self):
        self.sonidos = {}
        self.generar_sonidos()

    def generar_tono(self, freq, duracion=0.15, volumen=0.3):
        sample_rate = 22050
        n_samples = int(sample_rate * duracion)
        t = np.arange(n_samples, dtype=np.float32)
        onda = np.sin(2 * np.pi * freq * t / sample_rate)
        onda *= volumen * 32767
        onda = onda.astype('<i2')
        try:
            buf = pygame.sndarray.make_sound(onda)
        except ValueError:
            onda2 = np.column_stack((onda, onda))
            buf = pygame.sndarray.make_sound(onda2)
        return buf

    def generar_sonidos(self):
        self.sonidos["salto"] = self.generar_tono(523, 0.1)
        self.sonidos["punto"] = self.generar_tono(659, 0.08)
        self.sonidos["error"] = self.generar_tono(200, 0.2)
        self.sonidos["win"] = self.generar_tono(784, 0.3)
        self.sonidos["click"] = self.generar_tono(440, 0.05)
        self.sonidos["globo"] = self.generar_tono(350, 0.15)
        self.sonidos["xilofono"] = self.generar_tono(880, 0.3)
        self.sonidos["fiesta"] = self.generar_tono(1047, 0.5, 0.2)

    def reproducir(self, nombre):
        if nombre in self.sonidos:
            self.sonidos[nombre].play()

sonidos = Sonidos()

def dibujar_bluey(superficie, x, y, tamano=40, mirando_derecha=True):
    t = tamano
    cx, cy = x, y
    dir = 1 if mirando_derecha else -1

    pygame.draw.ellipse(superficie, AZUL_BLUEY, (cx - t//2, cy - t//3, t, int(t*0.9)))
    pygame.draw.circle(superficie, AZUL_BLUEY, (cx, cy - t//2), t//2)

    for d in [-1, 1]:
        pygame.draw.ellipse(superficie, AZUL_BLUEY, (cx + d*t//3 - 5, cy - t//2 - 10, 10, 14))

    pygame.draw.ellipse(superficie, AZUL_OSCURO, (cx + dir*4 - 6, cy - t//2 - 4, 14, 10))
    pygame.draw.circle(superficie, BLANCO, (cx + dir*5, cy - t//2 - 2), 5)
    pygame.draw.circle(superficie, NEGRO, (cx + dir*6, cy - t//2 - 2), 3)
    pygame.draw.circle(superficie, BLANCO, (cx + dir*8 - 2, cy - t//2 - 4), 2)

    pygame.draw.ellipse(superficie, AZUL_OSCURO, (cx - dir*12 - 6, cy - t//2 - 4, 14, 10))
    pygame.draw.circle(superficie, BLANCO, (cx - dir*11, cy - t//2 - 2), 5)
    pygame.draw.circle(superficie, NEGRO, (cx - dir*10, cy - t//2 - 2), 3)
    pygame.draw.circle(superficie, BLANCO, (cx - dir*8 - 2, cy - t//2 - 4), 2)

    pygame.draw.ellipse(superficie, NEGRO, (cx - 8, cy - t//4 + 2, 16, 8))

    pygame.draw.ellipse(superficie, AZUL_BLUEY, (cx - t//2 - 4, cy + t//6, 10, 20))
    pygame.draw.ellipse(superficie, AZUL_BLUEY, (cx + t//2 - 6, cy + t//6, 10, 20))

    for dx in [-t//4, t//4]:
        pygame.draw.ellipse(superficie, AZUL_OSCURO, (cx + dx - 3, cy + t//2 + 2, 6, 10))

    etiqueta = FUENTE_PEQ.render("Bluey", True, AZUL_OSCURO)
    superficie.blit(etiqueta, (cx - etiqueta.get_width()//2, cy + t - 10))

def dibujar_bingo(superficie, x, y, tamano=35, mirando_derecha=True):
    t = tamano
    cx, cy = x, y
    dir = 1 if mirando_derecha else -1

    pygame.draw.ellipse(superficie, ROSADO_BINGO, (cx - t//2, cy - t//3, t, int(t*0.9)))
    pygame.draw.circle(superficie, ROSADO_BINGO, (cx, cy - t//2), t//2)

    for d in [-1, 1]:
        pygame.draw.ellipse(superficie, ROSADO_BINGO, (cx + d*t//3 - 5, cy - t//2 - 10, 10, 14))

    pygame.draw.ellipse(superficie, (200, 100, 120), (cx + dir*4 - 6, cy - t//2 - 4, 14, 10))
    pygame.draw.circle(superficie, BLANCO, (cx + dir*5, cy - t//2 - 2), 5)
    pygame.draw.circle(superficie, NEGRO, (cx + dir*6, cy - t//2 - 2), 3)
    pygame.draw.circle(superficie, BLANCO, (cx + dir*8 - 2, cy - t//2 - 4), 2)

    pygame.draw.ellipse(superficie, (200, 100, 120), (cx - dir*12 - 6, cy - t//2 - 4, 14, 10))
    pygame.draw.circle(superficie, BLANCO, (cx - dir*11, cy - t//2 - 2), 5)
    pygame.draw.circle(superficie, NEGRO, (cx - dir*10, cy - t//2 - 2), 3)

    pygame.draw.ellipse(superficie, NEGRO, (cx - 6, cy - t//4 + 2, 12, 7))

    pygame.draw.ellipse(superficie, ROSADO_BINGO, (cx - t//2 - 4, cy + t//6, 10, 20))
    pygame.draw.ellipse(superficie, ROSADO_BINGO, (cx + t//2 - 6, cy + t//6, 10, 20))

    for dx in [-t//4, t//4]:
        pygame.draw.ellipse(superficie, (200, 100, 120), (cx + dx - 3, cy + t//2 + 2, 6, 10))

    etiqueta = FUENTE_PEQ.render("Bingo", True, (200, 100, 120))
    superficie.blit(etiqueta, (cx - etiqueta.get_width()//2, cy + t - 10))

def dibujar_papa(superficie, x, y, tamano=45, mirando_derecha=True):
    t = tamano
    cx, cy = x, y
    dir = 1 if mirando_derecha else -1

    pygame.draw.ellipse(superficie, MARRON_BANDIT, (cx - t//2, cy - t//3, t, int(t*0.9)))
    pygame.draw.circle(superficie, MARRON_BANDIT, (cx, cy - t//2), t//2)

    for d in [-1, 1]:
        pygame.draw.ellipse(superficie, MARRON_BANDIT, (cx + d*t//3 - 5, cy - t//2 - 12, 10, 16))

    pygame.draw.ellipse(superficie, (80, 50, 20), (cx + dir*4 - 7, cy - t//2 - 4, 16, 12))
    pygame.draw.circle(superficie, BLANCO, (cx + dir*6, cy - t//2 - 1), 6)
    pygame.draw.circle(superficie, NEGRO, (cx + dir*7, cy - t//2 - 1), 3)

    pygame.draw.ellipse(superficie, (80, 50, 20), (cx - dir*14 - 7, cy - t//2 - 4, 16, 12))
    pygame.draw.circle(superficie, BLANCO, (cx - dir*12, cy - t//2 - 1), 6)
    pygame.draw.circle(superficie, NEGRO, (cx - dir*11, cy - t//2 - 1), 3)

    pygame.draw.ellipse(superficie, (60, 30, 10), (cx - 10, cy - t//4 + 5, 20, 10))

    pygame.draw.ellipse(superficie, MARRON_BANDIT, (cx - t//2 - 5, cy + t//6, 12, 22))
    pygame.draw.ellipse(superficie, MARRON_BANDIT, (cx + t//2 - 7, cy + t//6, 12, 22))

    for dx in [-t//4, t//4]:
        pygame.draw.ellipse(superficie, (80, 50, 20), (cx + dx - 4, cy + t//2 + 2, 8, 12))

    etiqueta = FUENTE_PEQ.render("Papá", True, (80, 50, 20))
    superficie.blit(etiqueta, (cx - etiqueta.get_width()//2, cy + t - 10))

def dibujar_mama(superficie, x, y, tamano=42, mirando_derecha=True):
    t = tamano
    cx, cy = x, y
    dir = 1 if mirando_derecha else -1

    pygame.draw.ellipse(superficie, NARANJA_CHILLI, (cx - t//2, cy - t//3, t, int(t*0.9)))
    pygame.draw.circle(superficie, NARANJA_CHILLI, (cx, cy - t//2), t//2)

    for d in [-1, 1]:
        pygame.draw.ellipse(superficie, NARANJA_CHILLI, (cx + d*t//3 - 5, cy - t//2 - 10, 10, 14))

    pygame.draw.ellipse(superficie, (200, 100, 50), (cx + dir*4 - 6, cy - t//2 - 4, 14, 10))
    pygame.draw.circle(superficie, BLANCO, (cx + dir*5, cy - t//2 - 2), 5)
    pygame.draw.circle(superficie, NEGRO, (cx + dir*6, cy - t//2 - 2), 3)

    pygame.draw.ellipse(superficie, (200, 100, 50), (cx - dir*12 - 6, cy - t//2 - 4, 14, 10))
    pygame.draw.circle(superficie, BLANCO, (cx - dir*11, cy - t//2 - 2), 5)
    pygame.draw.circle(superficie, NEGRO, (cx - dir*10, cy - t//2 - 2), 3)

    pygame.draw.ellipse(superficie, NEGRO, (cx - 8, cy - t//4 + 3, 16, 8))

    pygame.draw.ellipse(superficie, NARANJA_CHILLI, (cx - t//2 - 4, cy + t//6, 10, 20))
    pygame.draw.ellipse(superficie, NARANJA_CHILLI, (cx + t//2 - 6, cy + t//6, 10, 20))

    for dx in [-t//4, t//4]:
        pygame.draw.ellipse(superficie, (200, 100, 50), (cx + dx - 3, cy + t//2 + 2, 6, 10))

    etiqueta = FUENTE_PEQ.render("Mamá", True, (200, 100, 50))
    superficie.blit(etiqueta, (cx - etiqueta.get_width()//2, cy + t - 10))

def pantalla_instrucciones():
    paginas = [
        {
            "titulo": "Cómo Jugar - Bluey: La Aventura",
            "lineas": [
                "",
                "¡Bienvenido a la aventura de Bluey y su familia!",
                "Elige entre 3 mini-juegos inspirados en la serie.",
                "",
                "━━━ CONTROLES GENERALES ━━━",
                "  [1] [2] [3]  - Seleccionar juego en el menú",
                "  [H]          - Ver esta ayuda",
                "  [ESC]        - Volver al menú / Salir",
                "  [F]          - Pantalla completa",
                "",
            ]
        },
        {
            "titulo": "1. ¡Keepy Uppy!",
            "lineas": [
                "",
                "Basado en el episodio de Bluey",
                "",
                "━━━ OBJETIVO ━━━",
                "Mantén los globos en el aire el mayor tiempo posible.",
                "¡No dejes que toquen el piso!",
                "",
                "━━━ CONTROLES ━━━",
                "  ← →  o  A D   - Mover a Bluey",
                "  ESPACIO        - Saltar",
                "",
                "━━━ PUNTAJE ━━━",
                "  +1 punto por cada globo que toques",
                "  -1 vida si un globo cae al piso",
                "  Tienes 3 vidas y 45 segundos",
            ]
        },
        {
            "titulo": "2. Xilófono Mágico",
            "lineas": [
                "",
                "Basado en el episodio de Bluey",
                "",
                "━━━ OBJETIVO ━━━",
                "¡Memoriza la secuencia de notas musicales!",
                "Cada ronda la secuencia es más larga.",
                "",
                "━━━ CONTROLES ━━━",
                "  CLIC en las teclas de colores",
                "  para repetir la secuencia",
                "",
                "━━━ PUNTAJE ━━━",
                "  Avanzas de ronda si aciertas",
                "  Si te equivocas, vuelves a ronda 1",
            ]
        },
        {
            "titulo": "3. La Garra",
            "lineas": [
                "",
                "Basado en el episodio de Bluey",
                "",
                "━━━ OBJETIVO ━━━",
                "¡Atrapa todos los premios con la garra!",
                "Ayuda a Bluey a conseguir sus juguetes.",
                "",
                "━━━ CONTROLES ━━━",
                "  ← →           - Mover la garra",
                "  ESPACIO        - Bajar la garra",
                "",
                "━━━ PUNTAJE ━━━",
                "  +1 premio por cada juguete atrapado",
                "  30 segundos para atrapar la mayor cantidad",
            ]
        },
    ]

    pagina_actual = 0
    while True:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_ESCAPE:
                    return "menu"
                if evento.key == K_RIGHT or evento.key == K_SPACE:
                    if pagina_actual < len(paginas) - 1:
                        pagina_actual += 1
                        sonidos.reproducir("click")
                    else:
                        return "menu"
                if evento.key == K_LEFT:
                    if pagina_actual > 0:
                        pagina_actual -= 1
                        sonidos.reproducir("click")
                    else:
                        return "menu"

        pantalla.fill(CIELO)

        pygame.draw.rect(pantalla, VERDE_HIERBA, (0, 550, ANCHO, 130))
        pygame.draw.ellipse(pantalla, AMARILLO, (750, 60, 70, 70))
        pygame.draw.ellipse(pantalla, (255, 240, 150), (755, 65, 40, 40))

        for i in range(5):
            xn = (i * 180 + pygame.time.get_ticks() * 0.01) % (ANCHO + 100) - 50
            pygame.draw.ellipse(pantalla, BLANCO, (xn, 30 + i * 10, 70, 25))
            pygame.draw.ellipse(pantalla, BLANCO, (xn + 20, 20 + i * 10, 50, 20))

        pag = paginas[pagina_actual]
        y = 40
        titulo = FUENTE_TITULO.render(pag["titulo"], True, AZUL_OSCURO)
        sombra = FUENTE_TITULO.render(pag["titulo"], True, (0, 60, 120))
        pantalla.blit(sombra, (ANCHO//2 - titulo.get_width()//2 + 2, 42))
        pantalla.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 40))
        y += 60

        for linea in pag["lineas"]:
            if linea.startswith("━━━"):
                txt = FUENTE_SUBTITULO.render(linea, True, AZUL_OSCURO)
                pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y))
                y += 38
            elif linea.startswith("  [") or linea.startswith("  CLIC") or linea.startswith("  +") or linea.startswith("  -"):
                txt = FUENTE_TEXTO.render(linea, True, NEGRO)
                pantalla.blit(txt, (150, y))
                y += 30
            elif linea == "":
                y += 10
            else:
                txt = FUENTE_TEXTO.render(linea, True, (60, 60, 60))
                pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y))
                y += 30

        dibujar_bluey(pantalla, 150, 550, 35)
        dibujar_bingo(pantalla, 280, 570, 30)
        dibujar_papa(pantalla, 410, 560, 38)
        dibujar_mama(pantalla, 540, 575, 35)

        pie = []
        if pagina_actual > 0:
            pie.append("← Anterior")
        pie.append(f"{pagina_actual + 1} / {len(paginas)}")
        if pagina_actual < len(paginas) - 1:
            pie.append("Siguiente →")
        else:
            pie.append("¡Listo! →")

        texto_pie = "   |   ".join(pie)
        txt_pie = FUENTE_TEXTO.render(texto_pie, True, AZUL_OSCURO)
        pantalla.blit(txt_pie, (ANCHO//2 - txt_pie.get_width()//2, ALTO - 40))

        txt_esc = FUENTE_PEQ.render("ESC: Volver", True, (100, 100, 100))
        pantalla.blit(txt_esc, (20, ALTO - 30))

        pygame.display.flip()
        reloj.tick(60)

def mostrar_instrucciones_juego(titulo, lineas, color_tema):
    pantalla.fill(CIELO)
    pygame.draw.rect(pantalla, VERDE_HIERBA, (0, 500, ANCHO, 180))

    for i in range(3):
        xn = (i * 200 + pygame.time.get_ticks() * 0.02) % (ANCHO + 100) - 50
        pygame.draw.ellipse(pantalla, BLANCO, (xn, 40 + i * 15, 60, 20))

    y = 100
    tit = FUENTE_TITULO.render(titulo, True, color_tema)
    sombra = FUENTE_TITULO.render(titulo, True, (0, 60, 120))
    pantalla.blit(sombra, (ANCHO//2 - tit.get_width()//2 + 2, 102))
    pantalla.blit(tit, (ANCHO//2 - tit.get_width()//2, 100))
    y += 80

    for linea in lineas:
        if linea == "":
            y += 12
        elif linea.startswith("━━━"):
            txt = FUENTE_SUBTITULO.render(linea, True, color_tema)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y))
            y += 38
        else:
            txt = FUENTE_TEXTO.render(linea, True, NEGRO)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y))
            y += 32

    txt_espacio = FUENTE_TEXTO.render("Presiona ESPACIO para empezar", True, NARANJA)
    pantalla.blit(txt_espacio, (ANCHO//2 - txt_espacio.get_width()//2, ALTO - 100))

    dibujar_bluey(pantalla, 200, 550, 30)
    dibujar_bingo(pantalla, 700, 560, 28)

    pygame.display.flip()
    reloj.tick(30)

    esperando = True
    while esperando:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_SPACE:
                    return "jugar"
                if evento.key == K_ESCAPE:
                    return "menu"

def juego_keepy_uppy():
    instrucciones = [
        "━━━ OBJETIVO ━━━",
        "Mantén los globos en el aire saltando y tocándolos.",
        "",
        "━━━ CONTROLES ━━━",
        "  ← → o A D : Mover a Bluey",
        "  ESPACIO    : Saltar",
        "",
        "━━━ REGLAS ━━━",
        "  +1 punto por cada globo que toques",
        "  Pierdes una vida si un globo toca el piso",
        "  Tienes 3 vidas y 45 segundos",
    ]
    res = mostrar_instrucciones_juego("¡Keepy Uppy!", instrucciones, AZUL_CLARO)
    if res != "jugar":
        return res

    jugador_x = ANCHO // 2
    jugador_y = ALTO - 120
    jugador_vy = 0
    jugador_en_suelo = True
    globos = []
    puntaje = 0
    vidas = 3
    tiempo_inicio = pygame.time.get_ticks()
    duracion = 45000
    ultimo_globo = 0

    while vidas > 0:
        tiempo_transcurrido = pygame.time.get_ticks() - tiempo_inicio
        if tiempo_transcurrido > duracion:
            break

        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_ESCAPE:
                    return "menu"

        teclas = pygame.key.get_pressed()
        vel_x = 0
        if teclas[K_LEFT] or teclas[K_a]:
            vel_x = -7
        if teclas[K_RIGHT] or teclas[K_d]:
            vel_x = 7
        if (teclas[K_SPACE] or teclas[K_w]) and jugador_en_suelo:
            jugador_vy = -13
            jugador_en_suelo = False
            sonidos.reproducir("salto")

        jugador_vy += 0.7
        jugador_x += vel_x
        jugador_y += jugador_vy
        jugador_x = max(30, min(ANCHO - 30, jugador_x))
        if jugador_y >= ALTO - 120:
            jugador_y = ALTO - 120
            jugador_en_suelo = True
            jugador_vy = 0

        tiempo_ms = pygame.time.get_ticks()
        if tiempo_ms - ultimo_globo > max(500, 2000 - puntaje * 15):
            globos.append({
                "x": random.randint(100, ANCHO - 100),
                "y": ALTO - 50,
                "vy": -random.uniform(2.5, 4.5),
                "vx": random.uniform(-2, 2),
                "radio": 22,
                "color": random.choice([ROJO, AZUL, VERDE, AMARILLO, VIOLETA, NARANJA, ROSADO]),
            })
            ultimo_globo = tiempo_ms

        for g in globos[:]:
            g["x"] += g["vx"]
            g["y"] += g["vy"]
            if g["x"] < 20 or g["x"] > ANCHO - 20:
                g["vx"] *= -1

            dist = math.hypot(jugador_x - g["x"], jugador_y - g["y"])
            if dist < 35 + g["radio"]:
                g["vy"] = -abs(g["vy"]) - 3
                g["vx"] = random.uniform(-3, 3)
                g["y"] = jugador_y - 40
                puntaje += 1
                sonidos.reproducir("globo")

            if g["y"] + g["radio"] > ALTO - 20:
                globos.remove(g)
                vidas -= 1
                sonidos.reproducir("error")

        pantalla.fill(CIELO)
        pygame.draw.rect(pantalla, VERDE_HIERBA, (0, ALTO - 20, ANCHO, 20))
        for i in range(0, ANCHO, 30):
            pygame.draw.ellipse(pantalla, (60, 200, 80), (i, ALTO - 25, 20, 10))

        pygame.draw.ellipse(pantalla, AMARILLO, (30, 30, 50, 50))
        pygame.draw.ellipse(pantalla, (255, 240, 150), (35, 35, 25, 25))

        dibujar_bluey(pantalla, jugador_x, jugador_y, 35, vel_x >= 0)
        for g in globos:
            pygame.draw.circle(pantalla, g["color"], (int(g["x"]), int(g["y"])), g["radio"])
            pygame.draw.circle(pantalla, BLANCO, (int(g["x"]) - 6, int(g["y"]) - 6), 4)
            pygame.draw.circle(pantalla, BLANCO, (int(g["x"]) + 6, int(g["y"]) - 6), 4)
            pygame.draw.line(pantalla, g["color"], (int(g["x"]), int(g["y"]) + g["radio"]),
                           (int(g["x"]), int(g["y"]) + g["radio"] + 20), 2)

        col_puntaje = FUENTE_TEXTO.render(f"Puntaje: {puntaje}", True, AZUL_OSCURO)
        pantalla.blit(col_puntaje, (20, 20))
        corazones = "❤️ " * vidas
        col_vidas = FUENTE_TEXTO.render(f"Vidas: {vidas}", True, ROJO)
        pantalla.blit(col_vidas, (20, 50))
        col_tiempo = FUENTE_TEXTO.render(f"Tiempo: {max(0, duracion - tiempo_transcurrido)//1000}s", True, AZUL_OSCURO)
        pantalla.blit(col_tiempo, (ANCHO - 150, 20))

        nivel_dificultad = 1 + puntaje // 10
        txt_nivel = FUENTE_PEQ.render(f"Nivel: {nivel_dificultad}", True, (100, 100, 100))
        pantalla.blit(txt_nivel, (ANCHO - 150, 50))

        pygame.display.flip()
        reloj.tick(60)

    pantalla.fill(CIELO)
    txt1 = FUENTE_TITULO.render("¡Tiempo terminado!", True, AZUL_OSCURO)
    pantalla.blit(txt1, (ANCHO//2 - txt1.get_width()//2, 150))
    txt2 = FUENTE_SUBTITULO.render(f"Puntaje final: {puntaje}", True, NARANJA)
    pantalla.blit(txt2, (ANCHO//2 - txt2.get_width()//2, 220))

    if puntaje >= 30:
        mensaje = "¡Increíble, Bluey está orgulloso!"
    elif puntaje >= 15:
        mensaje = "¡Muy bien! ¡Sigue así!"
    else:
        mensaje = "¡Intenta de nuevo, tú puedes!"

    txt3 = FUENTE_TEXTO.render(mensaje, True, AZUL_CLARO)
    pantalla.blit(txt3, (ANCHO//2 - txt3.get_width()//2, 280))
    txt4 = FUENTE_TEXTO.render("ESPACIO: Menú   ESC: Salir", True, AZUL_OSCURO)
    pantalla.blit(txt4, (ANCHO//2 - txt4.get_width()//2, 350))

    dibujar_bluey(pantalla, 300, 450, 50, True)
    dibujar_bingo(pantalla, 550, 470, 40, False)

    pygame.display.flip()

    while True:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_SPACE:
                    return "menu"
                if evento.key == K_ESCAPE:
                    return "salir"

def juego_xilofono():
    notas = [
        (262, "Do", ROJO),
        (294, "Re", NARANJA),
        (330, "Mi", AMARILLO),
        (349, "Fa", VERDE),
        (392, "Sol", AZUL),
        (440, "La", VIOLETA),
        (494, "Si", ROSADO),
    ]

    instrucciones = [
        "━━━ OBJETIVO ━━━",
        "¡Memoriza la secuencia de notas del xilófono mágico!",
        "Cada ronda la secuencia es más larga y difícil.",
        "",
        "━━━ CÓMO JUGAR ━━━",
        "  Observa la secuencia que se ilumina",
        "  Luego haz CLIC en las teclas en el mismo orden",
        "",
        "━━━ PUNTAJE ━━━",
        "  Acierta toda la secuencia para avanzar de ronda",
        "  Si fallas, vuelves a empezar desde ronda 1",
    ]
    res = mostrar_instrucciones_juego("Xilófono Mágico", instrucciones, VIOLETA)
    if res != "jugar":
        return res

    secuencia = []
    secuencia_jugador = []
    ronda = 1
    estado = "mostrando"
    paso_actual = 0
    tiempo_mostrar = 0
    tecla_iluminada = -1
    tiempo_iluminacion = 0

    while True:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_ESCAPE:
                    return "menu"

            if evento.type == MOUSEBUTTONDOWN and estado == "jugando":
                mx, my = evento.pos
                if 150 <= my <= 300:
                    idx = (mx - 120) // 95
                    if 0 <= idx < len(notas):
                        freq, nom, col = notas[idx]
                        secuencia_jugador.append(idx)
                        sonidos.generar_tono(freq, 0.2, 0.5).play()
                        tecla_iluminada = idx
                        tiempo_iluminacion = pygame.time.get_ticks()

                        if len(secuencia_jugador) == len(secuencia):
                            if secuencia_jugador == secuencia:
                                ronda += 1
                                secuencia = []
                                secuencia_jugador = []
                                estado = "mostrando"
                                paso_actual = 0
                                tiempo_mostrar = pygame.time.get_ticks()
                                sonidos.reproducir("win")
                            else:
                                ronda = max(1, ronda - 1)
                                secuencia_jugador = []
                                secuencia = []
                                estado = "mostrando"
                                paso_actual = 0
                                tiempo_mostrar = pygame.time.get_ticks()
                                sonidos.reproducir("error")

        if estado == "mostrando":
            if len(secuencia) < min(ronda + 2, 12):
                secuencia.append(random.randint(0, len(notas) - 1))
                paso_actual = 0
                tiempo_mostrar = pygame.time.get_ticks()

            if pygame.time.get_ticks() - tiempo_mostrar > 700:
                if paso_actual < len(secuencia):
                    idx = secuencia[paso_actual]
                    freq, nom, col = notas[idx]
                    sonidos.generar_tono(freq, 0.3, 0.5).play()
                    tecla_iluminada = idx
                    tiempo_iluminacion = pygame.time.get_ticks()
                    paso_actual += 1
                    tiempo_mostrar = pygame.time.get_ticks()
                else:
                    estado = "jugando"
                    secuencia_jugador = []
                    tecla_iluminada = -1

        pantalla.fill(CIELO)

        pygame.draw.rect(pantalla, VERDE_HIERBA, (0, 550, ANCHO, 130))
        for i in range(7):
            xn = (i * 90 + pygame.time.get_ticks() * 0.005) % (ANCHO + 100) - 50
            pygame.draw.ellipse(pantalla, BLANCO, (xn, 30 + i * 8, 50, 18))

        titulo = FUENTE_TITULO.render(f"Ronda {ronda}", True, AZUL_OSCURO)
        pantalla.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 30))

        if estado == "jugando":
            progreso = len(secuencia_jugador)
            total = len(secuencia)
            txt_prog = FUENTE_TEXTO.render(f"{'●' * progreso}{'○' * (total - progreso)}", True, AZUL_OSCURO)
            pantalla.blit(txt_prog, (ANCHO//2 - txt_prog.get_width()//2, 90))

        if estado == "mostrando":
            txt = FUENTE_SUBTITULO.render("¡Observa la secuencia!", True, NARANJA)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, 90))
        else:
            txt = FUENTE_SUBTITULO.render("¡Repite la secuencia!", True, VERDE)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, 90))

        ancho_tecla = 85
        separacion = 95
        inicio_x = (ANCHO - (len(notas) * separacion)) // 2

        for i, (freq, nom, col) in enumerate(notas):
            x = inicio_x + i * separacion
            y_base = 150
            alto_tecla = 140

            iluminado = (i == tecla_iluminada and pygame.time.get_ticks() - tiempo_iluminacion < 200)
            color_actual = BLANCO if iluminado else col

            for sombra_i in range(5):
                alpha = 5 - sombra_i
                pygame.draw.rect(pantalla, (0, 0, 0, alpha * 5),
                               (x + sombra_i + 3, y_base + sombra_i + 3, ancho_tecla, alto_tecla),
                               border_radius=8)

            pygame.draw.rect(pantalla, color_actual, (x, y_base, ancho_tecla, alto_tecla), border_radius=8)
            pygame.draw.rect(pantalla, NEGRO, (x, y_base, ancho_tecla, alto_tecla), 3, border_radius=8)

            if iluminado:
                pygame.draw.rect(pantalla, AMARILLO, (x + 5, y_base + 5, ancho_tecla - 10, alto_tecla - 10), 3, border_radius=6)

            txt_nota = FUENTE_TITULO.render(nom, True, NEGRO if iluminado else BLANCO)
            pantalla.blit(txt_nota, (x + ancho_tecla//2 - txt_nota.get_width()//2,
                                   y_base + alto_tecla//2 - txt_nota.get_height()//2))

        num_ronda = FUENTE_TEXTO.render(f"Ronda {ronda} - Secuencia de {min(ronda + 2, 12)} notas", True, AZUL_OSCURO)
        pantalla.blit(num_ronda, (ANCHO//2 - num_ronda.get_width()//2, 320))

        pygame.draw.rect(pantalla, (200, 180, 150), (0, 550, ANCHO, 130))
        pygame.draw.circle(pantalla, (120, 100, 70), (100, 580), 20)
        pygame.draw.circle(pantalla, (120, 100, 70), (200, 590), 15)
        pygame.draw.circle(pantalla, (120, 100, 70), (300, 585), 18)
        pygame.draw.circle(pantalla, (120, 100, 70), (400, 595), 22)
        for cx in [100, 200, 300, 400]:
            pygame.draw.line(pantalla, (120, 100, 70), (cx, 610), (cx, 650), 2)

        dibujar_bluey(pantalla, 600, 560, 35, True)
        dibujar_bingo(pantalla, 750, 570, 30, False)

        txt_esc = FUENTE_PEQ.render("ESC: Volver", True, (100, 100, 100))
        pantalla.blit(txt_esc, (20, ALTO - 30))

        pygame.display.flip()
        reloj.tick(60)

def juego_la_garra():
    instrucciones = [
        "━━━ OBJETIVO ━━━",
        "¡Ayuda a Bluey a atrapar todos los premios!",
        "Usa la garra mecánica para ganar juguetes.",
        "",
        "━━━ CONTROLES ━━━",
        "  ← →         : Mover la garra",
        "  ESPACIO      : Bajar la garra",
        "",
        "━━━ REGLAS ━━━",
        "  Atrapa los premios antes de que se acabe el tiempo",
        "  Tienes 30 segundos",
    ]
    res = mostrar_instrucciones_juego("La Garra", instrucciones, NARANJA)
    if res != "jugar":
        return res

    premios = []
    tipos_premio = ["🎾 Pelota", "🦴 Hueso", "🎈 Globo", "🎩 Gorro", "🧸 Osito", "🪀 Trompo", "🎲 Dado", "🏀 Pelota"]

    for _ in range(8):
        premios.append({
            "x": random.randint(120, ANCHO - 120),
            "y": random.randint(350, 480),
            "tipo": random.choice(tipos_premio),
            "recogido": False,
            "color": random.choice([ROJO, AZUL, VERDE, AMARILLO, VIOLETA, NARANJA, ROSADO, MARRON]),
            "size": random.randint(18, 28),
        })

    garra_x = ANCHO // 2
    garra_y = 100
    garra_moviendo = True
    garra_bajando = False
    garra_vel = 0
    garra_atrapo = None
    puntaje = 0
    tiempo_inicio = pygame.time.get_ticks()
    duracion = 30000

    while True:
        tiempo_transcurrido = pygame.time.get_ticks() - tiempo_inicio
        if tiempo_transcurrido > duracion:
            break

        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_ESCAPE:
                    return "menu"
                if evento.key == K_SPACE and garra_moviendo and not garra_bajando:
                    garra_bajando = True
                    garra_moviendo = False
                    garra_vel = 0

        teclas = pygame.key.get_pressed()
        if garra_moviendo and not garra_bajando:
            if teclas[K_LEFT]:
                garra_x -= 6
            if teclas[K_RIGHT]:
                garra_x += 6
            garra_x = max(60, min(ANCHO - 60, garra_x))

        if garra_bajando:
            garra_vel += 0.5
            garra_y += garra_vel

            for premio in premios:
                if not premio["recogido"] and garra_atrapo is None:
                    dist = math.hypot(garra_x - premio["x"], garra_y - premio["y"])
                    if dist < 35:
                        garra_atrapo = premio
                        premio["recogido"] = True
                        sonidos.reproducir("punto")

            if garra_y >= ALTO - 100:
                garra_bajando = False
                garra_moviendo = True
                garra_y = 100
                garra_vel = 0
                if garra_atrapo:
                    puntaje += 1
                    garra_atrapo = None
                    sonidos.reproducir("win")

                    restantes = sum(1 for p in premios if not p["recogido"])
                    if restantes < 3:
                        premios.append({
                            "x": random.randint(120, ANCHO - 120),
                            "y": random.randint(350, 480),
                            "tipo": random.choice(tipos_premio),
                            "recogido": False,
                            "color": random.choice([ROJO, AZUL, VERDE, AMARILLO, VIOLETA, NARANJA]),
                            "size": random.randint(18, 28),
                        })

        pantalla.fill(CIELO)

        pygame.draw.rect(pantalla, (200, 180, 150), (0, ALTO - 60, ANCHO, 60))
        for i in range(0, ANCHO, 40):
            pygame.draw.rect(pantalla, (180, 160, 130), (i, ALTO - 60, 40, 5))

        for premio in premios:
            if not premio["recogido"]:
                color = premio["color"]
                x, y = premio["x"], premio["y"]
                sz = premio["size"]
                pygame.draw.circle(pantalla, color, (x, y), sz)
                pygame.draw.circle(pantalla, NEGRO, (x, y), sz, 2)
                pygame.draw.circle(pantalla, BLANCO, (x - 5, y - 5), 5)
                txt_p = FUENTE_PEQ.render(premio["tipo"][2:6], True, BLANCO)
                pantalla.blit(txt_p, (x - txt_p.get_width()//2, y - 5))

        for offset in [-2, -1, 0, 1, 2]:
            pygame.draw.line(pantalla, GRIS if offset != 0 else (180, 180, 180),
                           (garra_x + offset, 0), (garra_x + offset, garra_y), 3)

        if garra_bajando:
            pygame.draw.polygon(pantalla, GRIS, [
                (garra_x - 20, garra_y),
                (garra_x + 20, garra_y),
                (garra_x + 15, garra_y + 30),
                (garra_x - 15, garra_y + 30),
            ])
            pygame.draw.polygon(pantalla, (100, 100, 100), [
                (garra_x - 15, garra_y + 5),
                (garra_x + 15, garra_y + 5),
                (garra_x + 10, garra_y + 25),
                (garra_x - 10, garra_y + 25),
            ])
        else:
            pygame.draw.polygon(pantalla, GRIS, [
                (garra_x - 20, garra_y),
                (garra_x + 20, garra_y),
                (garra_x + 10, garra_y + 20),
                (garra_x - 10, garra_y + 20),
            ])

        dibujar_bluey(pantalla, 200, 550, 35, True)
        dibujar_bingo(pantalla, 700, 560, 30, False)

        pygame.draw.rect(pantalla, (0, 0, 0, 100), (10, 10, 200, 80), border_radius=5)
        pygame.draw.rect(pantalla, (255, 255, 255, 200), (10, 10, 200, 80), 2, border_radius=5)

        txt_puntaje = FUENTE_TEXTO.render(f"Premios: {puntaje}", True, AZUL_OSCURO)
        pantalla.blit(txt_puntaje, (20, 20))
        txt_rest = FUENTE_TEXTO.render(f"Restantes: {sum(1 for p in premios if not p['recogido'])}", True, AZUL_OSCURO)
        pantalla.blit(txt_rest, (20, 50))
        tiempo_rest = max(0, duracion - tiempo_transcurrido) // 1000
        txt_tiempo = FUENTE_TEXTO.render(f"⏱️ {tiempo_rest}s", True, ROJO if tiempo_rest < 10 else AZUL_OSCURO)
        pantalla.blit(txt_tiempo, (ANCHO - 120, 20))

        if garra_moviendo and not garra_bajando:
            txt_inst = FUENTE_TEXTO.render("← → Mover   ESPACIO: Bajar", True, (100, 100, 100))
            pantalla.blit(txt_inst, (ANCHO//2 - txt_inst.get_width()//2, ALTO - 35))

        pygame.display.flip()
        reloj.tick(60)

    pantalla.fill(CIELO)
    txt1 = FUENTE_TITULO.render(f"🏆 {puntaje} premios atrapados!", True, AZUL_OSCURO)
    pantalla.blit(txt1, (ANCHO//2 - txt1.get_width()//2, 150))

    if puntaje >= 6:
        txt2 = FUENTE_SUBTITULO.render("¡Bluey está muy feliz con sus juguetes!", True, VERDE)
    elif puntaje >= 4:
        txt2 = FUENTE_SUBTITULO.render("¡Buen trabajo! ¡Sigue practicando!", True, NARANJA)
    else:
        txt2 = FUENTE_SUBTITULO.render("¡Intenta de nuevo, tú puedes!", True, ROJO)
    pantalla.blit(txt2, (ANCHO//2 - txt2.get_width()//2, 220))

    txt3 = FUENTE_TEXTO.render("ESPACIO: Menú   ESC: Salir", True, AZUL_OSCURO)
    pantalla.blit(txt3, (ANCHO//2 - txt3.get_width()//2, 300))

    dibujar_bluey(pantalla, 250, 420, 55, True)
    dibujar_bingo(pantalla, 580, 440, 40, False)
    dibujar_mama(pantalla, 720, 430, 45, False)

    pygame.display.flip()

    while True:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_SPACE:
                    return "menu"
                if evento.key == K_ESCAPE:
                    return "salir"

def pantalla_menu():
    personajes_menu = [
        ("bluey", dibujar_bluey, 160, 470, 55),
        ("bingo", dibujar_bingo, 320, 510, 42),
        ("mama", dibujar_mama, 480, 500, 48),
        ("papa", dibujar_papa, 640, 520, 52),
        ("bluey2", dibujar_bluey, 780, 480, 40),
    ]

    nubes = [(random.randint(0, ANCHO), random.randint(30, 120)) for _ in range(6)]
    tiempo_anim = 0
    mostrar_ayuda = False
    timer_ayuda = 0

    while True:
        tiempo_anim += 0.02

        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_1:
                    sonidos.reproducir("click")
                    return "keepy_uppy"
                if evento.key == K_2:
                    sonidos.reproducir("click")
                    return "xilofono"
                if evento.key == K_3:
                    sonidos.reproducir("click")
                    return "garra"
                if evento.key == K_h or evento.key == K_HELP:
                    res = pantalla_instrucciones()
                    if res == "salir":
                        return "salir"
                if evento.key == K_ESCAPE:
                    return "salir"
                if evento.key == K_f:
                    pygame.display.toggle_fullscreen()

        pantalla.fill(CIELO)

        pygame.draw.ellipse(pantalla, VERDE_HIERBA, (-50, 480, ANCHO + 100, 120))
        pygame.draw.ellipse(pantalla, (60, 200, 70), (-30, 500, ANCHO + 60, 100))
        for i in range(10):
            flor_x = i * (ANCHO // 10) + 20
            flor_y = 490 + math.sin(tiempo_anim + i) * 5
            pygame.draw.circle(pantalla, random.choice([ROJO, AMARILLO, ROSADO, VIOLETA]),
                             (int(flor_x), int(flor_y)), 4)

        for i, (nx, ny) in enumerate(nubes):
            xn = (nx + tiempo_anim * 25 + i * 40) % (ANCHO + 150) - 50
            pygame.draw.ellipse(pantalla, BLANCO, (xn, ny, 90, 30))
            pygame.draw.ellipse(pantalla, BLANCO, (xn + 25, ny - 12, 55, 25))
            pygame.draw.ellipse(pantalla, (240, 245, 255), (xn + 40, ny - 5, 35, 20))

        sol_x = 100 + math.sin(tiempo_anim * 0.3) * 15
        sol_y = 70 + math.cos(tiempo_anim * 0.2) * 8
        for r in range(60, 20, -5):
            alpha = 255 - (60 - r) * 4
            pygame.draw.circle(pantalla, (255, 240, 150, min(255, alpha)), (int(sol_x), int(sol_y)), r)
        pygame.draw.circle(pantalla, AMARILLO, (int(sol_x), int(sol_y)), 35)
        pygame.draw.circle(pantalla, (255, 250, 200), (int(sol_x) - 5, int(sol_y) - 5), 20)

        titulo = FUENTE_TITULO.render("¡Bluey - La Aventura!", True, AZUL_OSCURO)
        sombra = FUENTE_TITULO.render("¡Bluey - La Aventura!", True, (0, 60, 120))
        pantalla.blit(sombra, (ANCHO//2 - sombra.get_width()//2 + 3, 123))
        pantalla.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 120))

        subtitulo = FUENTE_SUBTITULO.render("🐾 Elige un juego: 🐾", True, (60, 60, 60))
        pantalla.blit(subtitulo, (ANCHO//2 - subtitulo.get_width()//2, 185))

        opciones = [
            ("1", "🎈 ¡Keepy Uppy!", "Mantén los globos saltando", AZUL_CLARO, "Bluey salta para evitar que los globos caigan"),
            ("2", "🎵 Xilófono Mágico", "Memoriza la música", VIOLETA, "Repite la secuencia de notas musicales"),
            ("3", "🧸 La Garra", "Atrapa los premios", NARANJA, "Usa la garra para ganar juguetes"),
        ]

        for i, (tecla, nombre, desc, color, detalle) in enumerate(opciones):
            y_base = 225 + i * 70
            hover_y = int(y_base + math.sin(tiempo_anim * 2 + i) * 2)

            pygame.draw.rect(pantalla, BLANCO, (80, hover_y, ANCHO - 160, 60), border_radius=12)
            pygame.draw.rect(pantalla, color, (82, hover_y + 2, ANCHO - 164, 56), border_radius=11)
            pygame.draw.rect(pantalla, NEGRO, (80, hover_y, ANCHO - 160, 60), 2, border_radius=12)

            txt_tecla = FUENTE_TEXTO.render(f"[{tecla}]", True, NEGRO)
            pantalla.blit(txt_tecla, (110, hover_y + 8))
            txt_nom = FUENTE_SUBTITULO.render(nombre, True, NEGRO)
            pantalla.blit(txt_nom, (160, hover_y + 5))
            txt_desc = FUENTE_DIALOGO.render(desc, True, (60, 60, 60))
            pantalla.blit(txt_desc, (160, hover_y + 33))

        # Ayuda flotante
        ayuda_alpha = abs(math.sin(tiempo_anim * 1.5)) * 100 + 155
        txt_ayuda = FUENTE_TEXTO.render("Presiona [H] para ver instrucciones detalladas", True,
                                       (int(ayuda_alpha), int(ayuda_alpha), int(ayuda_alpha)))
        pantalla.blit(txt_ayuda, (ANCHO//2 - txt_ayuda.get_width()//2, 435))

        for nombre, func, px, py, size in personajes_menu:
            func(pantalla, px, py + int(math.sin(tiempo_anim * 2 + px * 0.01) * 3), size)

        creditos = FUENTE_PEQ.render("Basado en la serie Bluey © Ludo Studio  |  [H] Ayuda  |  [ESC] Salir", True,
                                    (120, 120, 120))
        pantalla.blit(creditos, (ANCHO//2 - creditos.get_width()//2, ALTO - 15))

        pygame.display.flip()
        reloj.tick(60)

def main():
    while True:
        resultado = pantalla_menu()
        if resultado == "salir":
            break
        elif resultado == "keepy_uppy":
            resultado = juego_keepy_uppy()
        elif resultado == "xilofono":
            resultado = juego_xilofono()
        elif resultado == "garra":
            resultado = juego_la_garra()

        if resultado == "salir":
            break

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
