import pygame
import random
import math

pygame.init()

FPS = 60
WIDTH, HEIGHT = 400, 400
ROWS = 4
COLS = 4

RECT_HEIGHT = HEIGHT // ROWS
RECT_WIDTH = WIDTH // ROWS

OUTLINE_COLOR = (187, 173, 160)
OUTLINE_THICKNESS = 10
BACKGROUND_COLOR = (205, 192, 180)
GAMEOVER_COLOR = (152,152,152)
FONT_COLOR = (119, 110, 101)

FONT = pygame.font.SysFont("comicsans", 30, bold=True)
FONT_BODY = pygame.font.SysFont("comicsans", 25, bold=True)
MOVE_VEL = 20 #20 pixels per second

WINDOW = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2048")

class Tile:
    COLORS = [
        (237, 229, 218),
        (238, 225, 201),
        (243, 178, 122),
        (246, 150, 101),
        (247, 124, 95),
        (247, 95, 59),
        (237, 208, 115),
        (237, 204, 99),
        (236, 202, 80),
        (237, 229, 218),
        (238, 225, 201),
    ]

    def __init__(self, value, row, col):
        self.value = value
        self.row = row
        self.col = col
        self.x = col * RECT_WIDTH
        self.y = row * RECT_HEIGHT

    def get_color(self):
        color_index = int(math.log2(self.value)) - 1
        color = self.COLORS[color_index]
        return color

    def draw(self, window):
        color = self.get_color()
        pygame.draw.rect(window, color, (self.x, self.y, RECT_WIDTH, RECT_HEIGHT))

        text = FONT.render(str(self.value), 1, FONT_COLOR)
        window.blit(
            text, 
            (self.x + (RECT_WIDTH / 2 - text.get_width() / 2),
             self.y + (RECT_HEIGHT / 2 - text.get_height() / 2)
            ),
        )

    def set_pos(self, ceil=False):
        if ceil:
            self.row = math.ceil(self.y / RECT_HEIGHT)
            self.col = math.ceil(self.x / RECT_WIDTH)
        else:
            self.row = math.floor(self.y / RECT_HEIGHT)
            self.col = math.floor(self.x / RECT_WIDTH)

    #delta is how much you want to move tile
    def move(self, delta):
        self.x += delta[0]
        self.y += delta[1]

def draw_grid(window):
    for row in range(1, ROWS):
        y = row * RECT_HEIGHT
        pygame.draw.line(window, OUTLINE_COLOR, (0, y), (WIDTH, y), OUTLINE_THICKNESS)

    for col in range(1, COLS):
        x = col * RECT_WIDTH
        pygame.draw.line(window, OUTLINE_COLOR, (x, 0), (x, HEIGHT), OUTLINE_THICKNESS)

    pygame.draw.rect(window, OUTLINE_COLOR, (0, 0, WIDTH, HEIGHT), OUTLINE_THICKNESS)

def draw(window, tiles):
    window.fill(BACKGROUND_COLOR)

    for tile in tiles.values():
        tile.draw(window)

    draw_grid(window)

    #runs previous draw/paint events in order (can overwrite each other)
    #update only happens after this is called
    pygame.display.update()

def get_random_pos(tiles):
    row = None
    col = None

    while True:
        row = random.randrange(0, ROWS)
        col = random.randrange(0, COLS)

        if f"{row}{col}" not in tiles:
            break

    return row, col

def move_tiles(window, tiles, clock, direction):
    updated = True
    blocks = set()

    match (direction):
        case "left":
            #need to start moving left to right
            #first tile to move is furthest to left
            #helps merge in right order
            sort_func = lambda x : x.col

            #sort in ascending (False) or descending (True) order
            reverse = False

            #how much to move each tile by for each frame
            delta = (-MOVE_VEL, 0)

            #if == 0 tile is at left boundary
            boundary_check = lambda tile: tile.col == 0 

            #looks at tile to left to see if merge or not
            #will return None if no tile
            get_next_tile = lambda tile: tiles.get(f"{tile.row}{tile.col - 1}")

            #whether or not should merge tile based on current movement of tile
            #have we moved far enough left that tiles are together? if not, keep moving tile
            merge_check = lambda tile, next_tile: tile.x > next_tile.x + MOVE_VEL

            #check move if tile to left is not same value as current
            #stop moving current once reach border of left tile
            move_check = lambda tile, next_tile: tile.x > next_tile.x + RECT_WIDTH + MOVE_VEL

            #whether rounding up or down when determining location of tile after move
            ceil = True

        case "right":
            sort_func = lambda x : x.col
            reverse = True
            delta = (MOVE_VEL, 0)
            boundary_check = lambda tile: tile.col == COLS - 1
            get_next_tile = lambda tile: tiles.get(f"{tile.row}{tile.col + 1}")
            merge_check = lambda tile, next_tile: tile.x < next_tile.x - MOVE_VEL
            move_check = lambda tile, next_tile: tile.x > next_tile.x + RECT_WIDTH + MOVE_VEL
            ceil = False

        case "up":
            sort_func = lambda x : x.row
            reverse = False
            delta = (0, -MOVE_VEL)
            boundary_check = lambda tile: tile.row == 0
            get_next_tile = lambda tile: tiles.get(f"{tile.row - 1}{tile.col}")
            merge_check = lambda tile, next_tile: tile.y > next_tile.y + MOVE_VEL
            move_check = lambda tile, next_tile: tile.y > next_tile.y + RECT_HEIGHT + MOVE_VEL
            ceil = True

        case "down":
            sort_func = lambda x : x.row
            reverse = True
            delta = (0, MOVE_VEL)
            boundary_check = lambda tile: tile.row == ROWS - 1
            get_next_tile = lambda tile: tiles.get(f"{tile.row + 1}{tile.col}")
            merge_check = lambda tile, next_tile: tile.y < next_tile.y - MOVE_VEL
            move_check = lambda tile, next_tile: tile.y + RECT_HEIGHT + MOVE_VEL < next_tile.y
            ceil = False

    while updated:
        clock.tick(FPS)
        updated = False
        sorted_tiles = sorted(tiles.values(), key=sort_func, reverse=reverse)

        for i, tile in enumerate(sorted_tiles):
            if boundary_check(tile):
                continue

            next_tile = get_next_tile(tile)

            if not next_tile:
                tile.move(delta)

            elif (
                tile.value == next_tile.value 
                and tile not in blocks 
                and next_tile not in blocks
            ):

                #are we in process of merging? if yes continue to merge
                if merge_check(tile, next_tile):
                    tile.move(delta)
                else:
                    next_tile.value *= 2
                    sorted_tiles.pop(i)

                    #tile just merged, add it to set to make sure it doesn't merge again
                    blocks.add(next_tile)

            elif move_check(tile, next_tile):
                tile.move(delta)
            else:
                continue
            
            tile.set_pos(ceil)
            updated = True

        update_tiles(window, tiles, sorted_tiles)

    return end_move(tiles)

def end_move(tiles):
    if len(tiles) == 16:
        return "lost"
    
    for tile in tiles.values():
        if tile.value == 2048:
            return "won" 
    
    row, col = get_random_pos(tiles)
    tiles[f"{row}{col}"] = Tile(random.choice([2, 4]), row, col)
    return "continue"

def update_tiles(window, tiles, sorted_tiles):
    tiles.clear()
    for tile in sorted_tiles:
        tiles[f"{tile.row}{tile.col}"] = tile

    draw(window, tiles)

def generate_tiles():
    tiles = {}
    for _ in range(2):
        row , col = get_random_pos(tiles)
        tiles[f"{row}{col}"] = Tile(2, row, col)

    return tiles

def lose_condition():
    tiles = {}
    for i in range(4):
        for j in range (4):
            tiles[f"{i}{j}"] = Tile(random.choice([2, 8, 32, 128, 512]), i, j)

    return tiles

def game_over_screen(game_status):
    game_over_screen_fade = pygame.Surface((WIDTH, HEIGHT))
    game_over_screen_fade.fill((0, 0, 0))
    game_over_screen_fade.set_alpha(128)

    text = FONT.render(f"You {game_status}!", True, (255,255,255))
    text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 3))
    text2 = FONT_BODY.render(f"Press R to restart", True, (255,255,255))
    text2_rect = text.get_rect(center=(WIDTH // 2 - text2.get_width() // 4, HEIGHT // 2))
    text3 = FONT_BODY.render(f"Press Q to quit", True, (255,255,255))
    text3_rect = text.get_rect(center=(WIDTH // 2 - text3.get_width() // 4, (2*HEIGHT // 3)))

    game_over_screen_fade.blit(text, text_rect)
    game_over_screen_fade.blit(text2, text2_rect)
    game_over_screen_fade.blit(text3, text3_rect)

    return game_over_screen_fade

def play_again():
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    print("restart")
                    return True
                elif event.key == pygame.K_q:
                    print("quit")
                    return False

def main(window):
    clock = pygame.time.Clock() #regulate speed of game
    run = True
    game_status = "continue"

    tiles = generate_tiles()

    while run:
        #runs at most 1 time per 60 seconds
        #standardizes how fast game runs across different platforms for different users
        clock.tick(FPS) 

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                run = False
                break
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    game_status = move_tiles(window, tiles, clock, "left")
                if event.key == pygame.K_RIGHT:
                    game_status = move_tiles(window, tiles, clock, "right")
                if event.key == pygame.K_UP:
                    game_status = move_tiles(window, tiles, clock, "up")
                if event.key == pygame.K_DOWN:
                    game_status = move_tiles(window, tiles, clock, "down")

        draw(window, tiles)

        if game_status == "won" or game_status == "lost":
            print(game_status)

            game_over_screen_fade = game_over_screen(game_status)
            window.blit(game_over_screen_fade, (0,0))

            pygame.display.flip()
            run = play_again()
            if run:
                game_status = "continue"
                tiles.clear()
                tiles = generate_tiles() 
                window.fill((255, 255, 255))
                pygame.display.flip()
                draw(window, tiles)


    #closes pygame window
    pygame.quit()

if __name__ == "__main__":
    main(WINDOW)