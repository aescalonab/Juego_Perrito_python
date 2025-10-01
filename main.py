
import os
import pygame
import random
import copy

# --- mejor score ---
def cargar_mejor_score():
    if os.path.exists("best_score.txt"):
        try:
            with open("best_score.txt", "r", encoding="utf-8") as f:
                return int(f.read().strip() or 0)
        except:
            return 0
    return 0

def guardar_mejor_score(score):
    """Guarda el mejor score en un archivo."""
    try:
        with open("best_score.txt", "w", encoding="utf-8") as f:
            f.write(str(int(score)))
    except Exception as e:
        print("No se pudo guardar el mejor score:", e)

# --- Utilidad de texto ---
def texto(texto, posx, posy, color=(171,13,78), tam=40, bold=False):
    """Renderiza texto en pantalla."""
    try:
        fuente = pygame.font.Font("DroidSans.ttf", tam)
    except:
        fuente = pygame.font.SysFont(None, tam)
    if bold and hasattr(fuente, "set_bold"):
        fuente.set_bold(True)
    salida = fuente.render(texto, True, color)
    salida_rect = salida.get_rect()
    salida_rect.centerx = posx
    salida_rect.centery = posy
    return salida, salida_rect

# --- Sprites ---
class player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.puntos = 0
        self.fac_mov = 300 
        self.player_pos = pygame.Vector2(x, y)
        self.image = pygame.image.load("Perrito_izq.png").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.type = "Player"

class food(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.puntos = 10 
        self.food_pos = pygame.Vector2(x, y)
        self.image = pygame.image.load("patita_pollo.png").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.type = "food"

class trap(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.puntos_neg = 15 
        self.pos = pygame.Vector2(x, y)
        self.image = pygame.image.load("pollo_feo.png").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.type = "trap"

class wall(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.pos = pygame.Vector2(x, y)       
        self.image = pygame.image.load("wall.png").convert_alpha() 
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.type = "wall"

# --- Configuración inicial ---
# Ajustes de tamaño de ventana para que coincida mejor con la imagen
width = 900
lenght = 700
pygame.init()
screen = pygame.display.set_mode((width, lenght))
pygame.display.set_caption("Juego del Perrito")

# Colores personalizados
COLOR_ROSA_HUD = (255, 192, 203) 
COLOR_TEXTO_HUD = (171, 13, 78) 

# La altura del área rosa del HUD
HUD_HEIGHT = 70 

# El área jugable comienza debajo del Tablero
PLAYABLE_AREA_TOP = HUD_HEIGHT
PLAYABLE_AREA_BOTTOM = lenght
PLAYABLE_AREA_LEFT = 0
PLAYABLE_AREA_RIGHT = width

back = pygame.image.load("Jardin.gif").convert()

try:
    pygame.mixer.music.load('UyN_Theme.mp3')
    pygame.mixer.music.play(-1)
except:
    print("No se pudo cargar la música. Continuando sin audio…")

clock = pygame.time.Clock()
running = True
limTmp = 30
dt = 0
trap_time = 0
food_time = 0

# El jugador debe aparecer en el área jugable
snake = player(width / 2, (lenght + PLAYABLE_AREA_TOP) / 2) # Centrar verticalmente en el área jugable
player_pos = pygame.Vector2()
all_sprites = pygame.sprite.Group()
all_sprites.add(snake)
white = (255,255,255) 

appear = False
exist_trap = False

n_paredes = 6 # Número de paredes
paredes: list[wall] = []

for n in range(n_paredes):
    posx_pared = random.randint(PLAYABLE_AREA_LEFT, PLAYABLE_AREA_RIGHT)
    posy_pared = random.randint(PLAYABLE_AREA_TOP, PLAYABLE_AREA_BOTTOM)
    p = wall(posx_pared, posy_pared) 
    all_sprites.add(p)

pause = True
timer = 3
radio_trampa = int(width/6)

posx_food = 0
posy_food = 0

# Cargar mejor score persistido
best_score = cargar_mejor_score()

# --- Cuenta regresiva inicial ---
while pause:
    screen.blit(back, (0,0))
    pygame.draw.rect(screen, COLOR_ROSA_HUD, (0, 0, width, HUD_HEIGHT))

    t_start, t_start_rect = texto("Comenzando en: "+str(int(timer)), width/2, lenght/2, color=COLOR_TEXTO_HUD, tam=70, bold=True)
    screen.blit(t_start, t_start_rect)
    if timer <= 0:
        pause = False
    timer -= clock.tick(60)/1000
    pygame.display.flip() 

# --- Bucle principal ---
while running and not pause:
    dt = clock.tick(60) / 1000
    fac_mov = 300 * dt

    if limTmp <= 0:
        limTmp = 0
        fac_mov = 0 
        
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- Lógica de aparición de Comida y Trampa ---
    if not appear:
        appear = True
        # Comida solo en el área jugable
        posx_food = random.randint(PLAYABLE_AREA_LEFT, PLAYABLE_AREA_RIGHT)
        posy_food = random.randint(PLAYABLE_AREA_TOP, PLAYABLE_AREA_BOTTOM)
        c = food(posx_food, posy_food)
        food_time = copy.copy(limTmp)     
        all_sprites.add(c)

    if appear and limTmp <= (food_time - 5):
        c.kill()
        appear = False

    appear_trap = random.random()
    if appear_trap >= 0.975 and not exist_trap:
        # Trampa solo en el área jugable
        rx = max(PLAYABLE_AREA_LEFT, min(PLAYABLE_AREA_RIGHT, posx_food))
        ry = max(PLAYABLE_AREA_TOP, min(PLAYABLE_AREA_BOTTOM, posy_food))
        posx_trap = random.randint(max(PLAYABLE_AREA_LEFT, rx - radio_trampa), min(PLAYABLE_AREA_RIGHT, rx + radio_trampa))
        posy_trap = random.randint(max(PLAYABLE_AREA_TOP, ry - radio_trampa), min(PLAYABLE_AREA_BOTTOM, ry + radio_trampa))
        t = trap(posx_trap, posy_trap)
        all_sprites.add(t)
        exist_trap = True
        trap_time = copy.copy(limTmp)

    if exist_trap and limTmp <= (trap_time - 3):
        t.kill() 
        exist_trap = False

    # --- Movimiento y Colisiones (Ejes Separados) ---
    screen.blit(back, (0,0))
    
    # Dibujar el área rosa del HUD ANTES de los sprites del juego
    pygame.draw.rect(screen, COLOR_ROSA_HUD, (0, 0, width, HUD_HEIGHT))

    keys = pygame.key.get_pressed()

    old_centerx = snake.rect.centerx
    old_centery = snake.rect.centery

    # 1. Movimiento Horizontal (Eje X)
    if keys[pygame.K_LEFT]:
        snake.image = pygame.image.load("Perrito_izq.png").convert_alpha()
        snake.rect.centerx -= fac_mov
    if keys[pygame.K_RIGHT]:
        snake.image = pygame.image.load("Perrito_der.png").convert_alpha()
        snake.rect.centerx += fac_mov

    # Colisiones en Eje X
    hits_x = pygame.sprite.spritecollide(snake, all_sprites, False)
    for h in hits_x:
        if h.type == "wall":
            snake.rect.centerx = old_centerx
            break 
    
    # 2. Movimiento Vertical (Eje Y)
    if keys[pygame.K_UP]:
        snake.rect.centery -= fac_mov
    if keys[pygame.K_DOWN]:
        snake.rect.centery += fac_mov

    # Colisiones en Eje Y
    hits_y = pygame.sprite.spritecollide(snake, all_sprites, False)
    for h in hits_y:
        if h.type == "wall":
            snake.rect.centery = old_centery
            break
            
    # *Manejo de los límites de la pantalla (warp-around) y restricción al área jugable*
    # Los sprites no deben cruzar el área del HUD (PLAYABLE_AREA_TOP)
    if snake.rect.centerx < PLAYABLE_AREA_LEFT:
        snake.rect.centerx = PLAYABLE_AREA_RIGHT
    elif snake.rect.centerx > PLAYABLE_AREA_RIGHT:
        snake.rect.centerx = PLAYABLE_AREA_LEFT
    
    # Para el eje Y, solo el área jugable es "warp-around"
    if snake.rect.centery < PLAYABLE_AREA_TOP:
        snake.rect.centery = PLAYABLE_AREA_BOTTOM
    elif snake.rect.centery > PLAYABLE_AREA_BOTTOM:
        snake.rect.centery = PLAYABLE_AREA_TOP


    #  Colisiones con Comida y Trampa (Afectan Puntos y Estado)
    hits = pygame.sprite.spritecollide(snake, all_sprites, False)
    for h in hits:
        if h.type == "food":
            snake.puntos += h.puntos
            h.kill()
            try:
                t.kill()
            except:
                pass
            exist_trap = False
            appear = False
        if h.type == "trap":
            snake.puntos -= h.puntos_neg
            h.kill()
            exist_trap = False
            
    # --- (Centrado en el área rosa) ---
    limTmp -= dt
    all_sprites.draw(screen) 

    # Calcular la posición central para el HUD
    hud_center_x = width / 2
    hud_center_y = HUD_HEIGHT / 2 

    # Tiempo (Izquierda del Centro)
    t_jug_text = "Tiempo:" + str(int(limTmp))
    # Ajustar el tamaño de la fuente para que se vea como en la imagen (por ejemplo, 35)
    t_jug, t_jug_rect = texto(t_jug_text, hud_center_x - 180, hud_center_y, color=COLOR_TEXTO_HUD, tam=25) 
    screen.blit(t_jug, t_jug_rect)

    # Puntos (Centrado)
    puntos_text = "Puntos:" + str(int(snake.puntos))
    puntos, puntos_rect = texto(puntos_text, hud_center_x, hud_center_y, color=COLOR_TEXTO_HUD, tam=25)
    screen.blit(puntos, puntos_rect)

    # Mejor Score (Derecha del Centro)
    mejor_text = "Mejor score:" + str(int(best_score))
    mejor, mejor_rect = texto(mejor_text, hud_center_x + 180, hud_center_y, color=COLOR_TEXTO_HUD, tam=25)
    screen.blit(mejor, mejor_rect)

    # --- Fin de partida y guardado del mejor score ---
    if limTmp <= 0:
        limTmp = 0
        game_center_x = width / 2
        game_center_y = (lenght + PLAYABLE_AREA_TOP) / 2
        t_end, t_end_rect = texto("LA PARTIDA HA TERMINADO", game_center_x, game_center_y, color=COLOR_TEXTO_HUD, tam=70, bold=True)
        padding = 20
        rect_fondo = pygame.Rect(t_end_rect.left - padding, t_end_rect.top - padding, 
                                 t_end_rect.width + padding * 2, t_end_rect.height + padding * 2)
        pygame.draw.rect(screen, (255, 255, 255), rect_fondo) # Dibujar el fondo blanco
        
        screen.blit(t_end, t_end_rect)


        if snake.puntos > best_score:
            best_score = snake.puntos
            guardar_mejor_score(best_score)

        if keys[pygame.K_INSERT] or keys[pygame.K_a]:
            running = False

    pygame.display.flip() 

pygame.quit()