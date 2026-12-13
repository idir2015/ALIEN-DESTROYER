from p5 import *
import random
import js

audio_ctx = None

def play_sound(snd_type):
    global audio_ctx
    try:
        if audio_ctx is None:
            AudioContext = js.window.AudioContext or js.window.webkitAudioContext
            audio_ctx = AudioContext.new()
        if audio_ctx.state == 'suspended':
            audio_ctx.resume()

        now = audio_ctx.currentTime
        osc = audio_ctx.createOscillator()
        gain = audio_ctx.createGain()
        osc.connect(gain)
        gain.connect(audio_ctx.destination)

        if snd_type == 'laser':
            osc.type = 'sawtooth'
            osc.frequency.setValueAtTime(920, now)
            osc.frequency.exponentialRampToValueAtTime(130, now + 0.14)
            gain.gain.setValueAtTime(0.12, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14)
            osc.start(now)
            osc.stop(now + 0.14)
        elif snd_type == 'intercept':
            osc.type = 'triangle'
            osc.frequency.setValueAtTime(650, now)
            osc.frequency.exponentialRampToValueAtTime(1450, now + 0.12)
            gain.gain.setValueAtTime(0.16, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12)
            osc.start(now)
            osc.stop(now + 0.12)
        elif snd_type == 'explosion':
            osc.type = 'square'
            osc.frequency.setValueAtTime(140, now)
            osc.frequency.exponentialRampToValueAtTime(26, now + 0.38)
            gain.gain.setValueAtTime(0.22, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.38)
            osc.start(now)
            osc.stop(now + 0.38)
        elif snd_type == 'damage':
            osc.type = 'sawtooth'
            osc.frequency.setValueAtTime(115, now)
            osc.frequency.linearRampToValueAtTime(42, now + 0.30)
            gain.gain.setValueAtTime(0.25, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.30)
            osc.start(now)
            osc.stop(now + 0.30)
        elif snd_type == 'boss_win':
            notes = [523.25, 659.25, 783.99, 1046.50]
            for idx, freq in enumerate(notes):
                o = audio_ctx.createOscillator()
                g = audio_ctx.createGain()
                o.type = 'square'
                o.connect(g)
                g.connect(audio_ctx.destination)
                o.frequency.setValueAtTime(freq, now + idx * 0.12)
                g.gain.setValueAtTime(0.12, now + idx * 0.12)
                g.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.12 + 0.3)
                o.start(now + idx * 0.12)
                o.stop(now + idx * 0.12 + 0.3)
    except Exception:
        pass

particles_bg = []
aliens = []
mushrooms = []
lasers = []
invaders = []
explosions = []

score = 0
stage_kills = 0
STAGE_GOAL = 5
loop_count = 1
world_idx = 0
WORLDS = ['DEEP SPACE', 'FUNGAL PLANET', 'SOLAR SKIM', 'STRANGE SEA']

hp = 100
max_hp = 100
scene = 'TITLE'
game_speed = 0.75
ground_offset = 0.0
damage_flash = 0
cannon_recoil = 0.0

ship_x = 0.0
ship_y = 0.0
cam_spin = 0.0
cam_shake = 0.0

boss = {'type': 'MUSHROOM', 'x': 0.0, 'y': -10.0, 'z': 70.0, 'vx': 1.1, 'vy': 0.7, 'hp': 18, 'max_hp': 18, 'cooldown': 0}
def project_3d(x, y, z):
    if z < 12.0: z = 12.0
    focal = 45.0
    scale_f = focal / z
    # Le joueur se déplace en (ship_x, ship_y) dans le monde en 1ère personne
    sx = width / 2 + (x - ship_x) * scale_f
    sy = height * 0.48 + (y - ship_y) * scale_f
    return sx, sy, scale_f

def screen_to_space(sx, sy, z):
    if z < 12.0: z = 12.0
    focal = 45.0
    scale_f = focal / z
    x = ship_x + (sx - width / 2) / scale_f
    y = ship_y + (sy - height * 0.48) / scale_f
    return x, y

def update_player_ship():
    global ship_x, ship_y
    tx = map(constrain(mouseX, 25, width - 25), 25, width - 25, -75, 75)
    ty = map(constrain(mouseY, 25, height - 25), 25, height - 25, -45, 42)
    ship_x += (tx - ship_x) * 0.16
    ship_y += (ty - ship_y) * 0.16
def draw_world_environment():
    global ground_offset
    ground_offset = (ground_offset + 1.4 * game_speed) % 15.0

    if world_idx == 0:
        # 1. DEEP SPACE : Vide spatial intégral (aucun sol)
        background(3, 5, 15)
        noStroke()
        fill(50, 22, 95, 45)
        circle(width * 0.25 - ship_x * 0.2, height * 0.3 - ship_y * 0.2, 260)
        fill(15, 70, 115, 40)
        circle(width * 0.78 - ship_x * 0.2, height * 0.65 - ship_y * 0.2, 240)

    elif world_idx == 1:
        # 2. FUNGAL PLANET : Vaste plaine fongique sur tout l'horizon (pas juste un petit chemin)
        background(16, 5, 28)
        noStroke()
        fill(140, 45, 200, 40)
        circle(width * 0.5 - ship_x * 0.15, height * 0.36 - ship_y * 0.15, 380)
        for z_base in range(110, 14, -15):
            z1 = z_base - ground_offset
            z2 = z1 + 15.0
            if z1 < 15.0: z1 = 15.0
            lum = constrain(map(z1, 110, 15, 0.18, 1.0), 0.18, 1.0)
            sg1_x, sg1_y, _ = project_3d(-450, 75, z1)
            sd1_x, sd1_y, _ = project_3d(450, 75, z1)
            sg2_x, sg2_y, _ = project_3d(-450, 75, z2)
            sd2_x, sd2_y, _ = project_3d(450, 75, z2)
            fill(34 * lum, 12 * lum, 55 * lum)
            stroke(130 * lum, 45 * lum, 190 * lum, 100)
            strokeWeight(1)
            quad(sg1_x, sg1_y, sd1_x, sd1_y, sd2_x, sd2_y, sg2_x, sg2_y)
            # Quadrillage de profondeur sur toute la largeur
            for gx in range(-300, 301, 100):
                lx1, ly1, _ = project_3d(gx, 75, z1)
                lx2, ly2, _ = project_3d(gx, 75, z2)
                line(lx1, ly1, lx2, ly2)

    elif world_idx == 2:
        # 3. SOLAR SKIM : Océan de feu solaire sur tout l'horizon inférieur
        background(35, 7, 0)
        noStroke()
        for i in range(4, 0, -1):
            fill(255, 85 + i * 30, 0, 25 * i)
            ellipse(width / 2 - ship_x * 0.2, height * 0.55 - ship_y * 0.2, 850 + i * 50, 320 + i * 30)
        for z_base in range(110, 14, -15):
            z1 = z_base - ground_offset
            z2 = z1 + 15.0
            if z1 < 15.0: z1 = 15.0
            lum = constrain(map(z1, 110, 15, 0.25, 1.0), 0.25, 1.0)
            sg1_x, sg1_y, _ = project_3d(-450, 75, z1)
            sd1_x, sd1_y, _ = project_3d(450, 75, z1)
            sg2_x, sg2_y, _ = project_3d(-450, 75, z2)
            sd2_x, sd2_y, _ = project_3d(450, 75, z2)
            fill(235 * lum, 72 * lum, 5 * lum)
            stroke(255 * lum, 200 * lum, 50 * lum, 130)
            quad(sg1_x, sg1_y, sd1_x, sd1_y, sd2_x, sd2_y, sg2_x, sg2_y)

    elif world_idx == 3:
        # 4. STRANGE SEA : Immersion totale sous l'eau à 360° (AUCUN sol, de l'eau partout !)
        background(2, 22, 36)
        noStroke()
        # Dégradé abyssal profond + faisceaux lumineux venant de la surface
        fill(0, 170, 210, 22)
        triangle(80 - ship_x * 0.3, 0, 220 - ship_x * 0.3, 0, 20 - ship_x * 0.5, height)
        triangle(380 - ship_x * 0.3, 0, 540 - ship_x * 0.3, 0, 460 - ship_x * 0.5, height)
        fill(0, 60, 90, 55)
        circle(width * 0.5 - ship_x * 0.2, height * 0.4 - ship_y * 0.2, 500)
def draw_mushroom_column_3d(m):
    # m = [x, z, height_y, color_tuple]
    # Colonne 3D de base carrée 1x1 (w = 24 en X et Z) et de hauteur aléatoire h en Y !
    w = 12.0 # Demi-largeur (donc 24x24 en X et Z -> ratio 1:1 exact)
    h = m[2]
    z1 = m[1] - w
    z2 = m[1] + w
    if z1 < 12.5: z1 = 12.5
    if z2 <= z1: return

    y_bot = 75.0
    y_top = 75.0 - h
    r, g, b = m[3]
    lum = constrain(map(m[1], 105, 15, 0.35, 1.0), 0.35, 1.0)

    # Projection des 8 sommets du prisme 3D (colonne 1x1xY)
    # Face avant (z1)
    av_bg_x, av_bg_y, _ = project_3d(m[0] - w, y_bot, z1)
    av_bd_x, av_bd_y, _ = project_3d(m[0] + w, y_bot, z1)
    av_hg_x, av_hg_y, _ = project_3d(m[0] - w, y_top, z1)
    av_hd_x, av_hd_y, _ = project_3d(m[0] + w, y_top, z1)

    # Face arrière (z2)
    ar_bg_x, ar_bg_y, _ = project_3d(m[0] - w, y_bot, z2)
    ar_bd_x, ar_bd_y, _ = project_3d(m[0] + w, y_bot, z2)
    ar_hg_x, ar_hg_y, _ = project_3d(m[0] - w, y_top, z2)
    ar_hd_x, ar_hd_y, _ = project_3d(m[0] + w, y_top, z2)

    stroke(255 * lum, 255 * lum, 255 * lum, 90)
    strokeWeight(1)

    # Côté latéral visible (gauche ou droit selon la position par rapport au joueur)
    if m[0] > ship_x:
        fill(r * 0.65 * lum, g * 0.65 * lum, b * 0.65 * lum)
        quad(av_bg_x, av_bg_y, ar_bg_x, ar_bg_y, ar_hg_x, ar_hg_y, av_hg_x, av_hg_y)
    else:
        fill(r * 0.65 * lum, g * 0.65 * lum, b * 0.65 * lum)
        quad(av_bd_x, av_bd_y, ar_bd_x, ar_bd_y, ar_hd_x, ar_hd_y, av_hd_x, av_hd_y)

    # Face supérieure du pied (si le joueur est au-dessus)
    if ship_y < y_top:
        fill(r * 1.1 * lum, g * 1.1 * lum, b * 1.1 * lum)
        quad(av_hg_x, av_hg_y, av_hd_x, av_hd_y, ar_hd_x, ar_hd_y, ar_hg_x, ar_hg_y)

    # Face avant de la colonne 1x1
    fill(r * 0.85 * lum, g * 0.85 * lum, b * 0.85 * lum)
    quad(av_bg_x, av_bg_y, av_bd_x, av_bd_y, av_hd_x, av_hd_y, av_hg_x, av_hg_y)

    # Chapeau 3D pyramidal à facettes au sommet de la colonne !
    cw = w * 1.75
    ch_top = y_top - 16.0
    cg_x, cg_y, _ = project_3d(m[0] - cw, y_top, z1)
    cd_x, cd_y, _ = project_3d(m[0] + cw, y_top, z1)
    sommet_x, sommet_y, _ = project_3d(m[0], ch_top, m[1])
    fill(min(255, r * 1.25) * lum, min(255, g * 1.25) * lum, min(255, b * 1.25) * lum)
    triangle(cg_x, cg_y, cd_x, cd_y, sommet_x, sommet_y)
def draw_alien_ship(sx, sy, ec, z):
    # Intercepteur Alien anguleux à facettes 3D (aucun boudin rond)
    t = 24 * ec
    if t < 3: return
    lum = constrain(map(z, 100, 15, 0.4, 1.0), 0.4, 1.0)
    push()
    translate(sx, sy)
    if sx < width / 2:
        scale(-1, 1)

    # Ailes prismatiques inclinées (ombre + lumière)
    fill(35 * lum, 18 * lum, 60 * lum)
    stroke(170 * lum, 70 * lum, 255 * lum)
    strokeWeight(max(1, 0.8 * ec))
    quad(-t * 1.4, -t * 0.45, -t * 0.35, -t * 0.2, -t * 0.45, t * 0.2, -t * 1.1, t * 0.55)
    quad(t * 1.4, -t * 0.45, t * 0.35, -t * 0.2, t * 0.45, t * 0.2, t * 1.1, t * 0.55)

    # Coque centrale losange facettée
    fill(65 * lum, 80 * lum, 105 * lum)
    stroke(0, 255 * lum, 180 * lum)
    quad(-t * 0.8, 0, 0, -t * 0.35, t * 0.8, 0, 0, t * 0.35)
    # Facette supérieure éclairée
    fill(110 * lum, 130 * lum, 165 * lum)
    noStroke()
    triangle(-t * 0.8, 0, 0, -t * 0.35, 0, 0)

    # Verrière pyramidale vert toxique
    fill(30 * lum, 240 * lum, 110 * lum)
    triangle(-t * 0.3, -t * 0.12, 0, -t * 0.48, t * 0.3, -t * 0.12)
    pop()

def draw_space_invader(sx, sy, ec):
    px = constrain(2.3 * ec, 1.5, 9.0)
    frame_anim = (frameCount // 12) % 2
    grid = [
        '00100000100', '00010001000', '00111111100', '01101110110',
        '11111111111', '10111111101', '10100000101', '00011011000'
    ] if frame_anim == 0 else [
        '00100000100', '10010001001', '10111111101', '11101110111',
        '11111111111', '01111111110', '00100000100', '01000000010'
    ]
    noStroke()
    fill(60, 255, 90, 40)
    rectMode(CENTER)
    rect(sx, sy, 12 * px, 9 * px)
    rectMode(CORNER)
    fill(70, 255, 100)
    ox = sx - (11 * px) / 2
    oy = sy - (8 * px) / 2
    for r_i, row in enumerate(grid):
        for c_i, ch in enumerate(row):
            if ch == '1':
                rect(ox + c_i * px, oy + r_i * px, px + 0.5, px + 0.5)

def draw_boss(sx, sy, ec):
    t = 40 * ec
    if t < 4: return
    push()
    translate(sx, sy)

    if boss['type'] == 'MUSHROOM':
        # Boss 1 : Colosse Fongique Anguleux à facettes
        fill(195, 180, 165)
        stroke(150, 90, 180)
        strokeWeight(2)
        quad(-t * 0.35, t * 0.95, t * 0.35, t * 0.95, t * 0.25, 0, -t * 0.25, 0)
        fill(220, 30, 130)
        stroke(255, 140, 230)
        quad(-t * 1.1, 0, t * 1.1, 0, t * 0.65, -t * 0.65, -t * 0.65, -t * 0.65)
        fill(0, 255, 210)
        noStroke()
        triangle(-t * 0.3, t * 0.3, -t * 0.1, t * 0.3, -t * 0.2, t * 0.45)
        triangle(t * 0.3, t * 0.3, t * 0.1, t * 0.3, t * 0.2, t * 0.45)

    elif boss['type'] == 'MOTHERSHIP':
        # Boss 2 : Croiseur Lourd Alien à facettes blindées
        fill(40, 50, 70)
        stroke(0, 255, 220)
        strokeWeight(2)
        quad(-t * 1.4, 0, -t * 0.7, -t * 0.4, t * 0.7, -t * 0.4, t * 1.4, 0)
        fill(25, 32, 48)
        quad(-t * 1.4, 0, t * 1.4, 0, t * 0.6, t * 0.35, -t * 0.6, t * 0.35)
        noStroke()
        for kx in [-0.7, -0.35, 0, 0.35, 0.7]:
            fill(255, 50, 120) if (frameCount // 8) % 2 == 0 else fill(0, 255, 180)
            rect(kx * t - 4, -4, 8, 8)

    elif boss['type'] == 'OCTOPUS':
        # Boss 3 : Poulpe Cauchemardesque Géométrique (façon Omega Flowey Undertale)
        strokeWeight(max(2, 3 * ec))
        for side in (-1, 1):
            for idx in range(3):
                stroke(170, 30, 100)
                noFill()
                wave = sin(frameCount * 0.14 + idx) * t * 0.35
                x1, y1 = side * t * 0.3, t * 0.2
                x2, y2 = side * (0.5 + idx * 0.3) * t + wave, t * 0.8
                x3, y3 = side * (0.4 + idx * 0.35) * t - wave, t * 1.45
                line(x1, y1, x2, y2)
                line(x2, y2, x3, y3)

        # Crâne octogonal asymétrique
        fill(90, 18, 60)
        stroke(255, 50, 120)
        strokeWeight(2)
        beginShape()
        vertex(-t * 0.5, -t * 0.7)
        vertex(t * 0.5, -t * 0.7)
        vertex(t * 0.8, -t * 0.1)
        vertex(t * 0.5, t * 0.5)
        vertex(-t * 0.5, t * 0.5)
        vertex(-t * 0.8, -t * 0.1)
        endShape(CLOSE)

        # 4 Yeux asymétriques flippants
        for ex, ey, er in [(-0.35, -0.35, 0.30), (0.32, -0.40, 0.26), (-0.18, -0.05, 0.20), (0.24, -0.08, 0.24)]:
            fill(255, 255, 210)
            stroke(255, 0, 60)
            circle(ex * t, ey * t, er * t)
            fill(10, 0, 10)
            noStroke()
            circle(ex * t + random.uniform(-0.04, 0.04) * t, ey * t, er * 0.45 * t)

        # Mâchoire mécanique dentée
        fill(15, 0, 10)
        stroke(255, 220, 220)
        rectMode(CENTER)
        rect(0, t * 0.28, t * 0.85, t * 0.24)
        rectMode(CORNER)
        fill(255)
        noStroke()
        for tx in [-0.3, -0.15, 0, 0.15, 0.3]:
            triangle(tx * t - t * 0.05, t * 0.16, tx * t + t * 0.05, t * 0.16, tx * t, t * 0.32)
    pop()
def draw_player_cockpit():
    global cannon_recoil
    recoil = cannon_recoil * 14
    cannon_recoil *= 0.78

    stroke(140, 155, 175)
    strokeWeight(4)
    line(-10, 45 - recoil, 55 - recoil, 65 - recoil)
    line(width + 10, 45 - recoil, width - 55 + recoil, 65 - recoil)
    line(-10, height - 35 + recoil, 75 - recoil, height - 75 + recoil)
    line(width + 10, height - 35 + recoil, width - 75 + recoil, height - 75 + recoil)

    fill(0, 230, 255)
    noStroke()
    circle(55 - recoil, 65 - recoil, 7)
    circle(width - 55 + recoil, 65 - recoil, 7)
    circle(75 - recoil, height - 75 + recoil, 8)
    circle(width - 75 + recoil, height - 75 + recoil, 8)

    stroke(35, 42, 55, 220)
    strokeWeight(7)
    line(0, 110, 95, 0)
    line(width, 110, width - 95, 0)
    line(0, height - 115, 115, height)
    line(width, height - 115, width - 115, height)

def create_explosion(x, y, count=18, col=(255, 180, 0)):
    for _ in range(count):
        explosions.append([x, y, random.uniform(-7, 7), random.uniform(-7, 7), 255, col])

def trigger_player_hit(dmg=20):
    global hp, damage_flash, cam_spin, cam_shake, scene
    hp -= dmg
    damage_flash = 14
    cam_spin += random.choice([-1, 1]) * TWO_PI
    cam_shake = 16.0
    play_sound('damage')
    if hp <= 0:
        hp = 0
        play_sound('explosion')
        scene = 'GAMEOVER'

def spawn_invader(x_start, y_start, z_start):
    tx = ship_x + random.uniform(-10, 10)
    ty = ship_y + random.uniform(-8, 8)
    vz = 0.78 * game_speed
    dur = (z_start - 14.0) / vz
    if dur < 5: dur = 5
    invaders.append([x_start, y_start, z_start, (tx - x_start) / dur, (ty - y_start) / dur, vz])

def fire_laser_3d(target_sx, target_sy):
    x_end, y_end = screen_to_space(target_sx, target_sy, 100.0)
    z_start = 14.0
    z_end = 100.0
    vz = 4.6
    dur = (z_end - z_start) / vz
    lasers.append([ship_x, ship_y, z_start, (x_end - ship_x) / dur, (y_end - ship_y) / dur, vz])
def start_boss_directly(boss_type, loop_num):
    global scene, loop_count, world_idx, hp, stage_kills, cam_spin, cam_shake
    aliens.clear()
    mushrooms.clear()
    invaders.clear()
    lasers.clear()
    explosions.clear()
    hp = max_hp
    stage_kills = 0
    loop_count = loop_num
    cam_spin = 0.0
    cam_shake = 0.0
    scene = 'BOSS'
    boss['type'] = boss_type
    boss['x'] = 0.0
    boss['y'] = -10.0
    boss['z'] = 65.0
    if boss_type == 'MUSHROOM':
        world_idx = 1
        boss['max_hp'] = 18
    elif boss_type == 'MOTHERSHIP':
        world_idx = 0
        boss['max_hp'] = 28
    elif boss_type == 'OCTOPUS':
        world_idx = 3
        boss['max_hp'] = 40
    boss['hp'] = boss['max_hp']

def advance_world_or_boss():
    global stage_kills, world_idx, loop_count, hp
    stage_kills = 0
    world_idx += 1
    hp = min(max_hp, hp + 20)
    play_sound('boss_win')

    if world_idx >= 4:
        world_idx = 0
        loop_count += 1

    if loop_count == 4:
        start_boss_directly('MUSHROOM', 4)
    elif loop_count == 8:
        start_boss_directly('MOTHERSHIP', 8)
    elif loop_count == 12:
        start_boss_directly('OCTOPUS', 12)

def reset_game():
    global score, stage_kills, loop_count, world_idx, hp, scene, cam_spin, cam_shake, ship_x, ship_y
    aliens.clear()
    mushrooms.clear()
    lasers.clear()
    invaders.clear()
    explosions.clear()
    score = 0
    stage_kills = 0
    loop_count = 1
    world_idx = 0
    hp = max_hp
    ship_x = 0.0
    ship_y = 0.0
    cam_spin = 0.0
    cam_shake = 0.0
    scene = 'PLAY'

def setup():
    createCanvas(640, 480)
    noCursor()
    particles_bg.clear()
    for _ in range(85):
        particles_bg.append([random.uniform(-260, 260), random.uniform(-190, 190), random.uniform(15, 105)])
def draw():
    global score, stage_kills, hp, scene, damage_flash, cam_spin, cam_shake

    update_player_ship()

    push()
    if abs(cam_spin) > 0.02 or cam_shake > 0.1:
        step = cam_spin * 0.16
        cam_spin -= step
        cam_shake *= 0.85
        translate(width / 2 + random.uniform(-cam_shake, cam_shake), height / 2 + random.uniform(-cam_shake, cam_shake))
        rotate(cam_spin)
        translate(-width / 2, -height / 2)
    else:
        cam_spin = 0.0

    draw_world_environment()

    # Particules 3D (Étoiles dans l'espace, Spores, Braises, Bulles 360° sous la mer)
    for p in particles_bg:
        if world_idx == 3:
            p[1] -= 0.45 * game_speed
        p[2] -= 1.15 * game_speed
        if p[2] <= 15 or abs(p[1]) > 200:
            p[0] = random.uniform(-260, 260)
            p[1] = random.uniform(-190, 190)
            p[2] = 105
        sx, sy, ec = project_3d(p[0], p[1], p[2])
        if world_idx == 3:
            noFill()
            stroke(120, 255, 240, 160)
            strokeWeight(1)
            circle(sx, sy, constrain(ec * 5, 3, 10))
        else:
            stroke(255, 180, 255) if world_idx == 1 else (stroke(255, 200, 80) if world_idx == 2 else stroke(255))
            strokeWeight(constrain(ec * 1.2, 1, 3.5))
            point(sx, sy)

    if scene == 'TITLE':
        pop()
        fill(0, 0, 0, 155)
        noStroke()
        rect(0, 0, width, height)
        draw_alien_ship(width / 2 - 190, 75, 1.4, 30)
        draw_space_invader(width / 2 + 190, 75, 2.1)

        textAlign(CENTER, CENTER)
        fill(0, 255, 180)
        textSize(34)
        text('ALIEN DESTROYER', width / 2, 75)

        fill(255)
        textSize(14)
        text('1. SELECT SPEED TO START CAMPAIGN :', width / 2, 145)

        speeds = [('SLOW', 0.42, width / 2 - 145), ('NORMAL', 0.78, width / 2), ('FAST', 1.25, width / 2 + 145)]
        rectMode(CENTER)
        for label, val, bx in speeds:
            hov = abs(mouseX - bx) < 58 and abs(mouseY - 185) < 20
            stroke(0, 255, 220) if hov else stroke(255, 220, 0)
            strokeWeight(2.5 if hov else 1.5)
            fill(0, 180, 180, 130) if hov else fill(20, 25, 45, 210)
            rect(bx, 185, 116, 40, 6)
            noStroke()
            fill(255)
            textSize(14)
            text(label, bx, 185)

        fill(255, 110, 180)
        textSize(14)
        text('2. OR JUMP DIRECTLY TO A BOSS :', width / 2, 260)

        boss_btns = [
            ('BOSS 1: MUSHROOM', 'MUSHROOM', 4, width / 2 - 190),
            ('BOSS 2: MOTHERSHIP', 'MOTHERSHIP', 8, width / 2),
            ('BOSS 3: OMEGA OCTOPUS', 'OCTOPUS', 12, width / 2 + 190)
        ]
        for label, b_type, l_num, bx in boss_btns:
            hov = abs(mouseX - bx) < 85 and abs(mouseY - 305) < 22
            stroke(255, 80, 160) if hov else stroke(180, 60, 120)
            strokeWeight(2.5 if hov else 1.5)
            fill(140, 20, 80, 180) if hov else fill(35, 12, 28, 220)
            rect(bx, 305, 170, 44, 6)
            noStroke()
            fill(255)
            textSize(11)
            text(label, bx, 305)
        rectMode(CORNER)

        stroke(0, 255, 180)
        strokeWeight(2)
        noFill()
        circle(mouseX, mouseY, 18)
        return
    if scene == 'GAMEOVER':
        pop()
        fill(0, 0, 0, 170)
        noStroke()
        rect(0, 0, width, height)
        fill(255, 40, 40)
        textAlign(CENTER, CENTER)
        textSize(38)
        text('SHIP DESTROYED', width / 2, height / 2 - 40)
        fill(255, 220, 0)
        textSize(22)
        text(f'FINAL SCORE : {score}  |  LOOP : {loop_count}', width / 2, height / 2 + 10)
        fill(255)
        textSize(16)
        text('Click to return to main menu', width / 2, height / 2 + 65)
        return

    if scene == 'PLAY':
        if len(aliens) < 3 and random.random() < 0.038 * game_speed:
            aliens.append([random.uniform(-80, 80), random.uniform(-45, 15), 98.0, random.uniform(-0.55, 0.55) * game_speed, random.uniform(-0.35, 0.35) * game_speed, False])

        # Sur la planète fongique (world_idx == 1), colonnes 3D 1x1 en X/Z et hauteur aléatoire en Y
        if world_idx == 1 and len(mushrooms) < 7 and random.random() < 0.065 * game_speed:
            palette = [(230, 40, 80), (0, 220, 210), (190, 50, 250), (255, 165, 20), (60, 240, 120)]
            mushrooms.append([random.uniform(-85, 85), 102.0, random.uniform(35.0, 115.0), random.choice(palette)])

        for al in sorted(aliens, key=lambda item: item[2], reverse=True):
            al[0] += al[3]
            al[1] += al[4]
            al[2] -= 0.60 * game_speed
            if abs(al[0]) > 90: al[3] *= -1
            if al[1] < -55 or al[1] > 20: al[4] *= -1
            sx, sy, ec = project_3d(al[0], al[1], al[2])
            draw_alien_ship(sx, sy, ec, al[2])
            if al[2] < 68 and not al[5]:
                spawn_invader(al[0], al[1], al[2])
                al[5] = True
            if al[2] <= 13.0 and al in aliens:
                aliens.remove(al)

        for m in sorted(mushrooms, key=lambda item: item[1], reverse=True):
            m[1] -= 0.90 * game_speed
            draw_mushroom_column_3d(m)
            if m[1] <= 14.0:
                y_top = 75.0 - m[2]
                if abs(ship_x - m[0]) < 18.0 and ship_y > y_top:
                    sx, sy, _ = project_3d(m[0], ship_y, m[1])
                    create_explosion(sx, sy, 26, m[3])
                    trigger_player_hit(20)
                else:
                    score += 50
                    stage_kills += 1
                if m in mushrooms:
                    mushrooms.remove(m)

        if stage_kills >= STAGE_GOAL:
            advance_world_or_boss()

    elif scene == 'BOSS':
        boss['x'] += boss['vx'] * game_speed
        boss['y'] += boss['vy'] * game_speed
        boss['z'] = 55 + sin(frameCount * 0.035 * game_speed) * 24
        if abs(boss['x']) > 68: boss['vx'] *= -1
        if boss['y'] < -45 or boss['y'] > 20: boss['vy'] *= -1
        sx, sy, ec = project_3d(boss['x'], boss['y'], boss['z'])
        draw_boss(sx, sy, ec)

        noStroke()
        fill(80, 0, 0)
        rect(width / 2 - 130, 48, 260, 12)
        fill(255, 50, 90)
        rect(width / 2 - 130, 48, 260 * (boss['hp'] / boss['max_hp']), 12)
        fill(255, 220, 0)
        textAlign(CENTER, TOP)
        textSize(14)
        boss_names = {'MUSHROOM': 'BOSS : GIANT FUNGAL COLOSSUS', 'MOTHERSHIP': 'BOSS : ALIEN MOTHERSHIP', 'OCTOPUS': 'BOSS : OMEGA LEVIATHAN OCTOPUS'}
        text(boss_names[boss['type']], width / 2, 64)

        boss['cooldown'] -= game_speed
        if boss['cooldown'] <= 0:
            spawn_invader(boss['x'], boss['y'], boss['z'])
            boss['cooldown'] = 48
    for inv in invaders[:]:
        inv[0] += inv[3]
        inv[1] += inv[4]
        inv[2] -= inv[5]
        sx, sy, ec = project_3d(inv[0], inv[1], inv[2])
        draw_space_invader(sx, sy, ec)
        if inv[2] <= 13.5:
            if dist(ship_x, ship_y, inv[0], inv[1]) < 18.0:
                create_explosion(sx, sy, 28, (60, 255, 90))
                play_sound('explosion')
                trigger_player_hit(20)
            invaders.remove(inv)

    for l in lasers[:]:
        z_prev = l[2]
        l[0] += l[3]
        l[1] += l[4]
        l[2] += l[5]
        z_curr = l[2]

        _, _, ec_t = project_3d(l[0], l[1], z_curr)
        stroke(0, 240, 255)
        strokeWeight(constrain(2.5 * ec_t, 1.5, 4.5))
        for wing in (-16, 16):
            px1, py1, _ = project_3d(l[0] + wing * (14 / z_curr), l[1], z_curr)
            px2, py2, _ = project_3d(l[0] - l[3] + wing * (14 / max(14.0, z_prev)), l[1] - l[4], max(14.0, z_prev))
            line(px1, py1, px2, py2)

        hit = False
        for inv in invaders[:]:
            if abs(inv[2] - z_curr) < 11.0 and dist(l[0], l[1], inv[0], inv[1]) < 15.0:
                sx, sy, _ = project_3d(inv[0], inv[1], inv[2])
                create_explosion(sx, sy, 22, (60, 255, 90))
                play_sound('intercept')
                invaders.remove(inv)
                score += 50
                hit = True
                break

        if not hit and world_idx == 1:
            for m in mushrooms[:]:
                y_top = 75.0 - m[2]
                if abs(m[1] - z_curr) < 12.0 and abs(l[0] - m[0]) < 16.0 and l[1] > y_top:
                    sx, sy, _ = project_3d(m[0], l[1], m[1])
                    create_explosion(sx, sy, 22, m[3])
                    play_sound('explosion')
                    mushrooms.remove(m)
                    score += 75
                    stage_kills += 1
                    hit = True
                    break

        if not hit:
            if scene == 'PLAY':
                for al in aliens[:]:
                    if abs(al[2] - z_curr) < 10.0 and dist(l[0], l[1], al[0], al[1]) < 16.0:
                        sx, sy, _ = project_3d(al[0], al[1], al[2])
                        create_explosion(sx, sy, 22, (180, 80, 255))
                        play_sound('explosion')
                        aliens.remove(al)
                        stage_kills += 1
                        score += 100
                        hit = True
                        break
            elif scene == 'BOSS':
                if abs(boss['z'] - z_curr) < 14.0 and dist(l[0], l[1], boss['x'], boss['y']) < 24.0:
                    sx, sy, _ = project_3d(boss['x'], boss['y'], boss['z'])
                    create_explosion(sx, sy, 14, (255, 80, 120))
                    play_sound('explosion')
                    boss['hp'] -= 1
                    score += 250
                    hit = True
                    if boss['hp'] <= 0:
                        create_explosion(sx, sy, 55, (255, 220, 0))
                        play_sound('boss_win')
                        invaders.clear()
                        score += 3000
                        scene = 'PLAY'

        if hit or z_curr > 105.0:
            lasers.remove(l)

    for ex in explosions[:]:
        stroke(ex[5][0], ex[5][1], ex[5][2], ex[4])
        strokeWeight(2)
        line(ex[0], ex[1], ex[0] - ex[2] * 2, ex[1] - ex[3] * 2)
        ex[0] += ex[2]
        ex[1] += ex[3]
        ex[4] -= 14
        if ex[4] <= 0:
            explosions.remove(ex)

    draw_player_cockpit()
    pop()

    if damage_flash > 0:
        noStroke()
        fill(255, 0, 0, damage_flash * 14)
        rect(0, 0, width, height)
        damage_flash -= 1

    vx = constrain(mouseX, 30, width - 30)
    vy = constrain(mouseY, 30, height - 30)
    stroke(0, 255, 180)
    strokeWeight(2)
    noFill()
    rectMode(CENTER)
    rect(vx, vy, 34, 24)
    line(vx - 24, vy, vx - 10, vy)
    line(vx + 10, vy, vx + 24, vy)
    line(vx, vy - 18, vx, vy - 6)
    line(vx, vy + 6, vx, vy + 18)
    rectMode(CORNER)

    noStroke()
    fill(255, 220, 0)
    textSize(15)
    textAlign(LEFT, TOP)
    text(f'SCORE : {score}', 15, 15)

    textAlign(CENTER, TOP)
    fill(0, 255, 220)
    text(f'{WORLDS[world_idx]}  |  LOOP {loop_count}', width / 2, 12)

    if scene == 'PLAY':
        fill(20, 40, 50)
        rect(width / 2 - 80, 32, 160, 6, 3)
        fill(0, 255, 220)
        rect(width / 2 - 80, 32, 160 * (stage_kills / STAGE_GOAL), 6, 3)

    fill(60, 0, 0)
    rect(width - 155, 16, 140, 14, 3)
    fill(0, 255, 120) if hp > 40 else fill(255, 50, 50)
    rect(width - 155, 16, 140 * (hp / max_hp), 14, 3)
    fill(255)
    textSize(11)
    textAlign(CENTER, CENTER)
    text(f'HP : {hp} / {max_hp}', width - 85, 23)

def mousePressed():
    global scene, game_speed, cannon_recoil
    if scene == 'TITLE':
        speeds = [(0.42, width / 2 - 145), (0.78, width / 2), (1.25, width / 2 + 145)]
        for val, bx in speeds:
            if abs(mouseX - bx) < 58 and abs(mouseY - 185) < 20:
                game_speed = val
                play_sound('laser')
                reset_game()
                return

        boss_btns = [
            ('MUSHROOM', 4, width / 2 - 190),
            ('MOTHERSHIP', 8, width / 2),
            ('OCTOPUS', 12, width / 2 + 190)
        ]
        for b_type, l_num, bx in boss_btns:
            if abs(mouseX - bx) < 85 and abs(mouseY - 305) < 22:
                play_sound('laser')
                start_boss_directly(b_type, l_num)
                return

    elif scene == 'GAMEOVER':
        play_sound('laser')
        scene = 'TITLE'
    else:
        cannon_recoil = 1.0
        play_sound('laser')
        fire_laser_3d(mouseX, mouseY)

run()
