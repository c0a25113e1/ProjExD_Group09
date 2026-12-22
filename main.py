"""かえりみち 共通基本機能。画像は assets 内の同名ファイルで差し替える。"""
from enum import Enum, auto
from pathlib import Path

import pygame

ASSETS = Path(__file__).resolve().parent / "assets"
WIDTH, HEIGHT = 960, 540
PLAYER_BOTTOM = (WIDTH * 4 // 5, HEIGHT)
SPEED = 240  # 1秒あたりの移動距離（px）
LAST_DAY = 5
SCENES = [
    ("学校前", "01_school.png"),
    ("商店街", "02_shops.png"),
    ("川沿い", "03_river.png"),
    ("高架下", "04_underpass.png"),
    ("自宅", "05_home.png"),
]


class State(Enum):
    TITLE = auto()
    WALK = auto()
    END = auto()


def load_image(filename, height):
    """縦横比を保ち，指定の高さに合わせる。"""
    image = pygame.image.load(str(ASSETS / filename)).convert_alpha()
    width = round(image.get_width() * height / image.get_height())
    return pygame.transform.smoothscale(image, (width, height))


class Game:
    def __init__(self):
        self.title = load_image("title.png", HEIGHT)
        self.ending = load_image("end.png", HEIGHT)
        self.player = load_image("woman.png", 500)
        self.backgrounds = [load_image(file, HEIGHT) for _, file in SCENES]
        self.day = 1
        self.scene = 0
        self.distance = 0.0
        self.change_state(State.TITLE)

    def change_state(self, state):
        self.state = state
        caption = "かえりみち"
        if state == State.WALK:
            caption += f"  |  {self.day}日目  {SCENES[self.scene][0]}"
        pygame.display.set_caption(caption)

    def key_down(self, key):
        if self.state == State.TITLE and key == pygame.K_RETURN:
            self.change_state(State.WALK)
        elif self.state == State.END and key == pygame.K_RETURN:
            self.day = 1
            self.scene = 0
            self.distance = 0.0
            self.change_state(State.TITLE)

    def next_scene(self):
        if self.scene + 1 < len(SCENES):
            self.scene += 1
        elif self.day < LAST_DAY:
            self.day += 1
            self.scene = 0
        else:
            self.change_state(State.END)
            return
        self.distance = 0.0
        self.change_state(State.WALK)

    def update(self, seconds, left_pressed):
        if self.state != State.WALK or not left_pressed or seconds <= 0:
            return
        self.distance += SPEED * seconds
        # 表示できる背景の左端に着いたら、次の場面へ進む。
        scroll_range = max(0, self.backgrounds[self.scene].get_width() - WIDTH)
        if self.distance >= scroll_range:
            self.next_scene()

    def draw(self, screen):
        screen.fill("black")
        if self.state in (State.TITLE, State.END):
            image = self.title if self.state == State.TITLE else self.ending
            screen.blit(image, image.get_rect(center=screen.get_rect().center))
            return

        background = self.backgrounds[self.scene]
        # 右端から開始し、左キーで背景を画面の右へ送る。
        scroll_range = max(0, background.get_width() - WIDTH)
        camera_x = max(0, scroll_range - round(self.distance))
        screen.blit(background, (-camera_x, 0))
        screen.blit(self.player, self.player.get_rect(midbottom=PLAYER_BOTTOM))


def main():
    pygame.init()
    try:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        clock = pygame.time.Clock()
        game = Game()
        while True:
            seconds = min(clock.tick(60) / 1000, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    game.key_down(event.key)
            game.update(seconds, pygame.key.get_pressed()[pygame.K_LEFT])
            game.draw(screen)
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
