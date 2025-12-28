import pygame
from pygame import mixer

pygame.init()
mixer.init()

mixer.music.load("videoplayback (1).mp3")

mixer.music.set_volume(0.7)

mixer.music.play()

#player nation
PLAYER_NATION = 2  # GREEN = PLAYER

#map (didnt understand this much gonna ask teacher)
map_data = [
    [1]*30 + [0]*10,
    [1]*30 + [0]*10,
    [1]*29 + [0]*11,
    [1]*28 + [0]*12,
    [1]*27 + [0]*13,
    [1]*26 + [0]*14,
    [1]*25 + [0]*15,
    [1]*24 + [0]*16,
    [1]*23 + [0]*17,
    [1]*22 + [0]*18,

    [1]*10 + [2]*20 + [0]*10,
    [1]*10 + [2]*20 + [0]*10,
    [2]*30 + [0]*10,
    [2]*31 + [0]*9,
    [2]*32 + [0]*8,
    [2]*33 + [0]*7,
    [2]*34 + [0]*6,
    [2]*35 + [0]*5,
    [2]*36 + [0]*4,
    [2]*37 + [0]*3,
]

ROWS = len(map_data)
COLS = len(map_data[0])

#window
UI_WIDTH = 300  #uh that right side panel thingy

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
SCREEN_WIDTH, SCREEN_HEIGHT = screen.get_size()
MAP_AREA_WIDTH = SCREEN_WIDTH - UI_WIDTH

pygame.display.set_caption("hoi4 from temu")

#title size
tile_w = MAP_AREA_WIDTH // COLS
tile_h = SCREEN_HEIGHT // ROWS
TILE_SIZE = min(tile_w, tile_h)

MAP_WIDTH = COLS * TILE_SIZE
MAP_HEIGHT = ROWS * TILE_SIZE

OFFSET_X = (MAP_AREA_WIDTH - MAP_WIDTH) // 2
OFFSET_Y = (SCREEN_HEIGHT - MAP_HEIGHT) // 2

#color
COLORS = {
    0: (40, 90, 160),    # Sea
    1: (180, 60, 60),    # Enemy
    2: (60, 180, 60),    # Player
}

UI_BG = (35, 35, 35)
UI_BORDER = (80, 80, 80)
TEXT_COLOR = (230, 230, 230)
PLAYER_BORDER = (255, 255, 0)

#font
font = pygame.font.SysFont("arial", 22)

#ui state
selected_tile = None  # (row, col)
open_diplomacy_menu = False

#flag
PLAYER_FLAG_RECT = pygame.Rect(20, 20, 80, 50)
diplomacy = {
    1: {
        "justifying": False,
        "timer": 0,
        "justify_time": 60,
        "can_declare": False
    },
}
wars = {}

#drag
dragging_menu = False
drag_offset_x = 0
drag_offset_y = 0
diplomacy_panel_rect = pygame.Rect(200, 100, 400, 300)

#help
def col_to_letter(col):
    result = ""
    while col >= 0:
        result = chr(col % 26 + ord('A')) + result
        col = col // 26 - 1
    return result

def get_tile(pos):
    x, y = pos
    if x >= MAP_AREA_WIDTH:
        return None
    c = (x - OFFSET_X) // TILE_SIZE
    r = (y - OFFSET_Y) // TILE_SIZE
    if 0 <= r < ROWS and 0 <= c < COLS:
        return r, c
    return None

#map
def draw_map():
    for r in range(ROWS):
        for c in range(COLS):
            tile = map_data[r][c]
            rect = pygame.Rect(
                OFFSET_X + c * TILE_SIZE,
                OFFSET_Y + r * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )

            pygame.draw.rect(screen, COLORS[tile], rect)

            if tile == PLAYER_NATION:
                pygame.draw.rect(screen, PLAYER_BORDER, rect, 2)
            else:
                pygame.draw.rect(screen, (0, 0, 0), rect, 1)

    if selected_tile:
        r, c = selected_tile
        rect = pygame.Rect(
            OFFSET_X + c * TILE_SIZE,
            OFFSET_Y + r * TILE_SIZE,
            TILE_SIZE,
            TILE_SIZE
        )
        pygame.draw.rect(screen, (255, 255, 255), rect, 3)

#ui draw
def draw_ui():
    panel_rect = pygame.Rect(MAP_AREA_WIDTH, 0, UI_WIDTH, SCREEN_HEIGHT)
    pygame.draw.rect(screen, UI_BG, panel_rect)
    pygame.draw.line(screen, UI_BORDER, (MAP_AREA_WIDTH, 0), (MAP_AREA_WIDTH, SCREEN_HEIGHT), 2)

    y = 30
    title = font.render("PROVINCE INFO", True, TEXT_COLOR)
    screen.blit(title, (MAP_AREA_WIDTH + 20, y))
    y += 40

    if selected_tile:
        r, c = selected_tile
        owner = map_data[r][c]
        tile_name = f"{col_to_letter(c)}{r + 1}"

        owner_text = "SEA"
        if owner == PLAYER_NATION:
            owner_text = "PLAYER"
        elif owner != 0:
            owner_text = "ENEMY"

        lines = [
            f"Tile: {tile_name}",
            f"Row: {r}",
            f"Column: {c}",
            f"Owner: {owner_text}",
        ]

        for line in lines:
            txt = font.render(line, True, TEXT_COLOR)
            screen.blit(txt, (MAP_AREA_WIDTH + 20, y))
            y += 30
    else:
        txt = font.render("Click a tile", True, TEXT_COLOR)
        screen.blit(txt, (MAP_AREA_WIDTH + 20, y))

#flag draw
def draw_flag():
    pygame.draw.rect(screen, (60,180,60), PLAYER_FLAG_RECT)
    txt = font.render("PLAYER", True, (0,0,0))
    screen.blit(txt, (PLAYER_FLAG_RECT.x + 5, PLAYER_FLAG_RECT.y + 10))

#diplomacy draw
def draw_diplomacy_menu():
    panel_rect = diplomacy_panel_rect
    pygame.draw.rect(screen, (50,50,50), panel_rect)
    pygame.draw.rect(screen, (200,200,200), panel_rect, 2)

    y = panel_rect.y + 20
    title = font.render("Diplomacy Menu", True, (255,255,255))
    screen.blit(title, (panel_rect.x + 20, y))
    y += 40

    for nation_id, data in diplomacy.items():
        txt = f"Nation {nation_id}"
        nation_txt = font.render(txt, True, (255,255,255))
        screen.blit(nation_txt, (panel_rect.x + 20, y))

        #justifying draw
        if data["justifying"] and not data["can_declare"]:
            remaining = max(0, int(data["justify_time"] - data["timer"]))
            countdown_txt = font.render(f"Justifying: {remaining}s", True, (255,255,0))
            screen.blit(countdown_txt, (panel_rect.x + 20, y + 25))  # below nation name

        #button drawing
        justify_rect = pygame.Rect(panel_rect.x + 200, y, 100, 30)
        pygame.draw.rect(screen, (200,0,0) if not data["can_declare"] else (0,200,0), justify_rect)
        btn_txt = "Justify" if not data["can_declare"] else "Declare"
        btn_render = font.render(btn_txt, True, (255,255,255))
        screen.blit(btn_render, (justify_rect.x + 5, justify_rect.y + 5))

        data["button_rect"] = justify_rect
        y += 60  # space for countdown + button

#war ui
def draw_war_ui():
    y = SCREEN_HEIGHT - 80
    x = 20
    for nation_id, war_data in wars.items():
        if war_data["at_war"]:
            rect = pygame.Rect(x, y, 80, 50)
            pygame.draw.rect(screen, (180,60,60), rect)
            txt = font.render(f"N{nation_id}", True, (255,255,255))
            screen.blit(txt, (rect.x + 5, rect.y + 15))
            war_data["flag_rect"] = rect
            x += 100

#main loop ig
clock = pygame.time.Clock()
running = True
while running:
    dt = clock.get_time() / 1000
    screen.fill((20, 20, 20))

    draw_map()
    draw_ui()
    draw_flag()

    #timers update
    for nation_id, data in diplomacy.items():
        if data["justifying"]:
            data["timer"] += dt
            if data["timer"] >= data["justify_time"]:
                data["justifying"] = False
                data["can_declare"] = True

    if open_diplomacy_menu:
        draw_diplomacy_menu()

    draw_war_ui()

    #event badum
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()

            #flag
            if PLAYER_FLAG_RECT.collidepoint(mouse_pos):
                open_diplomacy_menu = not open_diplomacy_menu

            #tile select
            tile = get_tile(mouse_pos)
            if tile:
                selected_tile = tile

            #diplomacy menu drag
            if open_diplomacy_menu and diplomacy_panel_rect.collidepoint(mouse_pos):
                dragging_menu = True
                drag_offset_x = mouse_pos[0] - diplomacy_panel_rect.x
                drag_offset_y = mouse_pos[1] - diplomacy_panel_rect.y

            #diplomacy thingy
            if open_diplomacy_menu:
                for nation_id, data in diplomacy.items():
                    if "button_rect" in data and data["button_rect"].collidepoint(mouse_pos):
                        if not data["can_declare"]:
                            data["justifying"] = True
                            data["timer"] = 0
                        else:
                            # Declare war
                            wars[nation_id] = {
                                "occupied": 0,
                                "peace_options": ["annex", "seize_treasury"],
                                "at_war": True
                            }
                            open_diplomacy_menu = False

        if event.type == pygame.MOUSEBUTTONUP:
            dragging_menu = False

        if event.type == pygame.MOUSEMOTION:
            if dragging_menu:
                mouse_x, mouse_y = event.pos
                diplomacy_panel_rect.x = mouse_x - drag_offset_x
                diplomacy_panel_rect.y = mouse_y - drag_offset_y

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
