import pygame
import random
import time

# 初始化pygame
pygame.init()

# 游戏常量
SCREEN_WIDTH = 880
SCREEN_HEIGHT = 800
TILE_SIZE = 40
FPS = 60

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BRICK_COLOR = (139, 69, 19)  # 砖墙颜色
STEEL_COLOR = (192, 192, 192)  # 钢墙颜色
GRASS_COLOR = (34, 139, 34)  # 草丛颜色
WATER_COLOR = (0, 100, 200)  # 水域颜色
BASE_COLOR = (255, 215, 0)  # 基地颜色（金色老鹰）
PLAYER_COLOR = (0, 128, 255)  # 玩家坦克颜色
ENEMY_COLOR = (255, 0, 0)  # 敌人坦克颜色
BULLET_COLOR = (255, 255, 0)  # 子弹颜色

# 方向常量
UP = 0
DOWN = 1
LEFT = 2
RIGHT = 3

# 地图元素常量
EMPTY = 0
BRICK = 1
STEEL = 2
GRASS = 3
WATER = 4
BASE = 5

# 游戏状态
GAME_MENU = 0
GAME_PLAYING = 1
GAME_PAUSED = 2
GAME_WON = 3
GAME_LOST = 4

# 创建游戏窗口
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("坦克大战 - Battle City")

# 时钟对象，用于控制游戏帧率
clock = pygame.time.Clock()

# 游戏字体
font_large = pygame.font.Font(None, 74)
font_medium = pygame.font.Font(None, 50)
font_small = pygame.font.Font(None, 36)


# 地图定义
game_map = [
    # 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19
    [0,0,0,0,0,0,0,0,0,0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # 0
    [0,0,0,0,0,0,0,0,0,0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # 1
    [0,1,1,0,0,1,1,0,0,1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1],  # 2
    [0,1,1,0,0,1,1,0,0,1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1],  # 3
    [0,1,1,0,0,1,1,0,0,2, 2, 2, 2, 0, 0, 1, 1, 0, 0, 1, 1],  # 4
    [0,1,1,0,0,1,1,0,0,2, 2, 2, 2, 0, 0, 1, 1, 0, 0, 1, 1],  # 5
    [0,1,1,1,1,1,1,0,0,1, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1],  # 6
    [0,1,1,1,1,1,1,0,0,3, 3, 3, 3, 0, 0, 1, 1, 1, 1, 1, 1],  # 7
    [0,0,0,0,0,0,0,0,0,3, 3, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0],  # 8
    [0,1,1,0,0,1,1,0,0,1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1],  # 9
    [0,1,1,0,0,1,1,0,0,1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1],  # 10
    [0,1,1,0,0,1,1,0,0,0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1],  # 11
    [0,1,1,0,0,1,1,0,0,0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 1],  # 12
    [0,0,0,0,0,0,0,0,0,0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # 13
    [0,4,4,0,0,0,0,0,0,0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 4],  # 14
    [0,4,4,0,0,0,0,0,0,0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 4],  # 15
    [0,0,0,0,0,1,1,0,0,0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0],  # 16
    [0,0,0,0,0,1,1,0,0,0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0],  # 17
    [0,0,0,0,0,0,0,0,0,0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0],  # 18 (第9列改为空地)
    [0,0,0,0,0,0,0,0,0,0, 1, 5, 1, 0, 0, 0, 0, 0, 0, 0, 0],  # 19 (第9列改为空地)
]

# 子弹类
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction, owner):
        super().__init__()
        self.width = 8
        self.height = 8
        self.direction = direction
        self.speed = 8
        self.owner = owner  # 'player' 或 'enemy'
        self.active = True
        
        # 根据方向设置位置
        if direction == UP:
            self.x = x + 16
            self.y = y - 10
        elif direction == DOWN:
            self.x = x + 16
            self.y = y + 40
        elif direction == LEFT:
            self.x = x - 10
            self.y = y + 16
        elif direction == RIGHT:
            self.x = x + 40
            self.y = y + 16
        
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self):
        if not self.active:
            return
        
        # 根据方向移动
        if self.direction == UP:
            self.y -= self.speed
        elif self.direction == DOWN:
            self.y += self.speed
        elif self.direction == LEFT:
            self.x -= self.speed
        elif self.direction == RIGHT:
            self.x += self.speed
        
        # 更新矩形位置
        self.rect.x = self.x
        self.rect.y = self.y
        
        # 边界检测
        if self.x < 0 or self.x > SCREEN_WIDTH or self.y < 0 or self.y > SCREEN_HEIGHT:
            self.active = False
    
    def draw(self, screen):
        if self.active:
            pygame.draw.ellipse(screen, BULLET_COLOR, self.rect)


# 坦克基类
class Tank(pygame.sprite.Sprite):
    def __init__(self, x, y, color, direction=UP):
        super().__init__()
        self.width = 40
        self.height = 40
        self.x = x
        self.y = y
        self.color = color
        self.direction = direction
        self.speed = 3
        self.health = 1
        self.max_bullets = 1
        self.bullets = []
        self.last_shot_time = 0
        self.shoot_cooldown = 500  # 毫秒
        self.active = True
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def move(self, dx, dy, map_data):
        # 分别处理 X 和 Y 方向的移动，这样可以让坦克在斜向碰撞时更好地滑动
        if dx != 0:
            new_x = self.x + dx
            # 边界检测 - X
            if new_x < 0 or new_x > SCREEN_WIDTH - self.width:
                new_x = self.x
            # 碰撞检测 - X
            if not self.check_collision(new_x, self.y, map_data):
                self.x = new_x
        
        if dy != 0:
            new_y = self.y + dy
            # 边界检测 - Y
            if new_y < 0 or new_y > SCREEN_HEIGHT - self.height:
                new_y = self.y
            # 碰撞检测 - Y
            if not self.check_collision(self.x, new_y, map_data):
                self.y = new_y
        
        self.rect.x = self.x
        self.rect.y = self.y
    
    def check_collision(self, x, y, map_data):
        # 检查坦克整个矩形区域内的所有地图格子
        # 计算坦克覆盖的地图格子范围
        left_tile = int(x // TILE_SIZE)
        right_tile = int((x + self.width - 1) // TILE_SIZE)
        top_tile = int(y // TILE_SIZE)
        bottom_tile = int((y + self.height - 1) // TILE_SIZE)
        
        # 遍历所有覆盖的格子
        for tile_y in range(top_tile, bottom_tile + 1):
            for tile_x in range(left_tile, right_tile + 1):
                # 检查是否在地图范围内
                if 0 <= tile_y < len(map_data) and 0 <= tile_x < len(map_data[0]):
                    tile_type = map_data[tile_y][tile_x]
                    # 砖墙、钢墙、水域都会阻挡坦克
                    if tile_type in [BRICK, STEEL, WATER]:
                        return True
        
        return False
    
    def shoot(self):
        current_time = pygame.time.get_ticks()
        # 检查是否可以射击（冷却时间和子弹数量限制）
        if current_time - self.last_shot_time >= self.shoot_cooldown:
            active_bullets = [b for b in self.bullets if b.active]
            if len(active_bullets) < self.max_bullets:
                bullet = Bullet(self.x, self.y, self.direction, 'player' if isinstance(self, Player) else 'enemy')
                self.bullets.append(bullet)
                self.last_shot_time = current_time
                return bullet
        return None
    
    def update_bullets(self):
        for bullet in self.bullets:
            bullet.update()
        # 移除不活跃的子弹
        self.bullets = [b for b in self.bullets if b.active]
    
    def draw_bullets(self, screen):
        for bullet in self.bullets:
            bullet.draw(screen)
    
    def take_damage(self):
        self.health -= 1
        if self.health <= 0:
            self.active = False
    
    def draw(self, screen):
        if not self.active:
            return
        
        # 绘制坦克主体
        pygame.draw.rect(screen, self.color, (self.x + 5, self.y + 5, 30, 30))
        
        # 绘制炮管
        if self.direction == UP:
            pygame.draw.rect(screen, self.color, (self.x + 17, self.y - 5, 6, 15))
        elif self.direction == DOWN:
            pygame.draw.rect(screen, self.color, (self.x + 17, self.y + 30, 6, 15))
        elif self.direction == LEFT:
            pygame.draw.rect(screen, self.color, (self.x - 5, self.y + 17, 15, 6))
        elif self.direction == RIGHT:
            pygame.draw.rect(screen, self.color, (self.x + 30, self.y + 17, 15, 6))
        
        # 绘制轮子
        pygame.draw.rect(screen, (50, 50, 50), (self.x, self.y, 5, 40))
        pygame.draw.rect(screen, (50, 50, 50), (self.x + 35, self.y, 5, 40))


# 玩家坦克类
class Player(Tank):
    def __init__(self, x, y):
        super().__init__(x, y, PLAYER_COLOR, UP)
        self.health = 3
        self.lives = 3
        self.max_bullets = 2
    
    def update(self, keys, map_data):
        if not self.active:
            return
        
        dx = 0
        dy = 0
        
        # 根据按键移动 - 使用 if 而不是 elif，确保每个按键都被检测
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.direction = UP
            dy = -self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.direction = DOWN
            dy = self.speed
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.direction = LEFT
            dx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.direction = RIGHT
            dx = self.speed
        
        # 优先级处理：如果同时按多个方向，只处理一个
        if dy != 0:
            dx = 0
        if dx != 0 or dy != 0:
            self.move(dx, dy, map_data)
        
        self.update_bullets()
    
    def respawn(self):
        if self.lives > 0:
            self.lives -= 1
            self.health = 3
            self.active = True
            # 重置到初始位置
            self.x = 8 * TILE_SIZE
            self.y = 13 * TILE_SIZE
            self.direction = UP
            self.rect.x = self.x
            self.rect.y = self.y
            return True
        return False


# 敌人坦克类
class Enemy(Tank):
    def __init__(self, x, y):
        super().__init__(x, y, ENEMY_COLOR, DOWN)
        self.direction_change_timer = 0
        self.direction_change_interval = 120  # 帧数 - 增加到2秒
        self.shoot_timer = 0
        self.shoot_interval = 60  # 帧数
        self.last_move_success = True
    
    def update(self, map_data):
        if not self.active:
            return
        
        # 方向改变逻辑
        self.direction_change_timer += 1
        
        # 定期随机改变方向（如果最近移动成功）
        if self.last_move_success and self.direction_change_timer >= self.direction_change_interval:
            self.direction_change_timer = 0
            # 70%概率继续当前方向，30%概率随机改变
            if random.random() < 0.3:
                directions = [UP, DOWN, LEFT, RIGHT]
                self.direction = random.choice(directions)
        
        # 移动逻辑
        dx = 0
        dy = 0
        
        if self.direction == UP:
            dy = -self.speed
        elif self.direction == DOWN:
            dy = self.speed
        elif self.direction == LEFT:
            dx = -self.speed
        elif self.direction == RIGHT:
            dx = self.speed
        
        # 尝试移动
        old_x = self.x
        old_y = self.y
        self.move(dx, dy, map_data)
        
        # 检查是否完全没有移动（两个方向都被阻挡）
        if self.x == old_x and self.y == old_y:
            # 完全被阻挡，随机改变方向
            directions = [UP, DOWN, LEFT, RIGHT]
            # 优先选择不同的方向
            if len(directions) > 1:
                directions.remove(self.direction)
            self.direction = random.choice(directions)
            self.direction_change_timer = 0
            self.last_move_success = False
        else:
            self.last_move_success = True
        
        # 射击逻辑
        self.shoot_timer += 1
        if self.shoot_timer >= self.shoot_interval:
            self.shoot_timer = 0
            if random.random() < 0.4:  # 40%的概率射击
                self.shoot()
        
        self.update_bullets()


# 游戏类
class Game:
    def __init__(self):
        self.state = GAME_MENU
        self.player = None
        self.enemies = []
        self.map_data = [row[:] for row in game_map]
        self.score = 0
        self.enemies_killed = 0
        self.total_enemies = 10
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 180  # 帧数
        self.max_enemies_on_screen = 4
        self.base_destroyed = False
        self.all_sprites = pygame.sprite.Group()
        
        # 敌人生成点
        self.spawn_points = [
            (0, 0),
            (10 * TILE_SIZE, 0),
            (20 * TILE_SIZE, 0)
        ]
    
    def reset(self):
        self.state = GAME_PLAYING
        # 玩家初始位置：第8列第13行 (更开阔的位置)
        self.player = Player(8 * TILE_SIZE, 13 * TILE_SIZE)
        self.enemies = []
        self.map_data = [row[:] for row in game_map]
        self.score = 0
        self.enemies_killed = 0
        self.total_enemies = 10
        self.enemy_spawn_timer = 0
        self.base_destroyed = False
        self.all_sprites.empty()
        self.all_sprites.add(self.player)
        
        # 初始生成一些敌人
        self.spawn_enemy()
    
    def spawn_enemy(self):
        active_enemies = [e for e in self.enemies if e.active]
        if len(active_enemies) < self.max_enemies_on_screen and self.enemies_killed + len(active_enemies) < self.total_enemies:
            # 选择一个生成点
            spawn_point = random.choice(self.spawn_points)
            enemy = Enemy(spawn_point[0], spawn_point[1])
            self.enemies.append(enemy)
            self.all_sprites.add(enemy)
    
    def update(self, keys):
        if self.state != GAME_PLAYING:
            return
        
        # 更新玩家
        self.player.update(keys, self.map_data)
        
        # 空格键射击
        if keys[pygame.K_SPACE]:
            self.player.shoot()
        
        # 更新敌人
        for enemy in self.enemies:
            enemy.update(self.map_data)
            # 即使敌人已死亡，也要更新其子弹
            if not enemy.active:
                enemy.update_bullets()
        
        # 清理已死亡的敌人（子弹已全部消失的）
        self.enemies = [e for e in self.enemies if e.active or len([b for b in e.bullets if b.active]) > 0]
        
        # 敌人生成
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= self.enemy_spawn_interval:
            self.enemy_spawn_timer = 0
            self.spawn_enemy()
        
        # 碰撞检测
        self.check_collisions()
        
        # 检查游戏状态
        self.check_game_state()
    
    def check_collisions(self):
        # 玩家子弹与地图碰撞
        for bullet in self.player.bullets:
            if not bullet.active:
                continue
            self.check_bullet_map_collision(bullet, self.player)
        
        # 敌人子弹与地图碰撞
        for enemy in self.enemies:
            for bullet in enemy.bullets:
                if not bullet.active:
                    continue
                self.check_bullet_map_collision(bullet, enemy)
        
        # 玩家子弹与敌人碰撞
        for bullet in self.player.bullets:
            if not bullet.active:
                continue
            for enemy in self.enemies:
                if enemy.active and bullet.rect.colliderect(enemy.rect):
                    bullet.active = False
                    enemy.take_damage()
                    if not enemy.active:
                        self.enemies_killed += 1
                        self.score += 100
        
        # 敌人子弹与玩家碰撞
        for enemy in self.enemies:
            for bullet in enemy.bullets:
                if not bullet.active:
                    continue
                if self.player.active and bullet.rect.colliderect(self.player.rect):
                    bullet.active = False
                    self.player.take_damage()
                    if not self.player.active:
                        if not self.player.respawn():
                            self.state = GAME_LOST
    
    def check_bullet_map_collision(self, bullet, shooter):
        # 计算子弹所在的地图格子
        tile_x = int(bullet.x // TILE_SIZE)
        tile_y = int(bullet.y // TILE_SIZE)
        
        # 检查是否在地图范围内
        if 0 <= tile_y < len(self.map_data) and 0 <= tile_x < len(self.map_data[0]):
            tile_type = self.map_data[tile_y][tile_x]
            
            if tile_type == BRICK:
                # 砖墙可以被破坏
                bullet.active = False
                self.map_data[tile_y][tile_x] = EMPTY
            
            elif tile_type == STEEL:
                # 钢墙不可破坏
                bullet.active = False
            
            elif tile_type == BASE:
                # 基地被击中
                bullet.active = False
                self.base_destroyed = True
    
    def check_game_state(self):
        # 检查失败条件
        if self.base_destroyed:
            self.state = GAME_LOST
        
        # 检查胜利条件
        if self.enemies_killed >= self.total_enemies:
            self.state = GAME_WON
    
    def draw_map(self, screen):
        for y, row in enumerate(self.map_data):
            for x, tile in enumerate(row):
                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                
                if tile == BRICK:
                    # 绘制砖墙纹理
                    pygame.draw.rect(screen, BRICK_COLOR, rect)
                    # 添加砖块线条
                    pygame.draw.line(screen, (80, 40, 10), (x*TILE_SIZE, y*TILE_SIZE+20), (x*TILE_SIZE+40, y*TILE_SIZE+20), 2)
                    pygame.draw.line(screen, (80, 40, 10), (x*TILE_SIZE+20, y*TILE_SIZE), (x*TILE_SIZE+20, y*TILE_SIZE+20), 2)
                    pygame.draw.line(screen, (80, 40, 10), (x*TILE_SIZE+10, y*TILE_SIZE+20), (x*TILE_SIZE+10, y*TILE_SIZE+40), 2)
                    pygame.draw.line(screen, (80, 40, 10), (x*TILE_SIZE+30, y*TILE_SIZE+20), (x*TILE_SIZE+30, y*TILE_SIZE+40), 2)
                
                elif tile == STEEL:
                    # 绘制钢墙
                    pygame.draw.rect(screen, STEEL_COLOR, rect)
                    pygame.draw.rect(screen, (150, 150, 150), rect, 3)
                    # 添加高光效果
                    pygame.draw.line(screen, (220, 220, 220), (x*TILE_SIZE+5, y*TILE_SIZE+5), (x*TILE_SIZE+35, y*TILE_SIZE+5), 2)
                
                elif tile == GRASS:
                    # 绘制草丛
                    pygame.draw.rect(screen, GRASS_COLOR, rect)
                    # 添加草的纹理
                    for i in range(5):
                        pygame.draw.line(screen, (20, 100, 20), 
                                         (x*TILE_SIZE + 8 + i*6, y*TILE_SIZE + 10),
                                         (x*TILE_SIZE + 8 + i*6, y*TILE_SIZE + 35), 2)
                
                elif tile == WATER:
                    # 绘制水域
                    pygame.draw.rect(screen, WATER_COLOR, rect)
                    # 添加水波纹
                    pygame.draw.arc(screen, (50, 150, 255), 
                                   (x*TILE_SIZE+5, y*TILE_SIZE+10, 30, 20), 
                                   0, 3.14, 2)
                
                elif tile == BASE:
                    # 绘制基地（金色老鹰）
                    pygame.draw.rect(screen, BASE_COLOR, rect)
                    # 简化的老鹰图案
                    pygame.draw.circle(screen, (255, 165, 0), (x*TILE_SIZE+20, y*TILE_SIZE+20), 15)
                    pygame.draw.polygon(screen, (200, 100, 0), [
                        (x*TILE_SIZE+10, y*TILE_SIZE+15),
                        (x*TILE_SIZE+5, y*TILE_SIZE+5),
                        (x*TILE_SIZE+15, y*TILE_SIZE+12)
                    ])
                    pygame.draw.polygon(screen, (200, 100, 0), [
                        (x*TILE_SIZE+30, y*TILE_SIZE+15),
                        (x*TILE_SIZE+35, y*TILE_SIZE+5),
                        (x*TILE_SIZE+25, y*TILE_SIZE+12)
                    ])
    
    def draw_hud(self, screen):
        # 绘制分数
        score_text = font_small.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        # 绘制生命值
        if self.player:
            lives_text = font_small.render(f"Lives: {self.player.lives}", True, WHITE)
            screen.blit(lives_text, (10, 50))
        
        # 绘制剩余敌人
        remaining = self.total_enemies - self.enemies_killed
        enemies_text = font_small.render(f"Enemies Left: {remaining}", True, WHITE)
        screen.blit(enemies_text, (SCREEN_WIDTH - 200, 10))
    
    def draw_menu(self, screen):
        # 绘制菜单
        screen.fill(BLACK)
        
        title = font_large.render("TANK BATTLE", True, (0, 255, 0))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        screen.blit(title, title_rect)
        
        start_text = font_medium.render("Press ENTER to Start", True, WHITE)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(start_text, start_rect)
        
        controls_text = font_small.render("Controls: WASD/Arrows - Move, SPACE - Shoot", True, (150, 150, 150))
        controls_rect = controls_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        screen.blit(controls_text, controls_rect)
    
    def draw_game_over(self, screen):
        # 绘制游戏结束画面
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        if self.state == GAME_WON:
            game_over_text = font_large.render("YOU WIN!", True, (0, 255, 0))
        else:
            game_over_text = font_large.render("GAME OVER", True, (255, 0, 0))
        
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        screen.blit(game_over_text, game_over_rect)
        
        score_text = font_medium.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        screen.blit(score_text, score_rect)
        
        restart_text = font_small.render("Press R to Restart or Q to Quit", True, (150, 150, 150))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        screen.blit(restart_text, restart_rect)
    
    def draw(self, screen):
        if self.state == GAME_MENU:
            self.draw_menu(screen)
        elif self.state == GAME_PLAYING or self.state == GAME_PAUSED:
            screen.fill(BLACK)
            
            # 绘制地图
            self.draw_map(screen)
            
            # 绘制玩家
            if self.player:
                self.player.draw(screen)
                self.player.draw_bullets(screen)
            
            # 绘制敌人
            for enemy in self.enemies:
                enemy.draw(screen)
                enemy.draw_bullets(screen)
            
            # 绘制HUD
            self.draw_hud(screen)
            
            # 暂停状态
            if self.state == GAME_PAUSED:
                pause_text = font_large.render("PAUSED", True, (255, 255, 0))
                pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                screen.blit(pause_text, pause_rect)
        elif self.state in [GAME_WON, GAME_LOST]:
            # 先绘制游戏画面
            screen.fill(BLACK)
            self.draw_map(screen)
            if self.player:
                self.player.draw(screen)
            for enemy in self.enemies:
                enemy.draw(screen)
            
            # 然后绘制游戏结束界面
            self.draw_game_over(screen)


# 主游戏循环
def main():
    game = Game()
    running = True
    
    while running:
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                # 菜单状态
                if game.state == GAME_MENU:
                    if event.key == pygame.K_RETURN:
                        game.reset()
                
                # 游戏中状态
                elif game.state == GAME_PLAYING:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                        game.state = GAME_PAUSED
                
                # 暂停状态
                elif game.state == GAME_PAUSED:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                        game.state = GAME_PLAYING
                
                # 游戏结束状态
                elif game.state in [GAME_WON, GAME_LOST]:
                    if event.key == pygame.K_r:
                        game.reset()
                    elif event.key == pygame.K_q:
                        running = False
        
        # 获取按键状态
        keys = pygame.key.get_pressed()
        
        # 更新游戏
        game.update(keys)
        
        # 绘制游戏
        game.draw(screen)
        
        # 更新显示
        pygame.display.flip()
        
        # 控制帧率
        clock.tick(FPS)
    
    # 退出游戏
    pygame.quit()


if __name__ == "__main__":
    main()
