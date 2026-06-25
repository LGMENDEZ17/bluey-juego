import pygame
import random
import math
import sys
import os
import numpy as np
from pygame.locals import *

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

ANCHO = 800
ALTO = 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Bluey - La Aventura")
reloj = pygame.time.Clock()

NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
AZUL = (83, 168, 226)
AZUL_CLARO = (137, 207, 240)
AZUL_OSCURO = (0, 82, 136)
NARANJA = (255, 140, 50)
ROJO = (220, 50, 50)
VERDE = (50, 200, 100)
AMARILLO = (255, 215, 0)
MARRON = (139, 90, 43)
ROSADO = (255, 150, 200)
CELESTE = (173, 216, 230)
GRIS = (200, 200, 200)
VIOLETA = (147, 112, 219)

FUENTE_TITULO = pygame.font.SysFont("Arial Black", 52)
FUENTE_SUBTITULO = pygame.font.SysFont("Arial", 30)
FUENTE_TEXTO = pygame.font.SysFont("Arial", 22)
FUENTE_DIALOGO = pygame.font.SysFont("Arial", 20)
FUENTE_PEQ = pygame.font.SysFont("Arial", 16)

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

    def generar_sonido(self, nombre, freqs, duracion=0.15):
        if freqs:
            self.sonidos[nombre] = self.generar_tono(freqs[0], duracion)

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

class Personaje:
    def __init__(self, x, y, nombre, color_principal, color_secundario, tamano=30):
        self.x = x
        self.y = y
        self.nombre = nombre
        self.color = color_principal
        self.color_sec = color_secundario
        self.tamano = tamano
        self.vel_x = 0
        self.vel_y = 0
        self.en_suelo = True
        self.frame = 0

    def dibujar(self, superficie):
        t = self.tamano
        cx, cy = self.x, self.y

        pygame.draw.ellipse(superficie, self.color, (cx - t//2, cy - t//2, t, int(t*1.3)))
        pygame.draw.circle(superficie, self.color_sec, (cx, cy - t//2 - 5), t//3)

        ojo_x = cx - 6
        ojo_y = cy - t//2 - 8
        pygame.draw.circle(superficie, BLANCO, (ojo_x, ojo_y), 5)
        pygame.draw.circle(superficie, BLANCO, (ojo_x + 12, ojo_y), 5)
        pygame.draw.circle(superficie, NEGRO, (ojo_x + 2, ojo_y), 2)
        pygame.draw.circle(superficie, NEGRO, (ojo_x + 14, ojo_y), 2)

        boca_y = cy - t//2 + 5
        if "Bluey" in self.nombre:
            pygame.draw.arc(superficie, NEGRO, (cx - 8, boca_y, 16, 10), 0, math.pi, 2)
        else:
            pygame.draw.arc(superficie, NEGRO, (cx - 8, boca_y, 16, 10), 0, math.pi, 2)

        oreja_dx = 8
        for dx in [-oreja_dx, oreja_dx]:
            pygame.draw.ellipse(superficie, self.color_sec, 
                              (cx + dx - 4, cy - t//2 - 15, 8, 12))

        etiqueta = FUENTE_PEQ.render(self.nombre, True, NEGRO)
        superficie.blit(etiqueta, (cx - etiqueta.get_width()//2, cy + t))

    def mover(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.x = max(20, min(ANCHO - 20, self.x))
        self.y = max(20, min(ALTO - 20, self.y))

class Globo:
    def __init__(self):
        self.x = random.randint(100, ANCHO - 100)
        self.y = ALTO - 50
        self.vel_y = -random.uniform(2, 4)
        self.vel_x = random.uniform(-1, 1)
        self.radio = 20
        self.color = random.choice([ROJO, AZUL, VERDE, AMARILLO, VIOLETA, NARANJA])

    def actualizar(self):
        self.x += self.vel_x
        self.y += self.vel_y
        if self.x < 20 or self.x > ANCHO - 20:
            self.vel_x *= -1

    def dibujar(self, superficie):
        pygame.draw.circle(superficie, self.color, (int(self.x), int(self.y)), self.radio)
        linea_cuerda(superficie, self.color, (int(self.x), int(self.y) + self.radio), 
                    (int(self.x), int(self.y) + self.radio + 25))

    def get_rect(self):
        return pygame.Rect(self.x - self.radio, self.y - self.radio, self.radio * 2, self.radio * 2)

def linea_cuerda(superficie, color, inicio, fin):
    pygame.draw.line(superficie, color, inicio, fin, 2)

class MiniJuego:
    def __init__(self):
        self.activo = True
        self.tiempo_restante = 30
        self.puntaje = 0
        self.frame_counter = 0

def juego_keepy_uppy():
    jugador = Personaje(ANCHO//2, ALTO - 80, "Bluey", AZUL_CLARO, AZUL, 35)
    globos = [Globo()]
    puntaje = 0
    vidas = 3
    tiempo_inicio = pygame.time.get_ticks()
    duracion = 45000
    globos_por_segundo = 2

    ventana_superior = pantalla.get_rect()
    ventana_inferior = ALTO

    texto_reglas = [
        "¡Keepy Uppy!",
        "Toca los globos con Bluey",
        "para que no toquen el piso",
        "",
        "← → para moverte",
        "ESPACIO para saltar"
    ]

    mostrar_reglas = True
    tiempo_reglas = pygame.time.get_ticks()

    while mostrar_reglas:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_SPACE:
                    mostrar_reglas = False
                if evento.key == K_ESCAPE:
                    return "menu"

        pantalla.fill(CELESTE)
        y = 150
        for linea in texto_reglas:
            txt = FUENTE_TEXTO.render(linea, True, AZUL_OSCURO)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y))
            y += 40
        txt = FUENTE_SUBTITULO.render("Presiona ESPACIO para jugar", True, NARANJA)
        pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y + 40))
        pygame.display.flip()
        reloj.tick(30)

    while vidas > 0 and puntaje >= 0:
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
        jugador.vel_x = 0
        if teclas[K_LEFT] or teclas[K_a]:
            jugador.vel_x = -6
        if teclas[K_RIGHT] or teclas[K_d]:
            jugador.vel_x = 6
        if teclas[K_SPACE] and jugador.en_suelo:
            jugador.vel_y = -12
            jugador.en_suelo = False
            sonidos.reproducir("salto")

        jugador.vel_y += 0.6
        jugador.mover()
        if jugador.y >= ALTO - 80:
            jugador.y = ALTO - 80
            jugador.en_suelo = True
            jugador.vel_y = 0

        tiempo_seg = tiempo_transcurrido / 1000
        max_globos = int(tiempo_seg * globos_por_segundo / 2) + 1
        if len(globos) < min(max_globos, 8):
            globos.append(Globo())

        for globo in globos[:]:
            globo.actualizar()
            if globo.y < -50:
                globos.remove(globo)

            dist = math.hypot(jugador.x - globo.x, jugador.y - globo.y)
            if dist < jugador.tamano + globo.radio:
                globo.vel_y = -abs(globo.vel_y) - 2
                globo.vel_x = random.uniform(-3, 3)
                globo.y = jugador.y - jugador.tamano - 10
                if globo not in globos:
                    globos.append(globo)
                else:
                    puntaje += 1
                    sonidos.reproducir("globo")

            if globo.y + globo.radio > ALTO:
                globos.remove(globo)
                vidas -= 1
                sonidos.reproducir("error")

        pantalla.fill(CELESTE)
        pygame.draw.rect(pantalla, VERDE, (0, ALTO - 20, ANCHO, 20))

        jugador.dibujar(pantalla)
        for globo in globos:
            globo.dibujar(pantalla)

        txt_puntaje = FUENTE_TEXTO.render(f"Puntaje: {puntaje}", True, AZUL_OSCURO)
        pantalla.blit(txt_puntaje, (20, 20))
        txt_vidas = FUENTE_TEXTO.render(f"Vidas: {'❤️' * vidas}", True, ROJO)
        pantalla.blit(txt_vidas, (20, 50))

        tiempo_rest = max(0, duracion - tiempo_transcurrido) // 1000
        txt_tiempo = FUENTE_TEXTO.render(f"Tiempo: {tiempo_rest}s", True, AZUL_OSCURO)
        pantalla.blit(txt_tiempo, (ANCHO - 150, 20))

        if vidas == 0:
            txt = FUENTE_SUBTITULO.render("¡Se te acabaron las vidas!", True, ROJO)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, ALTO//2 - 50))

        pygame.display.flip()
        reloj.tick(60)

    pantalla.fill(CELESTE)
    if puntaje > 0:
        txt1 = FUENTE_TITULO.render("¡Tiempo terminado!", True, AZUL_OSCURO)
        txt2 = FUENTE_SUBTITULO.render(f"Puntaje final: {puntaje}", True, NARANJA)
        etiquetas = [
            ("¡Buen trabajo, Bluey!", AZUL_CLARO),
            ("¡Sigue así!", AZUL)
        ]
    else:
        txt1 = FUENTE_TITULO.render("¡Juego terminado!", True, AZUL_OSCURO)
        txt2 = FUENTE_SUBTITULO.render("¡Intenta de nuevo!", True, NARANJA)
        etiquetas = [("¡No te rindas!", AZUL_CLARO)]

    pantalla.blit(txt1, (ANCHO//2 - txt1.get_width()//2, 150))
    pantalla.blit(txt2, (ANCHO//2 - txt2.get_width()//2, 220))

    for i, (texto, color) in enumerate(etiquetas):
        txt = FUENTE_TEXTO.render(texto, True, color)
        pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, 280 + i*35))

    txt3 = FUENTE_TEXTO.render("Presiona ESPACIO para volver al menú", True, AZUL_OSCURO)
    pantalla.blit(txt3, (ANCHO//2 - txt3.get_width()//2, 400))
    pygame.display.flip()

    esperando = True
    while esperando:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key in [K_SPACE, K_ESCAPE]:
                    return "menu"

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

    secuencia = []
    secuencia_jugador = []
    ronda = 1
    estado = "mostrando"
    paso_actual = 0
    tiempo_mostrar = 0
    pause_mostrar = 30

    personajes = [
        Personaje(100, 450, "Bluey", AZUL_CLARO, AZUL, 30),
        Personaje(250, 480, "Bingo", ROSADO, (255, 100, 150), 25),
        Personaje(400, 500, "Mamá", NARANJA, (255, 180, 100), 32),
        Personaje(550, 470, "Papá", MARRON, (160, 120, 60), 35),
    ]

    mostrar_reglas = True
    tiempo_reglas = pygame.time.get_ticks()

    texto_reglas = [
        "¡Xilófono Mágico!",
        "Memoriza la secuencia de notas",
        "y repítela haciendo clic en las teclas",
        "",
        "¡Cada ronda la secuencia es más larga!"
    ]

    while mostrar_reglas:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_SPACE:
                    mostrar_reglas = False
                if evento.key == K_ESCAPE:
                    return "menu"

        pantalla.fill(CELESTE)
        y = 150
        for linea in texto_reglas:
            txt = FUENTE_TEXTO.render(linea, True, AZUL_OSCURO)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y))
            y += 40
        txt = FUENTE_SUBTITULO.render("Presiona ESPACIO para empezar", True, NARANJA)
        pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y + 40))
        pygame.display.flip()
        reloj.tick(30)

    while True:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_ESCAPE:
                    return "menu"

            if evento.type == MOUSEBUTTONDOWN and estado == "jugando":
                mx, my = evento.pos
                if my > 100 and my < 250:
                    idx = (mx - 70) // 95
                    if 0 <= idx < len(notas):
                        freq, nom, col = notas[idx]
                        secuencia_jugador.append(idx)
                        sonidos.generar_tono(freq, 0.2, 0.5).play()
                        x_bar = 70 + idx * 95

                        for p in personajes:
                            p.x += 1
                            p.mover()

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
                                txt_error = FUENTE_TITULO.render("¡Te equivocaste!", True, ROJO)
                                pantalla.blit(txt_error, (ANCHO//2 - txt_error.get_width()//2, 300))
                                pygame.display.flip()
                                pygame.time.wait(1500)
                                secuencia_jugador = []
                                secuencia = []
                                estado = "mostrando"
                                paso_actual = 0
                                ronda = 1
                                tiempo_mostrar = pygame.time.get_ticks()

        if estado == "mostrando":
            if len(secuencia) < ronda + 2:
                secuencia.append(random.randint(0, len(notas) - 1))
                paso_actual = 0
                tiempo_mostrar = pygame.time.get_ticks()

            if pygame.time.get_ticks() - tiempo_mostrar > 800:
                if paso_actual < len(secuencia):
                    idx = secuencia[paso_actual]
                    freq, nom, col = notas[idx]
                    sonidos.generar_tono(freq, 0.3, 0.5).play()
                    paso_actual += 1
                    tiempo_mostrar = pygame.time.get_ticks()
                else:
                    estado = "jugando"
                    secuencia_jugador = []

        pantalla.fill(CELESTE)

        titulo = FUENTE_TITULO.render(f"Ronda {ronda}", True, AZUL_OSCURO)
        pantalla.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 20))

        for i, (freq, nom, col) in enumerate(notas):
            x = 70 + i * 95
            alto_bar = 120
            y_bar = 100 + (ronda % 3) * 15

            iluminado = False
            if estado == "mostrando" and paso_actual > 0 and i == secuencia[paso_actual - 1]:
                iluminado = True

            color_bar = BLANCO if iluminado else col
            pygame.draw.rect(pantalla, color_bar, (x, y_bar, 80, alto_bar))
            pygame.draw.rect(pantalla, NEGRO, (x, y_bar, 80, alto_bar), 3)
            txt_nota = FUENTE_TEXTO.render(nom, True, NEGRO)
            pantalla.blit(txt_nota, (x + 40 - txt_nota.get_width()//2, y_bar + alto_bar//2 - 10))

        if estado == "jugando":
            progreso = len(secuencia_jugador)
            total = len(secuencia)
            txt_progreso = FUENTE_TEXTO.render(f"{'●' * progreso}{'○' * (total - progreso)}", True, AZUL_OSCURO)
            pantalla.blit(txt_progreso, (ANCHO//2 - txt_progreso.get_width()//2, 280))

        if estado == "mostrando":
            txt = FUENTE_TEXTO.render("¡Observa la secuencia!", True, NARANJA)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, 280))

        for p in personajes:
            p.dibujar(pantalla)

        pygame.display.flip()
        reloj.tick(60)

def juego_la_garra():
    jugador = Personaje(ANCHO//2, ALTO - 100, "Bluey", AZUL_CLARO, AZUL, 35)
    premios = []
    tipos_premio = ["Pelota", "Hueso", "Globo", "Sombrero", "Muñeco"]
    for i in range(6):
        premios.append({
            "x": random.randint(100, ANCHO - 100),
            "y": random.randint(300, 450),
            "tipo": random.choice(tipos_premio),
            "recogido": False,
            "color": random.choice([ROJO, AZUL, VERDE, AMARILLO, VIOLETA, NARANJA]),
        })

    garra_x = ANCHO // 2
    garra_y = 50
    garra_moviendo = True
    garra_bajando = False
    garra_atrapo = None
    puntaje = 0
    tiempo_inicio = pygame.time.get_ticks()
    duracion = 30000

    texto_reglas = [
        "¡La Garra!",
        "Mueve la garra con ← →",
        "Presiona ESPACIO para bajar la garra",
        "y atrapar los premios para Bluey",
    ]

    mostrar_reglas = True
    while mostrar_reglas:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_SPACE:
                    mostrar_reglas = False
                if evento.key == K_ESCAPE:
                    return "menu"

        pantalla.fill(CELESTE)
        y = 170
        for linea in texto_reglas:
            txt = FUENTE_TEXTO.render(linea, True, AZUL_OSCURO)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y))
            y += 40
        txt = FUENTE_SUBTITULO.render("Presiona ESPACIO para empezar", True, NARANJA)
        pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, y + 40))
        pygame.display.flip()
        reloj.tick(30)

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
                if evento.key == K_SPACE and garra_moviendo:
                    garra_bajando = True
                    garra_moviendo = False

        teclas = pygame.key.get_pressed()
        if garra_moviendo:
            if teclas[K_LEFT]:
                garra_x -= 5
            if teclas[K_RIGHT]:
                garra_x += 5
            garra_x = max(50, min(ANCHO - 50, garra_x))

        if garra_bajando:
            garra_y += 4
            for premio in premios:
                if not premio["recogido"]:
                    dist = math.hypot(garra_x - premio["x"], garra_y - premio["y"])
                    if dist < 30 and garra_atrapo is None:
                        garra_atrapo = premio
                        premio["recogido"] = True
                        sonidos.reproducir("punto")

            if garra_y >= ALTO - 100 or garra_y >= ALTO:
                garra_bajando = False
                garra_moviendo = True
                garra_y = 50
                if garra_atrapo:
                    puntaje += 1
                    garra_atrapo = None
                    sonidos.reproducir("win")
                    nuevos_premios = [p for p in premios if not p["recogido"]]
                    if sum(1 for p in premios if not p["recogido"]) < 3:
                        nuevos_premios.append({
                            "x": random.randint(100, ANCHO - 100),
                            "y": random.randint(300, 450),
                            "tipo": random.choice(tipos_premio),
                            "recogido": False,
                            "color": random.choice([ROJO, AZUL, VERDE, AMARILLO, VIOLETA, NARANJA]),
                        })
                        premios.extend(nuevos_premios)

        pantalla.fill(CELESTE)

        pygame.draw.rect(pantalla, (200, 180, 150), (0, ALTO - 50, ANCHO, 50))

        for i, premio in enumerate(premios):
            if not premio["recogido"]:
                color = premio["color"]
                x, y = premio["x"], premio["y"]
                pygame.draw.circle(pantalla, color, (x, y), 18)
                pygame.draw.circle(pantalla, NEGRO, (x, y), 18, 2)
                txt_p = FUENTE_PEQ.render(premio["tipo"][:4], True, BLANCO)
                pantalla.blit(txt_p, (x - txt_p.get_width()//2, y - 5))

        for px in range(garra_x - 2, garra_x + 3):
            pygame.draw.line(pantalla, GRIS, (px, 0), (px, garra_y), 3)

        pygame.draw.polygon(pantalla, GRIS, [
            (garra_x - 15, garra_y),
            (garra_x + 15, garra_y),
            (garra_x + 10, garra_y + 20),
            (garra_x - 10, garra_y + 20),
        ])

        jugador.dibujar(pantalla)

        txt_puntaje = FUENTE_TEXTO.render(f"Premios: {puntaje}", True, AZUL_OSCURO)
        pantalla.blit(txt_puntaje, (20, 20))

        txt_premios_rest = FUENTE_TEXTO.render(
            f"Restantes: {sum(1 for p in premios if not p['recogido'])}", True, AZUL_OSCURO)
        pantalla.blit(txt_premios_rest, (20, 50))

        tiempo_rest = max(0, duracion - tiempo_transcurrido) // 1000
        txt_tiempo = FUENTE_TEXTO.render(f"Tiempo: {tiempo_rest}s", True, AZUL_OSCURO)
        pantalla.blit(txt_tiempo, (ANCHO - 150, 20))

        if garra_moviendo:
            txt = FUENTE_TEXTO.render("← → Mover   ESPACIO: Bajar garra", True, AZUL_OSCURO)
            pantalla.blit(txt, (ANCHO//2 - txt.get_width()//2, ALTO - 30))

        pygame.display.flip()
        reloj.tick(60)

    pantalla.fill(CELESTE)
    txt1 = FUENTE_TITULO.render(f"¡{puntaje} premios atrapados!", True, AZUL_OSCURO)
    pantalla.blit(txt1, (ANCHO//2 - txt1.get_width()//2, 200))

    if puntaje >= 5:
        txt2 = FUENTE_SUBTITULO.render("¡Bluey está muy feliz!", True, VERDE)
    elif puntaje >= 3:
        txt2 = FUENTE_SUBTITULO.render("¡Buen trabajo, Bluey!", True, NARANJA)
    else:
        txt2 = FUENTE_SUBTITULO.render("¡Intenta de nuevo!", True, ROJO)
    pantalla.blit(txt2, (ANCHO//2 - txt2.get_width()//2, 270))

    txt3 = FUENTE_TEXTO.render("Presiona ESPACIO para volver al menú", True, AZUL_OSCURO)
    pantalla.blit(txt3, (ANCHO//2 - txt3.get_width()//2, 350))
    pygame.display.flip()

    esperando = True
    while esperando:
        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key in [K_SPACE, K_ESCAPE]:
                    return "menu"

def pantalla_menu():
    personajes = [
        Personaje(200, 380, "Bluey", AZUL_CLARO, AZUL, 40),
        Personaje(320, 400, "Bingo", ROSADO, (255, 100, 150), 32),
        Personaje(440, 420, "Mamá", NARANJA, (255, 180, 100), 38),
        Personaje(560, 390, "Papá", MARRON, (160, 120, 60), 42),
    ]

    nubes = [(random.randint(0, ANCHO), random.randint(20, 100)) for _ in range(5)]
    tiempo_anim = 0

    while True:
        tiempo_anim += 0.02

        for evento in pygame.event.get():
            if evento.type == QUIT:
                return "salir"
            if evento.type == KEYDOWN:
                if evento.key == K_1:
                    return "keepy_uppy"
                if evento.key == K_2:
                    return "xilofono"
                if evento.key == K_3:
                    return "garra"
                if evento.key == K_ESCAPE:
                    return "salir"
                if evento.key == K_f:
                    pygame.display.toggle_fullscreen()

        pantalla.fill(CELESTE)

        pygame.draw.ellipse(pantalla, VERDE, (0, 500, ANCHO, 150))
        pygame.draw.ellipse(pantalla, (34, 177, 76), (-50, 480, ANCHO + 100, 80))

        for i, (nx, ny) in enumerate(nubes):
            xn = (nx + tiempo_anim * 30 + i * 50) % (ANCHO + 100) - 50
            pygame.draw.ellipse(pantalla, BLANCO, (xn, ny, 80, 30))
            pygame.draw.ellipse(pantalla, BLANCO, (xn + 20, ny - 10, 50, 25))

        sol_x = 80 + math.sin(tiempo_anim * 0.5) * 10
        sol_y = 80 + math.cos(tiempo_anim * 0.3) * 5
        pygame.draw.circle(pantalla, AMARILLO, (int(sol_x), int(sol_y)), 40)
        pygame.draw.circle(pantalla, (255, 240, 150), (int(sol_x), int(sol_y)), 30)

        titulo = FUENTE_TITULO.render("¡Bluey - La Aventura!", True, AZUL_OSCURO)
        sombra = FUENTE_TITULO.render("¡Bluey - La Aventura!", True, (0, 60, 120))
        pantalla.blit(sombra, (ANCHO//2 - sombra.get_width()//2 + 3, 143))
        pantalla.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 140))

        subtitulo = FUENTE_SUBTITULO.render("Selecciona un juego:", True, AZUL_OSCURO)
        pantalla.blit(subtitulo, (ANCHO//2 - subtitulo.get_width()//2, 210))

        opciones = [
            ("1", "¡Keepy Uppy!", "Mantén los globos en el aire", AZUL_CLARO),
            ("2", "Xilófono Mágico", "Memoriza la secuencia musical", VIOLETA),
            ("3", "La Garra", "Atrapa todos los premios", NARANJA),
        ]

        for i, (tecla, nombre, desc, color) in enumerate(opciones):
            y_base = 260 + i * 65
            pygame.draw.rect(pantalla, color, (100, y_base, 600, 55), border_radius=10)
            pygame.draw.rect(pantalla, NEGRO, (100, y_base, 600, 55), 2, border_radius=10)

            txt_tecla = FUENTE_TEXTO.render(f"[{tecla}]", True, NEGRO)
            pantalla.blit(txt_tecla, (130, y_base + 8))
            txt_nom = FUENTE_SUBTITULO.render(nombre, True, NEGRO)
            pantalla.blit(txt_nom, (180, y_base + 5))
            txt_desc = FUENTE_PEQ.render(desc, True, (60, 60, 60))
            pantalla.blit(txt_desc, (180, y_base + 33))

        for p in personajes:
            p.y += math.sin(tiempo_anim * 2 + p.x * 0.01) * 2
            p.frame += 1
            p.dibujar(pantalla)

        creditos = FUENTE_PEQ.render("Basado en la serie Bluey de Ludo Studio  |  ESC: Salir", True, (100, 100, 100))
        pantalla.blit(creditos, (ANCHO//2 - creditos.get_width()//2, ALTO - 20))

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
