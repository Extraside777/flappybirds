import math
import os
import random
import time
import pygame

import settings
from audio import Music, Sounds
from display import Display, enable_dpi_awareness
from edition import AD_BUTTON
from levels import LEVELS, level_for
from sprites import SpriteKit, TRAIL_PALETTE, TRAIL_STYLES

# -- карочє тут путь к файлікам
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
FONT_PATH = os.path.join(ASSETS_DIR, "fonts", "OutlineStyleRegular.ttf")
SPRITES_DIR = os.path.join(ASSETS_DIR, "sprites")   # готовые спрайты (tools/make_sprites.py)
MUSIC_DIR = os.path.join(ASSETS_DIR, "music")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")   # -- тут зберігаються мова, вікно і гучність
SAVE_PATH = os.path.join(BASE_DIR, "save.json")           # -- рекорд і монетки

# -- віконечко: ігрове поле 400x700 завжди по центру, а небо/земля/труби тягнуться на всю ширину вікна
# -- (src/display.py). Координати в грі -- відносно ігрового поля, VIEW_X -- його зсув на полотні
WIDTH, HEIGHT = 400, 700
FPS = 60

GRAVITY = 0.4 # -- гравітація
JUMP_VELOCITY = -8
BIRD_START_X, BIRD_START_Y = 80, 300 # -- позиція пташки
BIRD_SIZE = 30  # ну типу хітбокс пташки по осі x+y
BIRD_MAX_UP = 25        # -- градуси: наскільки пташка задирає дзьоб при стрибку
BIRD_MAX_DOWN = -75     # -- і наскільки опускає при падінні

# -- швидкість труб, висота проходу і відстань між трубами залежать від рівня (src/levels.py)
PIPE_WIDTH = 70
PIPE_GAP_MID_RANGE = (225, 525)   # -- у яких межах по висоті може бути середина проходу
# -- px на кадр польоту між трубами: наскільки прохід може бути вище/нижче за попередній. На 1 рівні це 300 px --
# -- будь-де в межах; на швидких рівнях між трубами мало часу, і без цього інколи виходили непрохідні пари труб
PIPE_SHIFT_PER_FRAME = 3.6

# -- рівні
LEVEL_EASE = 1.5            # -- як швидко світ розганяється до швидкості нового рівня (а не стрибком)
LEVEL_BANNER_TIME = 1.8     # -- сек, скільки висить напис «РІВЕНЬ 2» посеред екрана
LEVEL_BANNER_POP = 0.3      # -- сек, за скільки напис вискакує (росте з пружинкою)
LEVEL_BANNER_Y = 150
LEVEL_HUD = (WIDTH - 14, 30)   # -- поточний рівень у грі: правий край і центр по y (як лічильник монет зліва)
LEVEL_BAR_COLORS = ((86, 180, 50), (160, 225, 100))   # -- смужка до наступного рівня: колір і блік

# -- монетки
COIN_CHANCE_GAP = 0.6       # -- шанс, що в проході труби буде монетка
COIN_CHANCE_BETWEEN = 0.3   # -- шанс монетки між двома трубами
COIN_GAP_JITTER = 35        # -- на скільки px монетка може бути вище/нижче центру проходу
COIN_HITBOX = 24
COIN_PICKUP_TIME = 0.35     # -- сек, анімація підбору
COIN_FPS = 10

# -- бонуси: щит рятує від одного удару, сповільнення на кілька секунд пригальмовує світ,
# -- x2 -- кожна монетка рахується за дві
POWERUP_CHANCE = 0.18       # -- шанс бонусу між двома трубами (тоді монетки там нема)
POWERUP_HITBOX = 30
POWERUP_BOB = 4             # -- px, наскільки бонус гойдається вгору-вниз
BOOST_TIME = {"slow": 5.0, "x2": 10.0}   # -- сек, скільки діють бонуси з таймером
BOOST_COLORS = {"slow": ((176, 112, 255), (220, 190, 255)),    # -- смужка часу: колір і блік
                "x2": ((255, 196, 50), (255, 236, 150))}
SLOW_FACTOR = 0.55          # -- швидкість труб і фону під час сповільнення (1.0 = звичайна)
SLOW_TINT = (70, 30, 150)   # -- екран трохи фіолетовіє, поки діє сповільнення
SLOW_TINT_ALPHA = 45
SHIELD_GRACE = 1.0          # -- сек невразливості після того, як щит лопнув (пташка блимає)
SHIELD_POP_TIME = 0.35      # -- сек, анімація лопання щита
POWERUP_HUD_Y = 72          # -- де під лічильником монет показуються активні бонуси
POWERUP_HUD_STEP = 44       # -- відстань між рядками бонусів з таймером

TRAIL_LIFE = 0.6            # -- сек, скільки живе точка шлейфу (довжина шлейфу)

MENU_SCROLL_SPEED = 60     # -- px/сек, як швидко їде земля в меню (місто і кущі повільніше)
GAME_OVER_ANIM = 0.45      # -- сек, за скільки виїжджає напис GAME OVER і кнопка MENU

PRESS_ACTION_DELAY = 120   # -- показний що відповідає за затемнення (типу анімація)
FADE_SPEED = 12   #  -- тут просто швидкість затемнення

# -- тут просто хітбокси для кліків в меню
PLAY_BTN = pygame.Rect(65, 360, 270, 62)
SHOP_BTN = pygame.Rect(65, 440, 270, 62)
RECORD_BTN = pygame.Rect(65, 520, 270, 62)
SETTINGS_BTN = pygame.Rect(328, 8, 56, 56)

# -- сайз кнопки що зявляється після смерті
MENU_BTN_SIZE = (220, 94)

# -- панелі: рамка зверху тонша, знизу товща (там тінь) -- рядки рахуємо всередині
PANEL_INNER_TOP = 8
PANEL_INNER_BOTTOM = 16

# -- екран після смерті: напис, панель з рахунком, кнопка MENU
GAME_OVER_Y = 190
RESULT_PANEL = pygame.Rect(62, 226, 276, 192)
MENU_BTN_RECT = pygame.Rect(0, 0, *MENU_BTN_SIZE)
MENU_BTN_RECT.midtop = (WIDTH // 2, RESULT_PANEL.bottom + 34)

# -- екран рекордів
RECORDS_TITLE_Y = 70
RECORDS_PANEL = pygame.Rect(40, 112, 320, 326)

# -- магазин: вкладки ПТАШКИ | ШЛЕЙФИ | ТРУБИ | ФОНИ, під ними вікно з картками по 2 в ряд (4 картки -- рівно 2x2);
# -- якщо рядів більше -- гортається коліщатком
SHOP_TITLE_Y = 80
SHOP_TAB_NAMES = ("birds", "trails", "pipes", "backgrounds")
SHOP_TABS_ROW = pygame.Rect(14, 106, 372, 46)     # -- висота панелі не менша за 2 рамки (2 * 22)
SHOP_TAB_GAP = 4
SHOP_PANEL = pygame.Rect(14, 156, 372, 328)
SHOP_COLS = 2
CARD_W, CARD_H, CARD_GAP = 164, 137, 10
CARD_PAD_TOP = 10
SHOP_SCROLL_STEP = 40
NOT_ENOUGH_TIME = 1.6      # -- сек, скільки висить «недостатньо монет»
CARD_PREVIEW = (124, 86)   # -- у яку рамку вписується пташка на картці
TRAIL_PREVIEW = (70, 60)   # -- пташка на картці шлейфу менша -- позаду неї ще шлейф
BG_THUMB = (132, 74)       # -- мініатюра фону на картці (на картці труб -- теж, за трубами)
PIPE_PREVIEW = [(20, 4), (77, 56)]   # -- дві маленькі труби на картці: x від краю мініатюри, середина проходу
PIPE_PREVIEW_GAP = 30
TAB_DIM = 0.78             # -- неактивна вкладка темніша

# -- екран налаштувань: панель з 5 рядками (підпис + перемикач або повзунок)
SETTINGS_TITLE_Y = 56
SETTINGS_PANEL = pygame.Rect(24, 90, 352, 446)
ROW_Y0 = SETTINGS_PANEL.y + 20
ROW_H = 84
ROWS = ["language", "window_size", "menu_music", "game_music", "sounds"]
SELECTORS = {                                 # -- перемикачі зі стрілками < ... >
    "lang": pygame.Rect(52, ROW_Y0 + 0 * ROW_H + 30, 296, 44),
    "window": pygame.Rect(52, ROW_Y0 + 1 * ROW_H + 30, 296, 44),
}
SELECTOR_ARROW = 46   # -- ширина зони стрілки з кожного боку
SLIDERS = {                                   # -- повзунки гучності: доріжка
    "menu_music": pygame.Rect(58, ROW_Y0 + 2 * ROW_H + 46, 214, 16),
    "game_music": pygame.Rect(58, ROW_Y0 + 3 * ROW_H + 46, 214, 16),
    "sfx": pygame.Rect(58, ROW_Y0 + 4 * ROW_H + 46, 214, 16),
}
SLIDER_LABELS = {"menu_music": "menu_music", "game_music": "game_music", "sfx": "sounds"}
SLIDER_GRAB = 14      # -- на скільки px навколо доріжки ще можна схопити повзунок
BACK_BTN_RECT = pygame.Rect(0, 0, *MENU_BTN_SIZE)
BACK_BTN_RECT.midtop = (WIDTH // 2, SETTINGS_PANEL.bottom + 6)
RECORDS_BACK_RECT = pygame.Rect(0, 0, *MENU_BTN_SIZE)
RECORDS_BACK_RECT.midtop = (WIDTH // 2, RECORDS_PANEL.bottom + 14)
SHOP_BACK_RECT = pygame.Rect(0, 0, *MENU_BTN_SIZE)
SHOP_BACK_RECT.midtop = (WIDTH // 2, SHOP_PANEL.bottom + 24)

# -- редактор свого шлейфу (картка «свій» у вкладці шлейфів): зверху живий перегляд, далі
# -- два кольори (клік по квадратику 1 або 2, потім по кольору в палітрі), стиль і товщина
EDIT_TITLE_Y = 56
EDIT_PANEL = pygame.Rect(24, 86, 352, 430)
EDIT_PREVIEW = pygame.Rect(46, 104, 308, 100)
EDIT_BIRD_X = EDIT_PREVIEW.right - 64     # -- де в перегляді летить пташка (центр)
EDIT_BIRD_BOB = 10                        # -- px, наскільки пташка в перегляді літає вгору-вниз
EDIT_LABEL_X = EDIT_PANEL.x + 26
EDIT_SLOTS = [pygame.Rect(232, 222, 44, 28), pygame.Rect(306, 222, 44, 28)]   # -- біля пташки -> хвіст
SLOT_KEYS = ("c1", "c2")
PALETTE_COLS = 8
SWATCH_W, SWATCH_H, SWATCH_GAP = 28, 24, 10
PALETTE_X = WIDTH // 2 - (PALETTE_COLS * SWATCH_W + (PALETTE_COLS - 1) * SWATCH_GAP) // 2
PALETTE_Y = 266
EDIT_STYLE_Y = 332
EDIT_STYLE = pygame.Rect(52, EDIT_STYLE_Y + 30, 296, 44)
EDIT_WIDTH_Y = 416
EDIT_WIDTH = pygame.Rect(58, EDIT_WIDTH_Y + 46, 214, 16)
EDIT_BACK_RECT = pygame.Rect(0, 0, *MENU_BTN_SIZE)
EDIT_BACK_RECT.midtop = (WIDTH // 2, EDIT_PANEL.bottom + 6)

# -- лічильник монет у меню
COINS_CHIP = pygame.Rect(10, 12, 128, 46)

# -- монети за рекламу: кнопка під лічильником монет. AD_LIMIT переглядів поспіль, потім пауза AD_COOLDOWN --
# -- і знову AD_LIMIT (лічильник обнуляється, коли від останнього перегляду минуло AD_COOLDOWN). На ПК реклами
# -- Google нема (AdMob -- лише для телефонів), тому тут кнопка дає монети одразу; на Android -- коли гравець
# -- додивився ролик (android/.../AdMob.java)
AD_REWARD = 5
AD_LIMIT = 5
AD_COOLDOWN = 30 * 60      # -- сек
AD_BTN = pygame.Rect(10, 64, 128, 50)
AD_PIP = 10                # -- під кнопкою -- AD_LIMIT квадратиків: золоті -- скільки переглядів ще можна
AD_PIP_GAP = 10
AD_PIP_COLORS = ((255, 196, 50), (255, 236, 150))   # -- колір і блік (як у монетки)
AD_INFO_Y = AD_BTN.bottom + 14   # -- центр квадратиків або таймера «до наступного перегляду»
AD_NOTE_Y = 328            # -- «повертайся пізніше» -- між заголовком і кнопкою PLAY
AD_NOTE_TIME = 1.6         # -- сек, скільки висить напис
AD_REWARD_TIME = 1.0       # -- сек, скільки злітає «+5» біля кнопки

MUSIC_MAX_VOLUME = 0.5    # -- гучність музики при повзунку на 100% (1.0 = максимум pygame)
SFX_MAX_VOLUME = 0.6

# -- кольори
COLOR_TEXT_SHADOW = (65, 40, 70)
COLOR_TEXT_MAIN = (255, 255, 255)

PRESS_OVERLAY_MAX_ALPHA = 70   # -- наскільки темнішає кнопка при натисканні (0..255)

COLOR_OUTLINE = (45, 16, 40)
COLOR_SLIDER_BACK = (150, 96, 60)
COLOR_SLIDER_FILL = (86, 180, 50)
COLOR_SLIDER_SHINE = (160, 225, 100)
COLOR_KNOB = (255, 236, 200)
COLOR_KNOB_SHADE = (240, 180, 90)
COLOR_ARROW = (70, 175, 50)
COLOR_ARROW_HOVER = (120, 215, 80)
COLOR_CARD_HOVER = (255, 255, 255)

# -- пайгейм, ресурси
enable_dpi_awareness()
pygame.mixer.pre_init(44100, -16, 2, 1024)
pygame.init()

config = settings.load(SETTINGS_PATH)
progress = settings.load(SAVE_PATH, settings.PROGRESS_DEFAULTS)

display = Display(WIDTH, HEIGHT, "Flappy Bird")
config["window"] = display.apply(config["window"])
view = display.view       # -- все полотно (на всю ширину вікна)
screen = display.screen   # -- ігрове поле 400x700 по центру полотна
VIEW_X = display.ox
clock = pygame.time.Clock()

title_font = pygame.font.Font(FONT_PATH, 48)

# -- анімовані спрайти: фон, хмари, заголовок, кнопки (див. src/sprites.py)
kit = SpriteKit(SPRITES_DIR, press_dark=PRESS_OVERLAY_MAX_ALPHA / 255)
scenery = kit.scenery
kit.set_lang(config["lang"])

# -- скін: стара гра могла зберегти пташку, якої вже нема -- тоді класична
if "classic" not in progress["owned"]:
    progress["owned"].insert(0, "classic")
if progress["skin"] not in progress["owned"]:
    progress["skin"] = "classic"
progress["skin"] = kit.set_skin(progress["skin"])
if "none" not in progress["owned_trails"]:
    progress["owned_trails"].insert(0, "none")
if progress["trail"] not in progress["owned_trails"]:
    progress["trail"] = "none"
progress["trail"] = kit.set_trail(progress["trail"])
if "day" not in progress["owned_backgrounds"]:
    progress["owned_backgrounds"].insert(0, "day")
if progress["background"] not in progress["owned_backgrounds"]:
    progress["background"] = "day"
progress["background"] = kit.set_background(progress["background"])
if "classic" not in progress["owned_pipes"]:
    progress["owned_pipes"].insert(0, "classic")
if progress["pipe"] not in progress["owned_pipes"]:
    progress["pipe"] = "classic"
progress["pipe"] = kit.set_pipe(progress["pipe"])
# -- свій шлейф: номери кольорів -- у межах палітри, стиль -- з відомих; редактор міняє цей словник
custom = progress["custom_trail"]
for key in SLOT_KEYS:
    custom[key] %= len(TRAIL_PALETTE)
if custom["style"] not in TRAIL_STYLES:
    custom["style"] = settings.PROGRESS_DEFAULTS["custom_trail"]["style"]
kit.custom_trail.config = custom
GROUND_Y = kit.ground_y   # -- з цієї висоти починається земля, пташка про неї розбивається

music = Music({"menu": os.path.join(MUSIC_DIR, "menu.mp3"),
               "game": os.path.join(MUSIC_DIR, "game.mp3")},
              max_volume=MUSIC_MAX_VOLUME)
music.set_level("menu", config["menu_music"])
music.set_level("game", config["game_music"])

sfx = Sounds({name: os.path.join(SOUNDS_DIR, name + ".wav")
              for name in ("coin", "powerup", "shield_break", "level_up")},
             max_volume=SFX_MAX_VOLUME)
sfx.set_level(config["sfx"])

# -- який спрайт малює яку кнопку меню
MENU_SPRITES = {
    "play": kit.play,
    "shop": kit.shop,
    "record": kit.record,
    "settings": kit.settings,
}

# -- хітбокси кнопок в одному місці
MENU_BUTTONS = {
    "play": PLAY_BTN,
    "shop": SHOP_BTN,
    "record": RECORD_BTN,
    "settings": SETTINGS_BTN,
}

# -- «монети за рекламу» -- не в кожній збірці (src/edition.py)
if AD_BUTTON:
    MENU_SPRITES["ad"] = kit.ad
    MENU_BUTTONS["ad"] = AD_BTN

bird_y = BIRD_START_Y
bird_v = 0

pipes = []          # -- [x, y верху проходу, чи вже пролетіли, висота проходу]
coins = []          # -- [x центру, y центру, фаза анімації, час після підбору або None, скільки дала монет]
score = 0
level = 0           # -- номер рівня (0 -- перший), див. src/levels.py
level_speed = LEVELS[0]["speed"]   # -- поточна швидкість труб: плавно доганяє швидкість рівня
level_time = LEVEL_BANNER_TIME     # -- скільки секунд тому почався рівень (для напису «РІВЕНЬ 2»)
run_coins = 0       # -- монетки, зібрані за цю гру
powerups = []       # -- бонуси на полі: [x центру, y центру, "shield"/"slow", фаза, час після підбору або None]
shield = False      # -- чи є щит
grace = 0.0         # -- скільки ще секунд невразливості після удару щитом
boost = {kind: 0.0 for kind in BOOST_TIME}   # -- скільки ще секунд діє сповільнення / x2
trail_pts = []      # -- точки шлейфу: [x, y, вік, випадкове 0..1]
speed_k = 1.0       # -- поточний множник швидкості світу (плавно йде до SLOW_FACTOR і назад)
pops = []           # -- лопнуті щити: [x, y, час після удару]
new_record = False
run_saved = True    # -- чи вже записали результат цієї гри

start = False
over = False

in_settings = False
in_records = False
in_shop = False
shop_tab = "birds"  # -- вкладка магазину: "birds", "trails" або "backgrounds"
shop_scroll = 0
editing = False     # -- чи відкритий редактор свого шлейфу (він усередині магазину)
edit_slot = 0       # -- який колір зараз міняємо: 0 -- біля пташки, 1 -- хвіст
edit_pts = []       # -- точки шлейфу в перегляді редактора: [x, y, вік, випадкове 0..1]
not_enough = 0.0    # -- таймер напису «недостатньо монет»
ad_note = "ad_limit"   # -- який напис показати після натискання кнопки реклами
ad_note_time = 0.0     # -- і скільки йому ще висіти
ad_reward_t = None     # -- скільки сек тому нарахували монети за рекламу (None -- «+5» не летить)
dragging = None     # -- який повзунок тягнуть мишкою

pressed = None      # -- яку кнопку тримають
press_time = 0

fade = 0
fading = False

t_total = 0.0       # -- загальний час у секундах, від нього рахуються всі анімації
over_time = 0.0     # -- скільки секунд пройшло після смерті


# -- доп функціонал
def add_pipe(x):
    """нова труба (прохід -- як на поточному рівні) + можливо монетки: у проході і між нею та попередньою трубою"""
    lv = LEVELS[level]
    lo, hi = PIPE_GAP_MID_RANGE
    prev = pipes[-1] if pipes else None
    if prev:
        shift = round(PIPE_SHIFT_PER_FRAME * lv["spacing"] / lv["speed"])
        prev_mid = prev[1] + prev[3] // 2
        lo, hi = max(lo, prev_mid - shift), min(hi, prev_mid + shift)
    gap_mid = random.randint(lo, hi)
    pipes.append([x, gap_mid - lv["gap"] // 2, False, lv["gap"]])

    if random.random() < COIN_CHANCE_GAP:
        cy = gap_mid + random.randint(-COIN_GAP_JITTER, COIN_GAP_JITTER)
        coins.append([x + PIPE_WIDTH / 2, cy, random.random() * 8, None, 1])

    if not prev:
        return
    mid_x = (prev[0] + x) / 2 + PIPE_WIDTH / 2
    mid_y = (prev[1] + prev[3] / 2 + gap_mid) / 2 + random.randint(-30, 30)
    kinds = free_powerups()
    if kinds and random.random() < POWERUP_CHANCE:
        powerups.append([mid_x, mid_y, random.choice(kinds), random.random() * 6, None])
    elif random.random() < COIN_CHANCE_BETWEEN:
        coins.append([mid_x, mid_y, random.random() * 8, None, 1])


def free_powerups():
    """які бонуси можна поставити: не той, що вже діє, і не той, що вже чекає на полі"""
    waiting = {p[2] for p in powerups if p[4] is None}
    kinds = []
    if not shield and "shield" not in waiting:
        kinds.append("shield")
    kinds += [kind for kind, left in boost.items() if left <= 0 and kind not in waiting]
    return kinds


def powerup_y(p):
    """бонус гойдається вгору-вниз (і хітбокс разом з ним)"""
    return p[1] + math.sin(t_total * 3 + p[3]) * POWERUP_BOB


def fill_pipes():
    """
    додаємо труби, поки не заповнимо все видиме полотно праворуч (на широкому екрані їх більше).
    Відстань між трубами -- як на поточному рівні (ті, що вже є, не зсуваються)
    """
    right = WIDTH + VIEW_X
    while not pipes or pipes[-1][0] <= right:
        add_pipe(pipes[-1][0] + LEVELS[level]["spacing"] if pipes else WIDTH)


def new_pipes():
    """генерація труб"""
    pipes.clear()
    coins.clear()
    powerups.clear()
    fill_pipes()


def draw_text(text, font, x, y):
    """текст + тінь та місце розташування"""
    shadow = font.render(text, True, COLOR_TEXT_SHADOW)
    main = font.render(text, True, COLOR_TEXT_MAIN)

    screen.blit(shadow, (x - shadow.get_width() // 2 + 2, y - shadow.get_height() // 2 + 3))
    screen.blit(main, (x - main.get_width() // 2, y - main.get_height() // 2))


def blit_center(img, x, y):
    screen.blit(img, img.get_rect(center=(int(x), int(y))))


def draw_bird(x, y, v):
    """спрайт пташки по центру хітбокса, нахил залежить від швидкості"""
    angle = max(BIRD_MAX_DOWN, min(BIRD_MAX_UP, -v * 4))
    cx, cy = x + BIRD_SIZE / 2, y + BIRD_SIZE / 2
    # -- після удару щитом пташка блимає, поки невразлива
    if not (grace > 0 and not over and int(grace * 12) % 2):
        kit.bird.draw(screen, cx, cy, angle)
    if shield:
        blit_center(kit.aura.frame(), cx, cy)
    # -- лопнутий щит: бульбашка роздувається і зникає
    for px, py, t in pops:
        k = t / SHIELD_POP_TIME
        img = kit.aura.frames[0]
        img = pygame.transform.scale(img, (int(img.get_width() * (1 + 0.6 * k)),
                                           int(img.get_height() * (1 + 0.6 * k))))
        img.set_alpha(int(255 * (1 - k)))
        blit_center(img, px, py)


def draw_powerups():
    """бонуси на полі (на всьому полотні, як монетки); підібраний -- летить вгору і зникає"""
    for p in powerups:
        x, taken = p[0] + VIEW_X, p[4]
        img = kit.powerups[p[2]].frame()
        if taken is None:
            view.blit(img, img.get_rect(center=(int(x), int(powerup_y(p)))))
        else:
            k = taken / COIN_PICKUP_TIME
            img = pygame.transform.scale(img, (int(img.get_width() * (1 + 0.5 * k)),
                                               int(img.get_height() * (1 + 0.5 * k))))
            img.set_alpha(int(255 * (1 - k)))
            view.blit(img, img.get_rect(center=(int(x), int(p[1] - 34 * k))))


def draw_powerup_hud():
    """активні бонуси під лічильником монет, кожен у своєму рядку: щит -- іконка,
    сповільнення і x2 -- іконка і смужка часу (за 1.5 сек до кінця смужка блимає)"""
    x, y = 10, POWERUP_HUD_Y
    if shield:
        img = kit.powerups["shield"].frames[0]
        screen.blit(img, (x, y - img.get_height() // 2))
        y += POWERUP_HUD_STEP
    for kind, left in boost.items():
        if left <= 0:
            continue
        img = kit.powerups[kind].frame()
        screen.blit(img, (x, y - img.get_height() // 2))
        if not (left < 1.5 and int(left * 8) % 2):
            draw_timer_bar(pygame.Rect(x + img.get_width() + 6, y - 5, 60, 10), left / BOOST_TIME[kind],
                           *BOOST_COLORS[kind])
        y += POWERUP_HUD_STEP


def level_up():
    """рахунок дійшов до наступного рівня: нові труби вже як на ньому, світ поступово розганяється"""
    global level, level_time
    level = level_for(score)
    level_time = 0.0
    sfx.play("level_up")


def draw_level_hud():
    """поточний рівень праворуч угорі, під ним -- смужка, скільки лишилось до наступного"""
    right, y = LEVEL_HUD
    label = kit.text("level")
    num = str(level + 1)
    w = label.get_width() + 6 + kit.number_width(num)
    screen.blit(label, (right - w, y - label.get_height() // 2))
    kit.draw_number(screen, num, right, y, align="right")
    if level + 1 < len(LEVELS):
        lo, hi = LEVELS[level]["score"], LEVELS[level + 1]["score"]
        draw_timer_bar(pygame.Rect(right - w + 3, y + 22, w - 6, 8), (score - lo) / (hi - lo), *LEVEL_BAR_COLORS)


_banner_cache = {}


def level_banner(n):
    """картинка «РІВЕНЬ n»: золотий напис і золоті цифри (однакової висоти -- стоять в один рядок)"""
    key = (kit.lang, n)
    if key not in _banner_cache:
        label, num = kit.text("level_title"), number_image(str(n), "title")
        gap = 14
        img = pygame.Surface((label.get_width() + gap + num.get_width(), max(label.get_height(), num.get_height())),
                             pygame.SRCALPHA)
        img.blit(label, (0, (img.get_height() - label.get_height()) // 2))
        img.blit(num, (label.get_width() + gap, (img.get_height() - num.get_height()) // 2))
        _banner_cache[key] = img
    return _banner_cache[key]


def draw_level_banner():
    """на початку рівня посеред екрана вискакує «РІВЕНЬ 2» (росте з пружинкою), трохи висить і тане"""
    if level_time >= LEVEL_BANNER_TIME:
        return
    img = level_banner(level + 1)
    k = min(1.0, level_time / LEVEL_BANNER_POP)
    s = 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2      # -- ease-out-back: трохи більше за 1, потім 1
    if k < 1:
        img = pygame.transform.smoothscale(img, (max(1, int(img.get_width() * s)), max(1, int(img.get_height() * s))))
    alpha = min(1.0, (LEVEL_BANNER_TIME - level_time) / 0.4)
    if alpha < 1:
        img = img.copy()
        img.set_alpha(int(255 * alpha))
    blit_center(img, WIDTH // 2, LEVEL_BANNER_Y)


def draw_timer_bar(bar, value, color, shine):
    fill_w = int(bar.width * value)
    pygame.draw.rect(screen, COLOR_OUTLINE, bar.inflate(6, 6), border_radius=6)
    pygame.draw.rect(screen, COLOR_SLIDER_BACK, bar, border_radius=4)
    if fill_w > 0:
        pygame.draw.rect(screen, color, (bar.x, bar.y, fill_w, bar.height), border_radius=4)
        pygame.draw.rect(screen, shine, (bar.x + 2, bar.y + 2, max(0, fill_w - 4), 2))


_tint = None


def draw_slow_tint():
    """поки діє сповільнення, все трохи фіолетовіє (плавно з'являється і зникає разом зі швидкістю)"""
    global _tint
    k = (1 - speed_k) / (1 - SLOW_FACTOR)
    if k < 0.02:
        return
    if _tint is None or _tint.get_size() != view.get_size():
        _tint = pygame.Surface(view.get_size())
        _tint.fill(SLOW_TINT)
    _tint.set_alpha(int(SLOW_TINT_ALPHA * min(1.0, k)))
    view.blit(_tint, (0, 0))


def take_powerup(kind):
    global shield
    if kind == "shield":
        shield = True
    else:
        boost[kind] = BOOST_TIME[kind]
    sfx.play("powerup")


def hit():
    """удар об трубу / землю / стелю: щит лопає і дає секунду невразливості, без щита -- кінець гри"""
    global over, shield, grace
    if grace > 0:
        return
    if shield:
        shield = False
        grace = SHIELD_GRACE
        pops.append([BIRD_START_X + BIRD_SIZE / 2, bird_y + BIRD_SIZE / 2, 0.0])
        sfx.play("shield_break")
    else:
        over = True


def draw_coins():
    """монетки малюються на всьому полотні (як і труби)"""
    frames = kit.coin.frames
    for x, y, phase, taken, value in coins:
        img = frames[int(t_total * COIN_FPS + phase) % len(frames)]
        x += VIEW_X
        if taken is None:
            view.blit(img, img.get_rect(center=(int(x), int(y))))
        else:
            # -- підібрана: летить вгору, трохи росте і зникає
            k = taken / COIN_PICKUP_TIME
            s = 1 + 0.5 * k
            img = pygame.transform.scale(img, (int(img.get_width() * s), int(img.get_height() * s)))
            img.set_alpha(int(255 * (1 - k)))
            view.blit(img, img.get_rect(center=(int(x), int(y - 34 * k))))
            if value > 1:               # -- з x2 над монеткою вилітає «+2»
                plus = number_image(f"+{value}")
                plus.set_alpha(int(255 * (1 - k * k)))
                view.blit(plus, plus.get_rect(center=(int(x), int(y - 22 - 40 * k))))


_number_cache = {}


def number_image(text, style="light"):
    """число зі спрайтів-цифр як окрема картинка (щоб можна було зробити напівпрозорим)"""
    if (text, style) not in _number_cache:
        h = max(img.get_height() for img in kit.digits[style].values())
        img = pygame.Surface((kit.number_width(text, style), h), pygame.SRCALPHA)
        kit.draw_number(img, text, 0, h // 2, style=style, align="left")
        _number_cache[(text, style)] = img
    return _number_cache[(text, style)].copy()


def counter_width(icon, value):
    return icon.get_width() + 6 + kit.number_width(str(value))


def draw_counter(icon, value, x, y):
    """іконка + число (світлі цифри), x -- лівий край, y -- центр"""
    blit_center(icon, x + icon.get_width() // 2, y)
    kit.draw_number(screen, str(value), x + icon.get_width() + 6, y, align="left")


def draw_row(panel, y, key, value, icon=None):
    """рядок панелі: підпис зліва, значення (і іконка) справа, все по центру y"""
    label = kit.text(key)
    screen.blit(label, (panel.x + 26, y - label.get_height() // 2))
    value = str(value)
    if icon is None:
        kit.draw_number(screen, value, panel.right - 26, y, align="right")
    else:
        draw_counter(icon, value, panel.right - 26 - counter_width(icon, value), y)


def panel_rows(panel, n):
    """y центрів n рядків, рівномірно всередині панелі"""
    top = panel.y + PANEL_INNER_TOP
    h = panel.height - PANEL_INNER_TOP - PANEL_INNER_BOTTOM
    return [round(top + h * (i + 0.5) / n) for i in range(n)]


def finish_run():
    """смерть: оновлюємо рекорд і зберігаємо прогрес"""
    global new_record, run_saved

    if run_saved:
        return
    new_record = score > progress["best"]
    if new_record:
        progress["best"] = score
    progress["games"] += 1
    settings.save(SAVE_PATH, progress)
    run_saved = True


# -- налаштування
def slider_value(rect, mouse_x):
    return max(0.0, min(1.0, (mouse_x - rect.x) / rect.width))


def drag_slider(name, mouse_x):
    """повзунок, який тягнуть: гучність у налаштуваннях або товщина свого шлейфу в редакторі"""
    if name == "trail_width":
        kit.custom_trail.config["width"] = round(slider_value(EDIT_WIDTH, mouse_x), 2)
    else:
        set_slider(name, slider_value(SLIDERS[name], mouse_x))


def set_slider(name, value):
    config[name] = round(value, 2)
    if name == "sfx":
        sfx.set_level(config[name])
    else:
        music.set_level(name.split("_")[0], config[name])


def selector_options(name):
    return list(kit.LANGS) if name == "lang" else display.options()


def selector_current(name):
    return config["lang"] if name == "lang" else display.mode


def selector_step(name, step):
    """перемикає вибір вперед/назад по колу"""
    options = selector_options(name)
    cur = selector_current(name)
    i = options.index(cur) if cur in options else 0
    value = options[(i + step) % len(options)]
    if name == "lang":
        config["lang"] = value
        kit.set_lang(value)
    else:
        config["window"] = display.apply(value)
    settings.save(SETTINGS_PATH, config)


def draw_slider(name):
    draw_slider_bar(SLIDERS[name], config[name], SETTINGS_PANEL.right - 44)


def draw_slider_bar(rect, value, number_x):
    """доріжка повзунка з ручкою; праворуч (по центру number_x) -- відсотки"""
    fill_w = int(rect.width * value)

    pygame.draw.rect(screen, COLOR_OUTLINE, rect.inflate(6, 6), border_radius=6)
    pygame.draw.rect(screen, COLOR_SLIDER_BACK, rect, border_radius=4)
    if fill_w > 0:
        pygame.draw.rect(screen, COLOR_SLIDER_FILL, (rect.x, rect.y, fill_w, rect.height), border_radius=4)
        pygame.draw.rect(screen, COLOR_SLIDER_SHINE, (rect.x + 3, rect.y + 3, max(0, fill_w - 6), 3))

    # -- ручка
    knob = pygame.Rect(0, 0, 22, 30)
    knob.center = (rect.x + fill_w, rect.centery)
    pygame.draw.rect(screen, COLOR_OUTLINE, knob.inflate(6, 6), border_radius=7)
    pygame.draw.rect(screen, COLOR_KNOB_SHADE, knob, border_radius=5)
    pygame.draw.rect(screen, COLOR_KNOB, (knob.x, knob.y, knob.width, knob.height - 6), border_radius=5)

    kit.draw_number(screen, f"{round(value * 100)}%", number_x, rect.centery, style="dark")


def draw_arrow(cx, cy, direction, hover):
    """зелений трикутник-стрілка з контуром (як іконка PLAY)"""
    w, h = 12, 14
    pts = [(cx - w * direction, cy - h), (cx + w * direction, cy), (cx - w * direction, cy + h)]
    pygame.draw.polygon(screen, COLOR_OUTLINE, pts)
    inner = [(cx - (w - 4) * direction, cy - h + 6), (cx + (w - 5) * direction, cy),
             (cx - (w - 4) * direction, cy + h - 6)]
    pygame.draw.polygon(screen, COLOR_ARROW_HOVER if hover else COLOR_ARROW, inner)


def selector_label(name, value):
    """картинка з назвою поточного варіанту перемикача"""
    if name == "lang":
        return kit.lang_names[value]
    if value in ("auto", "fullscreen"):
        return kit.text(value)
    return None     # -- розмір вікна малюється цифрами


def draw_selector(name, mouse_pos):
    rect = SELECTORS[name]
    value = selector_current(name)
    label = selector_label(name, value)
    draw_selector_box(rect, label, mouse_pos)
    if label is None:
        w, h = display.size_for(value)
        kit.draw_number(screen, f"{w}×{h}", rect.centerx, rect.centery - 1)


def draw_selector_box(rect, label, mouse_pos):
    """панель перемикача зі стрілками < ... >, посередині -- картинка label (або нічого)"""
    screen.blit(kit.panel.render(rect.width, rect.height), rect)
    if label is not None:
        blit_center(label, rect.centerx, rect.centery - 1)
    left = pygame.Rect(rect.x, rect.y, SELECTOR_ARROW, rect.height)
    right = pygame.Rect(rect.right - SELECTOR_ARROW, rect.y, SELECTOR_ARROW, rect.height)
    draw_arrow(left.centerx + 2, rect.centery - 1, -1, left.collidepoint(mouse_pos))
    draw_arrow(right.centerx - 2, rect.centery - 1, 1, right.collidepoint(mouse_pos))


def draw_settings(mouse_pos):
    blit_center(kit.text("settings"), WIDTH // 2, SETTINGS_TITLE_Y)
    screen.blit(kit.panel.render(SETTINGS_PANEL.width, SETTINGS_PANEL.height), SETTINGS_PANEL)

    for i, key in enumerate(ROWS):
        screen.blit(kit.text(key), (SETTINGS_PANEL.x + 26, ROW_Y0 + i * ROW_H))

    for name in SELECTORS:
        draw_selector(name, mouse_pos)
    for name in SLIDERS:
        draw_slider(name)


def settings_click(x, y):
    global dragging, pressed, press_time

    for name, rect in SELECTORS.items():
        if rect.collidepoint(x, y):
            selector_step(name, -1 if x < rect.x + SELECTOR_ARROW else 1)
            return
    for name, rect in SLIDERS.items():
        if rect.inflate(SLIDER_GRAB * 2, SLIDER_GRAB * 2).collidepoint(x, y):
            dragging = name
            drag_slider(name, x)
            return
    if BACK_BTN_RECT.collidepoint(x, y):
        pressed, press_time = "back", 0


# -- екрани
def draw_menu_counters():
    """монетки зліва вгорі (стануть валютою магазину)"""
    screen.blit(kit.panel.render(COINS_CHIP.width, COINS_CHIP.height), COINS_CHIP)
    draw_counter(kit.coin_icon, progress["coins"], COINS_CHIP.x + 12, COINS_CHIP.centery - 3)


# -- монети за рекламу
def ad_views(now):
    """
    перегляди поточної серії: серія скінчилась, коли від останнього перегляду минуло AD_COOLDOWN.
    Якщо годинник перевели назад, перегляд з «майбутнього» рахується, ніби був щойно
    """
    views = [min(t, now) for t in progress["ad_views"]]
    return views if views and now - max(views) < AD_COOLDOWN else []


def ads_left():
    """скільки ще переглядів можна зараз і через скільки сек закінчиться пауза (коли не можна жодного)"""
    now = time.time()
    views = ad_views(int(now))
    return max(0, AD_LIMIT - len(views)), (max(views) + AD_COOLDOWN - now if views else 0.0)


def watch_ad():
    """кнопка «монети за рекламу»: ліміт вичерпано -- «повертайся пізніше», інакше -- монети (на ПК одразу)"""
    global ad_note, ad_note_time
    if ads_left()[0] == 0:
        ad_note, ad_note_time = "ad_limit", AD_NOTE_TIME
        return
    ad_reward()


def ad_reward():
    """рекламу додивились: монети, перегляд записуємо (для ліміту) і одразу зберігаємо"""
    global ad_reward_t, ad_note_time
    now = int(time.time())
    progress["ad_views"] = ad_views(now) + [now]
    progress["coins"] += AD_REWARD
    settings.save(SAVE_PATH, progress)
    sfx.play("coin")
    ad_reward_t = 0.0
    ad_note_time = 0.0


def clock_text(sec):
    """29:59 -- скільки хвилин і секунд лишилось (від години -- 1:05:09)"""
    sec = max(0, math.ceil(sec))
    if sec < 3600:
        return f"{sec // 60:02d}:{sec % 60:02d}"
    return f"{sec // 3600}:{sec // 60 % 60:02d}:{sec % 60:02d}"


def draw_ad_info(left, wait):
    """
    під кнопкою реклами: золоті квадратики -- скільки переглядів ще можна (сірі -- вже використані),
    а коли не лишилось жодного -- таймер до наступного. Над кнопкою злітає «+5», коли монети нараховано
    """
    if left:
        w = AD_LIMIT * AD_PIP + (AD_LIMIT - 1) * AD_PIP_GAP
        for i in range(AD_LIMIT):
            pip = pygame.Rect(AD_BTN.centerx - w // 2 + i * (AD_PIP + AD_PIP_GAP), AD_INFO_Y - AD_PIP // 2,
                              AD_PIP, AD_PIP)
            pygame.draw.rect(screen, COLOR_OUTLINE, pip.inflate(6, 6), border_radius=5)
            if i < left:
                pygame.draw.rect(screen, AD_PIP_COLORS[0], pip, border_radius=3)
                pygame.draw.rect(screen, AD_PIP_COLORS[1], (pip.x + 2, pip.y + 2, pip.width - 4, 2))
            else:
                pygame.draw.rect(screen, COLOR_SLIDER_BACK, pip, border_radius=3)
    else:
        kit.draw_number(screen, clock_text(wait), AD_BTN.centerx, AD_INFO_Y + 2)

    if ad_reward_t is not None:
        k = ad_reward_t / AD_REWARD_TIME
        plus = number_image(f"+{AD_REWARD}")
        plus.set_alpha(int(255 * (1 - k * k)))
        blit_center(plus, AD_BTN.right + 26, AD_BTN.centery - 6 - 36 * k)

    if ad_note_time > 0 and int((AD_NOTE_TIME - ad_note_time) * 6) % 2 == 0:
        blit_center(kit.text(ad_note), WIDTH // 2, AD_NOTE_Y)


def draw_result(slide):
    """панель після смерті: рахунок, рекорд, монетки за гру"""
    panel = RESULT_PANEL.move(0, slide)
    screen.blit(kit.panel.render(panel.width, panel.height), panel)

    y_score, y_level, y_best, y_coins = panel_rows(panel, 4)
    draw_row(panel, y_score, "score", score)
    draw_row(panel, y_level, "level", level + 1)
    draw_row(panel, y_best, "best", progress["best"])
    draw_row(panel, y_coins, "coins", f"+{run_coins}", icon=kit.coin_icon)

    if new_record:
        bob = round(math.sin(t_total * 6) * 3)
        blit_center(kit.text("new_record"), WIDTH // 2, panel.bottom + 16 + bob)


def draw_records():
    """екран рекордів: кубок, найкращий рахунок великими цифрами, скільки ігор і монет"""
    blit_center(kit.text("records"), WIDTH // 2, RECORDS_TITLE_Y)
    panel = RECORDS_PANEL
    screen.blit(kit.panel.render(panel.width, panel.height), panel)

    trophy = kit.trophy_big
    bob = round(math.sin(t_total * 2.4) * 3)
    blit_center(trophy, WIDTH // 2, panel.y + 26 + trophy.get_height() // 2 + bob)
    kit.draw_number(screen, str(progress["best"]), WIDTH // 2, panel.y + 150, style="big", gap=3)

    rows = pygame.Rect(panel.x, panel.y + 190, panel.width, panel.height - 190)
    y_games, y_coins = panel_rows(rows, 2)
    pygame.draw.line(screen, COLOR_KNOB_SHADE, (panel.x + 24, rows.y), (panel.right - 24, rows.y), 2)
    draw_row(panel, y_games, "games", progress["games"])
    draw_row(panel, y_coins, "coins", progress["coins"], icon=kit.coin_icon)


# -- магазин: на кожній вкладці -- що продається, де в збереженні обране і куплене
SHOP = {
    "birds": {"items": kit.skins, "pick": "skin", "owned": "owned", "set": kit.set_skin},
    "trails": {"items": kit.trails, "pick": "trail", "owned": "owned_trails", "set": kit.set_trail},
    "pipes": {"items": kit.pipes, "pick": "pipe", "owned": "owned_pipes", "set": kit.set_pipe},
    "backgrounds": {"items": kit.backgrounds, "pick": "background", "owned": "owned_backgrounds",
                    "set": kit.set_background},
}


def shop_tabs():
    """
    прямокутники вкладок в один ряд: написи різної довжини (і на кожній мові свої),
    тому кожна вкладка ширша за свій напис на однаковий запас
    """
    widths = [kit.text("tab_" + name).get_width() for name in SHOP_TAB_NAMES]
    pad = (SHOP_TABS_ROW.width - SHOP_TAB_GAP * (len(widths) - 1) - sum(widths)) / len(widths)
    rects, x = {}, SHOP_TABS_ROW.x
    for name, w in zip(SHOP_TAB_NAMES, widths):
        rects[name] = pygame.Rect(round(x), SHOP_TABS_ROW.y, round(x + w + pad) - round(x), SHOP_TABS_ROW.height)
        x += w + pad + SHOP_TAB_GAP
    return rects


def shop_cards():
    """(товар, прямокутник картки) поточної вкладки з урахуванням прокрутки"""
    x0 = SHOP_PANEL.x + (SHOP_PANEL.width - SHOP_COLS * CARD_W - (SHOP_COLS - 1) * CARD_GAP) // 2
    y0 = SHOP_PANEL.y + CARD_PAD_TOP - shop_scroll
    for i, item in enumerate(SHOP[shop_tab]["items"]):
        row, col = divmod(i, SHOP_COLS)
        yield item, pygame.Rect(x0 + col * (CARD_W + CARD_GAP), y0 + row * (CARD_H + CARD_GAP), CARD_W, CARD_H)


def shop_view():
    """видима частина вікна магазину (все, що нижче/вище -- обрізається)"""
    return pygame.Rect(SHOP_PANEL.x, SHOP_PANEL.y + PANEL_INNER_TOP,
                       SHOP_PANEL.width, SHOP_PANEL.height - PANEL_INNER_TOP - PANEL_INNER_BOTTOM)


def shop_max_scroll():
    rows = (len(SHOP[shop_tab]["items"]) + SHOP_COLS - 1) // SHOP_COLS
    content = CARD_PAD_TOP * 2 + rows * CARD_H + (rows - 1) * CARD_GAP
    return max(0, content - shop_view().height)


def shop_click(x, y):
    """
    клік по вкладці -- перемикаємо; по картці -- купити (якщо вистачає монет) або обрати.
    Свій шлейф: щойно купили або клікнули по вже обраному -- відкривається редактор
    """
    global not_enough, shop_tab, shop_scroll

    for name, rect in shop_tabs().items():
        if rect.collidepoint(x, y):
            shop_tab, shop_scroll, not_enough = name, 0, 0.0
            return
    if not shop_view().collidepoint(x, y):
        return
    tab = SHOP[shop_tab]
    owned = progress[tab["owned"]]
    for item, rect in shop_cards():
        if not rect.collidepoint(x, y):
            continue
        edit = item is kit.custom_trail and progress[tab["pick"]] == item.id
        if item.id not in owned:
            if progress["coins"] < item.price:
                not_enough = NOT_ENOUGH_TIME
                return
            progress["coins"] -= item.price
            owned.append(item.id)
            sfx.play("coin")
            edit = item is kit.custom_trail
        progress[tab["pick"]] = tab["set"](item.id)
        settings.save(SAVE_PATH, progress)
        if edit:
            open_editor()
        return


_preview_cache = {}


def card_preview(bird, i, frame_box=CARD_PREVIEW):
    """
    кадр пташки, збільшений під рамку frame_box. Порожні краї кадрів (запас під крила) обрізаємо --
    одна рамка на всі кадри, щоб пташка не смикалась. Піксель-арт збільшуємо так, щоб кожен
    художній піксель став цілим числом пікселів -- тоді картинка не розмивається.
    """
    key = (bird.id, i, frame_box)
    if key not in _preview_cache:
        box = bird.anim.frames[0].get_bounding_rect().unionall(
            [f.get_bounding_rect() for f in bird.anim.frames])
        img = bird.anim.frames[i].subsurface(box)
        k = min(frame_box[0] / img.get_width(), frame_box[1] / img.get_height())
        if bird.art_px and k >= 1:
            k = max(1, math.floor(k * bird.art_px)) / bird.art_px
        elif k >= 2:
            k = int(k)
        size = (round(img.get_width() * k), round(img.get_height() * k))
        crisp = bird.art_px or k == int(k)
        _preview_cache[key] = (pygame.transform.scale if crisp else pygame.transform.smoothscale)(img, size)
    return _preview_cache[key]


def draw_trail_preview(trail, rect):
    """картка шлейфу: обрана пташка гойдається, а за нею тягнеться шлейф (там, де вона щойно була)"""
    bird = kit.bird
    img = card_preview(bird, int(t_total * bird.anim.fps) % len(bird.anim.frames), TRAIL_PREVIEW)
    bx = rect.right - 14 - img.get_width() // 2

    def wave_y(t):
        return rect.y + 50 + math.sin(t * 3) * 8

    n, length = 24, bx - rect.x - 2
    pts = [(bx - 6 - length * j / n, wave_y(t_total - 0.8 * j / n), j / n, (j * 0.618) % 1)
           for j in range(n + 1)]
    screen.set_clip(rect.inflate(-6, -6).clip(shop_view()))
    trail.draw(screen, pts, t_total)
    screen.set_clip(shop_view())
    blit_center(img, bx, wave_y(t_total))


def draw_pipe_preview(pipe, rect):
    """
    картка труб: мініатюра обраного фону, на ній дві маленькі труби, як у грі --
    одна росте з землі, друга звисає з неба (другі половинки пар -- за краями мініатюри)
    """
    img = scenery.thumbnail(progress["background"], BG_THUMB)
    box = img.get_rect(center=(rect.centerx, rect.y + 48))
    pygame.draw.rect(screen, COLOR_OUTLINE, box.inflate(6, 6), border_radius=5)
    screen.blit(img, box)
    ground = box.y + round((GROUND_Y - scenery.THUMB_TOP) * box.height / scenery.THUMB_H)
    screen.set_clip(pygame.Rect(box.x, box.y, box.width, ground - box.y).clip(shop_view()))
    mini = pipe.mini
    for x, mid in PIPE_PREVIEW:
        mini.draw(screen, box.x + x, mini.cap_w, box.y + mid - PIPE_PREVIEW_GAP // 2, PIPE_PREVIEW_GAP, ground,
                  top=box.y)
    screen.set_clip(shop_view())


def draw_card(item, rect, mouse_pos):
    tab = SHOP[shop_tab]
    selected = item.id == progress[tab["pick"]]
    owned = item.id in progress[tab["owned"]]

    screen.blit(kit.panel.render(rect.width, rect.height), rect)
    if selected:
        pygame.draw.rect(screen, COLOR_ARROW, rect.inflate(-4, -6).move(0, -2), 3, border_radius=8)
    elif rect.collidepoint(mouse_pos) and shop_view().collidepoint(mouse_pos):
        pygame.draw.rect(screen, COLOR_CARD_HOVER, rect.inflate(-4, -6).move(0, -2), 2, border_radius=8)

    if shop_tab == "birds":
        # -- пташка махає крилами (кожна зі своєю швидкістю кадрів)
        i = int(t_total * item.anim.fps) % len(item.anim.frames)
        blit_center(card_preview(item, i), rect.centerx, rect.y + 50)
    elif shop_tab == "trails":
        draw_trail_preview(item, rect)
    elif shop_tab == "pipes":
        draw_pipe_preview(item, rect)
    else:
        img = scenery.thumbnail(item.id, BG_THUMB)
        box = img.get_rect(center=(rect.centerx, rect.y + 48))
        pygame.draw.rect(screen, COLOR_OUTLINE, box.inflate(6, 6), border_radius=5)
        screen.blit(img, box)

    y = rect.bottom - 34
    if selected:
        # -- обраний свій шлейф можна змінити (клік по картці відкриває редактор)
        blit_center(kit.text("edit" if item is kit.custom_trail else "selected"), rect.centerx, y)
    elif owned:
        blit_center(kit.text("select"), rect.centerx, y)
    else:
        price = str(item.price)
        w = counter_width(kit.coin_icon, price)
        draw_counter(kit.coin_icon, price, rect.centerx - w // 2, y)


def draw_tabs(mouse_pos):
    """вкладки ПТАШКИ | ШЛЕЙФИ | ТРУБИ | ФОНИ: активна -- з зеленою рамкою, інші -- трохи темніші"""
    for name, rect in shop_tabs().items():
        img = kit.panel.render(rect.width, rect.height)
        active = name == shop_tab
        if not active:
            img = img.copy()
            m = int(255 * TAB_DIM)
            img.fill((m, m, m), special_flags=pygame.BLEND_RGB_MULT)
        screen.blit(img, rect)
        frame = rect.inflate(-4, -6).move(0, -2)
        if active:
            pygame.draw.rect(screen, COLOR_ARROW, frame, 3, border_radius=8)
        elif rect.collidepoint(mouse_pos):
            pygame.draw.rect(screen, COLOR_CARD_HOVER, frame, 2, border_radius=8)
        blit_center(kit.text("tab_" + name), rect.centerx, rect.centery - 3)


def draw_shop(mouse_pos):
    blit_center(kit.text("shop_title"), WIDTH // 2, SHOP_TITLE_Y)
    draw_tabs(mouse_pos)
    screen.blit(kit.panel.render(SHOP_PANEL.width, SHOP_PANEL.height), SHOP_PANEL)

    screen.set_clip(shop_view())
    for item, rect in shop_cards():
        draw_card(item, rect, mouse_pos)
    screen.set_clip(None)

    # -- смужка прокрутки, якщо карток більше, ніж влазить
    top = shop_max_scroll()
    if top > 0:
        view_rect = shop_view()
        h = max(30, view_rect.height * view_rect.height // (view_rect.height + top))
        y = view_rect.y + (view_rect.height - h) * shop_scroll // top
        pygame.draw.rect(screen, COLOR_KNOB_SHADE, (SHOP_PANEL.right - 12, y, 5, h), border_radius=3)

    if not_enough > 0 and int((NOT_ENOUGH_TIME - not_enough) * 6) % 2 == 0:
        blit_center(kit.text("not_enough"), WIDTH // 2, SHOP_PANEL.bottom + 10)


# -- редактор свого шлейфу
def open_editor():
    global editing, edit_slot, not_enough
    editing, edit_slot, not_enough = True, 0, 0.0
    edit_pts.clear()


def close_editor():
    """назад у магазин; вибір уже діє (редактор міняє налаштування шлейфу на льоту) -- лишається зберегти"""
    global editing, dragging
    editing, dragging = False, None
    settings.save(SAVE_PATH, progress)


def palette_rects():
    """(номер кольору, квадратик) палітри: 2 ряди по PALETTE_COLS"""
    for i in range(len(TRAIL_PALETTE)):
        row, col = divmod(i, PALETTE_COLS)
        yield i, pygame.Rect(PALETTE_X + col * (SWATCH_W + SWATCH_GAP), PALETTE_Y + row * (SWATCH_H + SWATCH_GAP),
                             SWATCH_W, SWATCH_H)


def edit_bird_y(t):
    """
    у перегляді пташка плавно літає вгору-вниз. Це y центру тіла -- у великих пташок він не посередині
    картинки (крила вгорі), тому зсуваємо так, щоб уся картинка була по центру віконця
    """
    bird = kit.bird
    return EDIT_PREVIEW.centery + (bird.ay - bird.h / 2) + math.sin(t * 3) * EDIT_BIRD_BOB


def update_edit_preview():
    """точки шлейфу в перегляді: як у грі -- їдуть разом зі світом і згасають"""
    for p in edit_pts:
        p[0] -= LEVELS[0]["speed"]
        p[2] += dts
    edit_pts[:] = [p for p in edit_pts if p[2] < TRAIL_LIFE]
    edit_pts.append([EDIT_BIRD_X - 6, edit_bird_y(t_total), 0.0, random.random()])


def draw_swatch(rect, color, frame=None):
    """квадратик кольору з контуром і бліком (як доріжка повзунка); frame -- колір рамки навколо"""
    pygame.draw.rect(screen, COLOR_OUTLINE, rect.inflate(6, 6), border_radius=6)
    pygame.draw.rect(screen, color, rect, border_radius=4)
    shine = tuple(c + (255 - c) * 2 // 5 for c in color)
    pygame.draw.rect(screen, shine, (rect.x + 3, rect.y + 3, rect.width - 6, 3))
    if frame:
        pygame.draw.rect(screen, frame, rect.inflate(12, 12), 2, border_radius=8)


def draw_edit_preview():
    """небо поточного фону, на ньому пташка зі своїм шлейфом"""
    box = EDIT_PREVIEW
    pygame.draw.rect(screen, COLOR_OUTLINE, box.inflate(6, 6), border_radius=6)
    screen.blit(scenery.sky, box, area=box.move(0, 160))
    screen.set_clip(box)
    kit.custom_trail.draw(screen, [(x, y, age / TRAIL_LIFE, seed) for x, y, age, seed in reversed(edit_pts)],
                          t_total)
    bird = kit.bird
    y = edit_bird_y(t_total)
    v = (edit_bird_y(t_total + 1 / FPS) - y)          # -- px за кадр, як bird_v у грі
    angle = max(BIRD_MAX_DOWN, min(BIRD_MAX_UP, -v * 8))
    bird.draw(screen, EDIT_BIRD_X, y, angle, frame=int(t_total * bird.anim.fps))
    screen.set_clip(None)


def draw_editor(mouse_pos):
    cfg = kit.custom_trail.config
    blit_center(kit.text("custom_title"), WIDTH // 2, EDIT_TITLE_Y)
    screen.blit(kit.panel.render(EDIT_PANEL.width, EDIT_PANEL.height), EDIT_PANEL)
    draw_edit_preview()

    # -- кольори: два квадратики (біля пташки -> хвіст), обраний -- у зеленій рамці; під ними палітра
    label = kit.text("colors")
    screen.blit(label, (EDIT_LABEL_X, EDIT_SLOTS[0].centery - label.get_height() // 2))
    for i, rect in enumerate(EDIT_SLOTS):
        hover = rect.collidepoint(mouse_pos)
        draw_swatch(rect, TRAIL_PALETTE[cfg[SLOT_KEYS[i]]],
                    COLOR_ARROW if i == edit_slot else COLOR_CARD_HOVER if hover else None)
    draw_arrow((EDIT_SLOTS[0].right + EDIT_SLOTS[1].x) // 2, EDIT_SLOTS[0].centery, 1, False)
    current = cfg[SLOT_KEYS[edit_slot]]
    for i, rect in palette_rects():
        hover = rect.collidepoint(mouse_pos)
        draw_swatch(rect, TRAIL_PALETTE[i], COLOR_ARROW if i == current else COLOR_CARD_HOVER if hover else None)

    screen.blit(kit.text("style"), (EDIT_LABEL_X, EDIT_STYLE_Y))
    draw_selector_box(EDIT_STYLE, kit.text("style_" + cfg["style"]), mouse_pos)
    screen.blit(kit.text("width"), (EDIT_LABEL_X, EDIT_WIDTH_Y))
    draw_slider_bar(EDIT_WIDTH, cfg["width"], EDIT_PANEL.right - 44)


def editor_click(x, y):
    global edit_slot, dragging
    cfg = kit.custom_trail.config
    for i, rect in enumerate(EDIT_SLOTS):
        if rect.inflate(8, 8).collidepoint(x, y):
            edit_slot = i
            return
    for i, rect in palette_rects():
        if rect.inflate(SWATCH_GAP, SWATCH_GAP).collidepoint(x, y):
            cfg[SLOT_KEYS[edit_slot]] = i
            return
    if EDIT_STYLE.collidepoint(x, y):
        step = -1 if x < EDIT_STYLE.x + SELECTOR_ARROW else 1
        cfg["style"] = TRAIL_STYLES[(TRAIL_STYLES.index(cfg["style"]) + step) % len(TRAIL_STYLES)]
        return
    if EDIT_WIDTH.inflate(SLIDER_GRAB * 2, SLIDER_GRAB * 2).collidepoint(x, y):
        dragging = "trail_width"
        drag_slider(dragging, x)


def reset_game():
    global bird_y, bird_v, score, over, start, run_coins, new_record, run_saved
    global shield, grace, speed_k, level, level_speed, level_time

    bird_y = BIRD_START_Y
    bird_v = 0
    score = 0
    level = 0
    level_speed = LEVELS[0]["speed"]
    level_time = 0.0       # -- на старті теж показуємо «РІВЕНЬ 1»
    run_coins = 0
    new_record = False
    run_saved = False
    over = False
    start = True
    shield = False
    grace = 0.0
    for kind in boost:
        boost[kind] = 0.0
    speed_k = 1.0
    pops.clear()
    trail_pts.clear()

    new_pipes()
    scenery.update(0, level_speed * FPS, snap=True)   # -- фон їде з тією ж швидкістю, що й труби


def go_to_menu():
    """повертання в головне меню після смерті"""
    global start, over

    start = False
    over = False


def close_settings():
    """повернення в головне меню з налаштувань / рекордів / магазину"""
    global in_settings, in_records, in_shop, editing, dragging

    in_settings = False
    in_records = False
    in_shop = False
    editing = False
    dragging = None
    settings.save(SETTINGS_PATH, config)


new_pipes()

# -- головний ницкл
run = True

while run:
    dt = clock.tick(FPS)
    dts = min(dt / 1000, 0.05)   # -- dt в секундах (обмежуємо, щоб після лагу анімації не стрибали)
    t_total += dts

    # -- вікно могли розтягнути / розвернути -- беремо актуальне полотно
    display.update()
    view, screen, VIEW_X = display.view, display.screen, display.ox
    scenery.set_view(view.get_width(), VIEW_X)

    for event in pygame.event.get():
        if event.type in (pygame.QUIT, pygame.WINDOWCLOSE):
            run = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and start and not over:
                bird_v = JUMP_VELOCITY
            elif event.key == pygame.K_ESCAPE and editing:
                close_editor()
            elif event.key == pygame.K_ESCAPE and (in_settings or in_records or in_shop):
                close_settings()
            elif event.key == pygame.K_F11:
                # -- швидкий повний екран / назад
                config["window"] = display.apply("auto" if display.mode == "fullscreen" else "fullscreen")
                settings.save(SETTINGS_PATH, config)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if dragging == "trail_width":
                settings.save(SAVE_PATH, progress)
            elif dragging:
                settings.save(SETTINGS_PATH, config)
            dragging = None

        elif event.type == pygame.MOUSEWHEEL:
            if in_shop:
                shop_scroll = max(0, min(shop_max_scroll(), shop_scroll - event.y * SHOP_SCROLL_STEP))

        elif event.type == pygame.MOUSEMOTION:
            if dragging:
                drag_slider(dragging, display.to_game(event.pos)[0])

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            x, y = display.to_game(event.pos)

            if in_settings:
                if not pressed:
                    settings_click(x, y)

            elif in_records:
                if not pressed and RECORDS_BACK_RECT.collidepoint(x, y):
                    pressed, press_time = "back", 0

            elif in_shop and editing:
                if not pressed:
                    if EDIT_BACK_RECT.collidepoint(x, y):
                        pressed, press_time = "back", 0
                    else:
                        editor_click(x, y)

            elif in_shop:
                if not pressed:
                    if SHOP_BACK_RECT.collidepoint(x, y):
                        pressed, press_time = "back", 0
                    else:
                        shop_click(x, y)

            elif not start:
                if pressed or fading:
                    continue
                for name, rect in MENU_BUTTONS.items():
                    if rect.collidepoint(x, y):
                        pressed, press_time = name, 0
                        break

            elif over:
                if over_time >= GAME_OVER_ANIM and MENU_BTN_RECT.collidepoint(x, y):
                    pressed, press_time = "menu", 0

            else:
                bird_v = JUMP_VELOCITY

    # -- затримка після натискання кнопки меню перед дією
    # -- TODO треба погратися з показником бо мені не дуже подобається тривалість затримки
    if pressed is not None:
        press_time += dt

        if press_time > PRESS_ACTION_DELAY:
            if pressed == "play":
                fading = True
                fade = 0
            elif pressed == "shop":
                in_shop = True
                shop_scroll = 0
            elif pressed == "settings":
                in_settings = True
            elif pressed == "record":
                in_records = True
            elif pressed == "ad":
                watch_ad()
            elif pressed == "back" and editing:
                close_editor()
            elif pressed == "back":
                close_settings()
            elif pressed == "menu":
                go_to_menu()

            pressed = None

    # -- затемнення єкрану перед сратом гри
    if fading:
        fade += FADE_SPEED

        if fade >= 255:
            fade = 255
            fading = False
            reset_game()

    # -- сповільнення: швидкість світу плавно йде до потрібної (гравітація і стрибок не змінюються)
    slowed = start and not over and boost["slow"] > 0
    speed_k += ((SLOW_FACTOR if slowed else 1.0) - speed_k) * min(1.0, 5.0 * dts)
    # -- на новому рівні світ розганяється поступово
    level_speed += (LEVELS[level]["speed"] - level_speed) * min(1.0, LEVEL_EASE * dts)
    speed = level_speed * speed_k

    # -- фізика
    if start and not over:
        for kind in boost:
            boost[kind] = max(0.0, boost[kind] - dts)
        grace = max(0.0, grace - dts)
        level_time += dts

        bird_v += GRAVITY
        bird_y += bird_v
        bird_rect = pygame.Rect(BIRD_START_X, int(bird_y), BIRD_SIZE, BIRD_SIZE)

        for pipe in pipes:
            pipe[0] -= speed

            if not pipe[2] and pipe[0] + PIPE_WIDTH < BIRD_START_X:
                pipe[2] = True
                score += 1

            if BIRD_START_X + BIRD_SIZE > pipe[0] and BIRD_START_X < pipe[0] + PIPE_WIDTH:
                if bird_y < pipe[1] or bird_y + BIRD_SIZE > pipe[1] + pipe[3]:
                    hit()

        if level_for(score) > level:
            level_up()

        # -- труба зникає, коли повністю виїхала за лівий край полотна
        pipes[:] = [p for p in pipes if p[0] > -PIPE_WIDTH - VIEW_X]
        fill_pipes()

        # -- монетки їдуть разом з трубами; зачепив -- підібрав
        for coin in coins:
            coin[0] -= speed
            if coin[3] is None:
                box = pygame.Rect(0, 0, COIN_HITBOX, COIN_HITBOX)
                box.center = (int(coin[0]), int(coin[1]))
                if not over and box.colliderect(bird_rect):
                    coin[3] = 0.0
                    coin[4] = 2 if boost["x2"] > 0 else 1
                    run_coins += coin[4]
                    progress["coins"] += coin[4]
                    sfx.play("coin")

        # -- бонуси теж їдуть з трубами; підібраний одразу діє
        for p in powerups:
            p[0] -= speed
            if p[4] is None:
                box = pygame.Rect(0, 0, POWERUP_HITBOX, POWERUP_HITBOX)
                box.center = (int(p[0]), int(powerup_y(p)))
                if not over and box.colliderect(bird_rect):
                    p[4] = 0.0
                    p[1] = powerup_y(p)
                    take_powerup(p[2])

        # -- земля і стеля: зі щитом пташка відскакує, без щита -- кінець гри
        if bird_y + BIRD_SIZE > GROUND_Y:
            hit()
            if not over:
                bird_y = GROUND_Y - BIRD_SIZE
                bird_v = JUMP_VELOCITY
        elif bird_y < 0:
            hit()
            if not over:
                bird_y = 0
                bird_v = max(bird_v, 0)

    # -- анімація підбору монеток і бонусів йде і після смерті
    for item in coins:
        if item[3] is not None:
            item[3] += dts
    coins[:] = [c for c in coins
                if c[0] > -COIN_HITBOX - VIEW_X and (c[3] is None or c[3] < COIN_PICKUP_TIME)]
    for p in powerups:
        if p[4] is not None:
            p[4] += dts
    powerups[:] = [p for p in powerups
                   if p[0] > -POWERUP_HITBOX - VIEW_X and (p[4] is None or p[4] < COIN_PICKUP_TIME)]
    for pop in pops:
        pop[2] += dts
    pops[:] = [p for p in pops if p[2] < SHIELD_POP_TIME]

    # -- шлейф: точки, де пролетіла пташка; їдуть разом зі світом і згасають.
    # -- після смерті нові не додаються -- шлейф просто тане
    for tp in trail_pts:
        tp[2] += dts
        if start and not over:
            tp[0] -= speed
    trail_pts[:] = [tp for tp in trail_pts if tp[2] < TRAIL_LIFE]
    if start and not over and kit.trail.id != "none":
        trail_pts.append([BIRD_START_X + BIRD_SIZE / 2 - 6, bird_y + BIRD_SIZE / 2, 0.0, random.random()])

    if editing:
        update_edit_preview()

    if over:
        finish_run()

    # -- крила: під час гри махає швидше при стрибку, після смерті завмирає
    if start and not over:
        kit.bird.update(dts, 2.0 if bird_v < 0 else 1.0)
    if start:
        kit.aura.update(dts)
        for a in kit.powerups.values():
            a.update(dts)

    # -- музика: у меню своя, у грі своя; поки тягнуть повзунок гри -- грає музика гри
    music.play("game" if start or dragging == "game_music" else "menu")
    music.update(dts)

    press_progress = press_time / PRESS_ACTION_DELAY if pressed else 0
    not_enough = max(0.0, not_enough - dts)
    ad_note_time = max(0.0, ad_note_time - dts)
    if ad_reward_t is not None:
        ad_reward_t = ad_reward_t + dts if ad_reward_t + dts < AD_REWARD_TIME else None
    over_time = over_time + dts if over else 0.0

    # -- анімація фону: у меню повільно, у грі як труби, після смерті стоїть
    if over:
        scenery.update(dts, 0, snap=True)
    else:
        scenery.update(dts, speed * FPS if start else MENU_SCROLL_SPEED)

    mouse_pos = display.mouse_pos()

    if not start and (in_settings or in_records or in_shop):
        scenery.draw_back(view)
        scenery.draw_ground(view)
        button = kit.menu
        if in_settings:
            back = BACK_BTN_RECT
            draw_settings(mouse_pos)
        elif in_records:
            back = RECORDS_BACK_RECT
            draw_records()
        elif editing:
            back, button = EDIT_BACK_RECT, kit.done     # -- з редактора -- назад у магазин
            draw_editor(mouse_pos)
        else:
            back = SHOP_BACK_RECT
            draw_shop(mouse_pos)
            draw_menu_counters()     # -- баланс монет видно в магазині

        button.update(dts, back.collidepoint(mouse_pos),
                      press_progress if pressed == "back" else 0.0)
        button.draw(screen, t_total, back.x, back.y)

    elif not start:
        ad_left, ad_wait = ads_left()
        kit.ad.off = ad_left == 0      # -- ліміт вичерпано: кнопка темніша, під нею таймер
        for name, sprite in MENU_SPRITES.items():
            sprite.update(dts, MENU_BUTTONS[name].collidepoint(mouse_pos),
                          press_progress if pressed == name else 0.0)

        scenery.draw_back(view)
        scenery.draw_ground(view)
        kit.title.draw(screen, t_total)

        for sprite in MENU_SPRITES.values():
            sprite.draw(screen, t_total)

        draw_menu_counters()
        if AD_BUTTON:
            draw_ad_info(ad_left, ad_wait)

    else:
        scenery.draw_back(view)

        for pipe in pipes:
            kit.pipe.draw(view, int(pipe[0]) + VIEW_X, PIPE_WIDTH, pipe[1], pipe[3], GROUND_Y)

        draw_coins()
        draw_powerups()
        scenery.draw_ground(view)
        draw_slow_tint()

        kit.trail.draw(view, [(x + VIEW_X, y, age / TRAIL_LIFE, seed)
                              for x, y, age, seed in reversed(trail_pts)], t_total)
        draw_bird(BIRD_START_X, bird_y, bird_v)
        draw_text(str(score), title_font, WIDTH // 2, 50)
        draw_counter(kit.coin_icon, run_coins, 14, 30)
        draw_powerup_hud()
        draw_level_hud()
        if not over:
            draw_level_banner()

        if over:
            # -- напис, панель і кнопка виїжджають зверху (ease-out)
            k = min(1.0, over_time / GAME_OVER_ANIM)
            slide = int(-40 * (1 - k) ** 3)

            blit_center(kit.text("game_over"), WIDTH // 2, GAME_OVER_Y + slide)
            draw_result(slide)

            kit.menu.update(dts, MENU_BTN_RECT.collidepoint(mouse_pos),
                            press_progress if pressed == "menu" else 0.0)
            kit.menu.draw(screen, t_total, MENU_BTN_RECT.x, MENU_BTN_RECT.y + slide)

    if fading:
        fade_surface = pygame.Surface(view.get_size())
        fade_surface.fill((0, 0, 0))
        fade_surface.set_alpha(fade)
        view.blit(fade_surface, (0, 0))

    display.present()

# -- монетки, зібрані в незакінченій грі, теж зберігаємо
settings.save(SAVE_PATH, progress)
settings.save(SETTINGS_PATH, config)
pygame.quit()
