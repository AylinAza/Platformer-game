import pygame
from pygame.locals import *
from pygame import mixer

pygame.mixer.pre_init(44100, -16, 2, 512)
mixer.init()
pygame.init()

clock = pygame.time.Clock()

# Size of the Game Window
screen_width = 700
screen_height = 700

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Platformer")

# define font
font_go = pygame.font.SysFont("Bauhaus 93", 60)
font_score = pygame.font.SysFont("Bauhaus 93", 25)


# game variables
tile_size = 35
game_over = 0
main_menu = True
score = 0

# define colors
white = (255, 255, 255)
blue = (0, 0, 255)

# Load images
sword_img = pygame.image.load(r"img\swordGold.png")
bg_img = pygame.image.load(r"img\Untitled design.png")
restart_img = pygame.image.load(r"img\restart_btn.png")
start_img = pygame.image.load(r"img\start_btn.png")
exit_img = pygame.image.load(r"img\exit_btn.png")

# load sounds
pygame.mixer.music.load(r"img\music.wav")
pygame.mixer.music.play(-1, 0.0, 5000)
coin_fx = pygame.mixer.Sound(r"img\coin.wav")
jump_fx = pygame.mixer.Sound(r"img\jump.wav")
game_over_fx = pygame.mixer.Sound(r"img\game_over.wav")

# show grid lines 
# def draw_grid(): 
#     for line in range(0, 20):
# 	    pygame.draw.line(screen, (255, 255, 255), (0, line * tile_size), (screen_width, line * tile_size))
# 	    pygame.draw.line(screen, (255, 255, 255), (line * tile_size, 0), (line * tile_size, screen_height))

def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))

class Button():
    def __init__(self, x, y, image):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.clicked = False

    def draw(self):
        action = False

        # get mouse position
        pos = pygame.mouse.get_pos()

        # check mouseover and clicked conditions
        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1 and self.clicked == False:
                action = True
                self.clicked = True
        
        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False


        # show button
        screen.blit(self.image, self.rect)

        return action


class Player():
    def __init__(self, x, y):
        self.reset(x, y)

    def update(self, game_over):

        dx = 0
        dy = 0
        walk_cooldown = 5
        coli_thresh = 20

        if game_over == 0:
            # get key press
            key = pygame.key.get_pressed()
            if key[pygame.K_SPACE] and self.jumped == False and self.in_air == False:
                jump_fx.play()
                self.vel_y = -15
                self.jumped = True
            if not key[pygame.K_SPACE]:
                self.jumped = False
            if key[pygame.K_LEFT]:
                dx -= 5
                self.counter += 1
                self.direction = -1
            if key[pygame.K_RIGHT]:
                dx += 5
                self.counter += 1
                self.direction = 1
            if key[pygame.K_LEFT] == False and key[pygame.K_RIGHT] == False:
                self.counter = 0
                self.index = 0
                if self.direction == 1:
                    self.image = self.images_right[self.index]
                if self.direction == -1:
                    self.image = self.images_left[self.index]


            # handle animation
            if self.counter > walk_cooldown:
                self.counter = 0
                self.index += 1
                if self.index >= len(self.images_right):
                    self.index = 0
                if self.direction == 1:
                    self.image = self.images_right[self.index]
                if self.direction == -1:
                    self.image = self.images_left[self.index]

            # add gravity 
            self.vel_y += 1
            if self.vel_y > 10:
                self.vel_y = 10

            dy += self.vel_y

            # collision check
            self.in_air = True
            for tile in world.tile_list:
                # x direction collision
                if tile[1].colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0 

                # y direction collision
                if tile[1].colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                    # check if below the ground (jumping)
                    if self.vel_y < 0:
                        dy = tile[1].bottom - self.rect.top
                        self.vel_y = 0
                    # check if above the ground (falling)
                    elif self.vel_y >= 0:
                        dy = tile[1].top - self.rect.bottom
                        self.vel_y = 0
                        self.in_air = False
            
            # enemy collision check
            if pygame.sprite.spritecollide(self, blob_group, False):
                game_over = -1
                game_over_fx.play()
            
            # lava collision check
            if pygame.sprite.spritecollide(self, lava_group, False):
                game_over = -1
                game_over_fx.play()

            # Exit collision check
            if pygame.sprite.spritecollide(self, exit_group, False):
                game_over = 1

            # Platform collision check
            for platform in platform_group:
                # collision in x direction
                if platform.rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                    dx = 0
                # collision in y direction
                if platform.rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                    # check if below platform
                    if abs((self.rect.top + dy) - platform.rect.bottom) < coli_thresh:
                        self.vel_y = 0
                        dy = platform.rect.bottom - self.rect.top
                    # Check if above platform
                    elif abs((self.rect.bottom + dy) - platform.rect.top) < coli_thresh:
                        self.rect.bottom = platform.rect.top - 1
                        self.in_air = False
                        dy = 0
                    # move sideways with platform
                    if platform.move_x != 0:
                        self.rect.x += platform.move_direction


            # update player coordinates
            self.rect.x += dx
            self.rect.y += dy

        elif game_over == -1:
            self.image = self.dead_image
            draw_text("Game Over", font_go, blue, (screen_width // 3) - 23, screen_height // 3 + 50)
            # if self.rect.y > 200:
            self.rect.y -= 4

        # show player on the screen 
        screen.blit(self.image, self.rect)
        # pygame.draw.rect(screen, (255, 255, 255), self.rect, 2) # white boader over tiles

        return game_over
    
    def reset(self, x, y):
        self.images_right = []
        self.images_left = []
        self.index = 0
        self.counter = 0
        for num in range(1, 5):
            img_right = pygame.image.load(f"img/guy{num}.png")
            img_right = pygame.transform.scale(img_right, (35, 70))
            img_left = pygame.transform.flip(img_right, True, False)
            self.images_right.append(img_right)
            self.images_left.append(img_left)
        self.dead_image = pygame.image.load(r"img\ghost.png")
        self.image = self.images_right[self.index]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self.vel_y = 0
        self.jumped = False
        self.direction = 0
        self.in_air = True



class World():
    def __init__(self, data):
        self.tile_list = []
        
        # load images
        top_left_wall = pygame.image.load(r"img\houseGrayTopLeft.png")
        top_center_wall = pygame.image.load(r"img\houseGrayTopMid.png")
        mid_left_wall = pygame.image.load(r"img\houseGrayMidLeft.png")
        top_right_wall = pygame.image.load(r"img\houseGrayTopRight.png")
        mid_right_wall = pygame.image.load(r"img\houseGrayMidRight.png")
        bottom_left_floor = pygame.image.load(r"img\houseGrayBottomLeft.png")
        bottom_center_floor = pygame.image.load(r"img\houseGrayBottomMid.png")
        bottom_right_floor = pygame.image.load(r"img\houseGrayBottomRight.png")
        wall = pygame.image.load(r"img\houseGray.png")
        castle = pygame.image.load(r"img\castle.png")
        mid_castle = pygame.image.load(r"img\castleHalf.png")
        exit = pygame

        row_count = 0
        for row in data:
            col_count = 0
            for tile in row:
                if tile == 1:
                    img = pygame.transform.scale(top_center_wall, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 2:
                    img = pygame.transform.scale(mid_left_wall, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 3:
                    img = pygame.transform.scale(mid_right_wall, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 4:
                    img = pygame.transform.scale(top_left_wall, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 5:
                    img = pygame.transform.scale(top_right_wall, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 6:
                    img = pygame.transform.scale(bottom_left_floor, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 7:
                    img = pygame.transform.scale(bottom_center_floor, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 8:
                    img = pygame.transform.scale(bottom_right_floor, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 9:
                    img = pygame.transform.scale(wall, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 10:
                    img = pygame.transform.scale(castle, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 11:
                    blob = Enemy(col_count * tile_size - 10, row_count * tile_size)
                    blob_group.add(blob)
                elif tile == 12:
                    lava = Lava(col_count * tile_size, row_count * tile_size + tile_size // 2)
                    lava_group.add(lava)
                elif tile == 13:
                    exit = Exit(col_count * tile_size, row_count * tile_size - (tile_size // 2))
                    exit_group.add(exit)
                elif tile == 14:
                    coin = Coin(col_count * tile_size + (tile_size // 2), row_count * tile_size + (tile_size // 2)) # change thisss for coordinations
                    coin_group.add(coin)
                elif tile == 15:
                    img = pygame.transform.scale(mid_castle, (tile_size, tile_size))
                    img_rect = img.get_rect()
                    img_rect.x = col_count * tile_size
                    img_rect.y = row_count * tile_size
                    tile = (img, img_rect)
                    self.tile_list.append(tile)
                elif tile == 16: # moves left and right
                    platform = Platform(col_count * tile_size, row_count * tile_size, 1, 0)
                    platform_group.add(platform)
                elif tile == 17: # moves up and down
                    platform = Platform(col_count * tile_size, row_count * tile_size, 0, 1)
                    platform_group.add(platform)

                col_count += 1
            row_count += 1
    
    def draw(self):
        for tile in self.tile_list:
            screen.blit(tile[0], tile[1])
            # pygame.draw.rect(screen, (255, 255, 255), tile[1], 2)


class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, move_x, move_y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load(r"img\castleHalf.png")
        self.image = pygame.transform.scale(img, (tile_size, tile_size))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.move_counter = 0
        self.move_direction = 1
        self.move_x = move_x
        self.move_y = move_y
    
    def update(self):
        self.rect.x += self.move_direction * self.move_x
        self.rect.y += self.move_direction * self.move_y
        self.move_counter += 1
        if abs(self.move_counter) > 50:
            self.move_direction *= -1
            self.move_counter *= -1


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load(r"img\blob.png")
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.move_direction = 1
        self.move_counter = 0 

    def update(self):
        self.rect.x += self.move_direction
        self.move_counter += 1
        if abs(self.move_counter) > 50:
            self.move_direction *= -1
            self.move_counter *= -1


class Lava(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load(r"img\lava.png")
        self.image = pygame.transform.scale(img, (tile_size, tile_size // 2))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load(r"img\coin.png")
        self.image = pygame.transform.scale(img, (tile_size // 2, tile_size // 2))
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)


class Exit(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        img = pygame.image.load(r"img\exit.png")
        self.image = pygame.transform.scale(img, (tile_size, tile_size * 1.5))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

map_data = [
[4 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 1 , 5 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 3 ],
[2 , 0 , 0 , 0 , 0 , 14, 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 13, 3 ],
[2 , 0 , 0 , 0 , 0 , 10, 0 , 0 , 0 , 0 , 0 , 14, 0 , 0 , 0 , 0 , 0 , 10, 10, 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 10, 10, 0 , 14, 0 , 0 , 0 , 0 , 0 , 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 17, 0 , 0 , 0 , 10, 10, 0 , 17, 0 , 0 , 0 , 3 ],
[2 , 14, 0 , 0 , 10, 10, 10, 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 3 ],
[2 , 10, 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 3 ],
[2 , 0 , 10, 0 , 0 , 14, 0 , 14, 0 , 0 , 0 , 0 , 15, 0 , 0 , 0 , 0 , 0 , 0 , 3 ],
[2 , 0 , 0 , 10, 0 , 0 , 16, 0 , 0 , 0 , 0 , 11, 0 , 0 , 11, 0 , 0 , 0 , 0 , 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 10, 10, 10, 10, 10, 10, 10, 0 , 0 , 0 , 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 10, 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 14, 0 , 14, 0 , 0 , 0 , 0 , 0 , 0 , 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 0 , 10, 0 , 10, 0 , 10, 10, 10, 10, 10, 3 ],
[2 , 0 , 0 , 0 , 0 , 0 , 10, 10, 10, 12, 12, 12, 12, 12, 9 , 9 , 9 , 9 , 9 , 3 ],
[2 , 0 , 0 , 0 , 0 , 10, 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 3 ],
[2 , 0 , 0 , 0 , 10, 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 9 , 3 ],
[6 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 7 , 8 ],
]
# we can save diffrent level maps in files then use files

player = Player(65, screen_height - 107)

platform_group = pygame.sprite.Group()
blob_group = pygame.sprite.Group()
lava_group = pygame.sprite.Group()
coin_group = pygame.sprite.Group()
exit_group = pygame.sprite.Group()

# create coin for showing the score
score_coin = Coin(tile_size // 2 + 2, tile_size // 2)
coin_group.add(score_coin)

world = World(map_data)

# buttons
restsart_button = Button(screen_width // 2 - 60, screen_height // 2, restart_img)
start_button = Button(screen_width // 2 - 155, screen_height // 3.5 + 9, start_img)
exit_button = Button(screen_width // 2 - 133, screen_height // 2, exit_img)


# Running the game
run = True
while run == True:

    clock.tick(60) 

    # image show
    screen.blit(bg_img, (-90, 0))
    screen.blit(sword_img, (70, 75))
    screen.blit(sword_img, (550, 550)) 
    
    # grids
    # draw_grid()

    if main_menu:
        if exit_button.draw():
            run = False
        if start_button.draw():
            main_menu = False
    else:
        world.draw()

        # playing
        if game_over == 0:
            blob_group.update()
            platform_group.update()
            # update score
            # Has coin been collected?
            if pygame.sprite.spritecollide(player, coin_group, True):
                score += 1
                coin_fx.play()
            draw_text('X ' + str(score), font_score, white, tile_size - 5, 4.5)

        platform_group.draw(screen)
        blob_group.draw(screen)
        lava_group.draw(screen)
        coin_group.draw(screen)
        exit_group.draw(screen)

        game_over = player.update(game_over)

        # restart button if player has died
        if game_over == -1:
            if restsart_button.draw():
                player.reset(65, screen_height - 107)

                platform_group.empty()
                blob_group.empty()
                lava_group.empty()
                coin_group.empty()
                exit_group.empty()

                world = World(map_data)

                score_coin = Coin(tile_size // 2 + 2, tile_size // 2)
                coin_group.add(score_coin)

                game_over = 0
                score = 0

        # Player won
        if game_over == 1:
            draw_text("YOU WON!", font_go, blue, (screen_width // 3) - 23, screen_height // 3 + 50)

            if restsart_button.draw():
                player.reset(65, screen_height - 107)

                platform_group.empty()
                blob_group.empty()
                lava_group.empty()
                coin_group.empty()
                exit_group.empty()

                world = World(map_data)

                score_coin = Coin(tile_size // 2 + 2, tile_size // 2)
                coin_group.add(score_coin)

                game_over = 0
                score = 0


    # Closing the Game with escape key(Esc Key) or close button
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                run = False

    pygame.display.update()

pygame.quit()