from p5 import *
import random
import js

audio_ctx = None

def jouer_son(type_son):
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

        if type_son == 'laser':
            osc.type = 'sawtooth'
            osc.frequency.setValueAtTime(920, now)
            osc.frequency.exponentialRampToValueAtTime(130, now + 0.14)
            gain.gain.setValueAtTime(0.12, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14)
            osc.start(now)
            osc.stop(now + 0.14)
        elif type_son == 'intercept':
            osc.type = 'triangle'
            osc.frequency.setValueAtTime(650, now)
            osc.frequency.exponentialRampToValueAtTime(1450, now + 0.12)
            gain.gain.setValueAtTime(0.16, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12)
            osc.start(now)
            osc.stop(now + 0.12)
        elif type_son == 'explosion':
            osc.type = 'square'
            osc.frequency.setValueAtTime(140, now)
            osc.frequency.exponentialRampToValueAtTime(26, now + 0.38)
            gain.gain.setValueAtTime(0.22, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.38)
            osc.start(now)
            osc.stop(now + 0.38)
        elif type_son == 'degat':
            osc.type = 'sawtooth'
            osc.frequency.setValueAtTime(115, now)
            osc.frequency.linearRampToValueAtTime(42, now + 0.26)
            gain.gain.setValueAtTime(0.25, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.26)
            osc.start(now)
            osc.stop(now + 0.26)
        elif type_son == 'torpille':
            osc.type = 'triangle'
            osc.frequency.setValueAtTime(300, now)
            osc.frequency.exponentialRampToValueAtTime(1250, now + 0.25)
            osc.frequency.exponentialRampToValueAtTime(380, now + 0.5)
            gain.gain.setValueAtTime(0.18, now)
            gain.gain.exponentialRampToValueAtTime(0.001, now + 0.5)
            osc.start(now)
            osc.stop(now + 0.5)
        elif type_son == 'victoire':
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

etoiles = []
tie_fighters = []
lasers = []
torpilles = []
tirs_ennemis = []
explosions = []

score = 0
kills = 0
bouclier = 100
scene = 'TITRE'
vitesse_jeu = 0.70
decalage_tranchee = 0.0
flash_degat = 0
recul_canons = 0.0

angle_cam = 0.0
vitesse_rot_cam = 0.0
secousse_cam = 0.0

vador = {'x': 0.0, 'y': -10.0, 'z': 75.0, 'vx': 1.2, 'vy': 0.8, 'hp': 12, 'max_hp': 12, 'cooldown': 0}
conduit = {'x': 0.0, 'y': 55.0, 'z': 100.0, 'vx': 0.6}
def projeter(x, y, z):
    # z va de 100 (tres loin) a 12 (tout pres devant le cockpit)
    if z < 12.0: z = 12.0
    focale = 42.0
    echelle = focale / z
    # Le point de fuite bouge doucement avec la souris
    fuite_x = width / 2 + (width / 2 - mouseX) * 0.22
    fuite_y = height / 2 + (height / 2 - mouseY) * 0.22
    sx = fuite_x + x * echelle
    sy = fuite_y + y * echelle
    return sx, sy, echelle

def ecran_vers_espace(sx, sy, z):
    if z < 12.0: z = 12.0
    focale = 42.0
    echelle = focale / z
    fuite_x = width / 2 + (width / 2 - mouseX) * 0.22
    fuite_y = height / 2 + (height / 2 - mouseY) * 0.22
    x = (sx - fuite_x) / echelle
    y = (sy - fuite_y) / echelle
    return x, y
def dessiner_etoile_mort():
    ex = width * 0.78 + (width / 2 - mouseX) * 0.05
    ey = height * 0.22 + (height / 2 - mouseY) * 0.05
    r = 68
    noStroke()
    for i in range(3, 0, -1):
        fill(30, 60, 110, 14 * i)
        circle(ex, ey, r * 2 + i * 10)
    fill(42, 48, 62)
    stroke(90, 110, 140)
    strokeWeight(1.5)
    circle(ex, ey, r * 2)
    noStroke()
    fill(75, 85, 105)
    arc(ex, ey, r * 1.94, r * 1.94, PI * 0.75, PI * 1.85)
    stroke(20, 24, 34)
    strokeWeight(3)
    line(ex - r + 2, ey, ex + r - 2, ey)
    fill(28, 34, 46)
    stroke(115, 130, 155)
    strokeWeight(1.5)
    circle(ex - 22, ey - 24, 32)
    fill(0, 230, 200)
    noStroke()
    circle(ex - 22, ey - 24, 5)

def dessiner_tranchee_3d():
    global decalage_tranchee
    vitesse_sol = (2.2 if scene == 'TRANCHEE' else 1.1) * vitesse_jeu
    decalage_tranchee = (decalage_tranchee + vitesse_sol) % 15.0

    # Rendu de la tranchee en U (sol + 2 murets bas) du fond (z=105) vers l'avant (z=15)
    pas = 15.0
    for z_base in range(105, 14, -15):
        z1 = z_base - decalage_tranchee
        z2 = z1 + pas
        if z1 < 15.0: z1 = 15.0

        lum = constrain(map(z1, 105, 15, 0.2, 1.0), 0.2, 1.0)
        tr = 255 if scene == 'TRANCHEE' else 0
        tg = 60 if scene == 'TRANCHEE' else 210
        tb = 60 if scene == 'TRANCHEE' else 130

        # Coordonnees du sol (y = +85) et haut des murets (y = +15)
        sg1_x, sg1_y, _ = projeter(-115, 85, z1)
        sd1_x, sd1_y, _ = projeter(115, 85, z1)
        sg2_x, sg2_y, _ = projeter(-115, 85, z2)
        sd2_x, sd2_y, _ = projeter(115, 85, z2)

        mg1_x, mg1_y, _ = projeter(-115, 15, z1)
        md1_x, md1_y, _ = projeter(115, 15, z1)
        mg2_x, mg2_y, _ = projeter(-115, 15, z2)
        md2_x, md2_y, _ = projeter(115, 15, z2)

        # Sol en perspective
        fill(14 * lum, 18 * lum, 28 * lum, 220)
        stroke(tr * lum, tg * lum, tb * lum, 150)
        strokeWeight(1)
        quad(sg1_x, sg1_y, sd1_x, sd1_y, sd2_x, sd2_y, sg2_x, sg2_y)

        # Plaque centrale du sol
        pg1_x, pg1_y, _ = projeter(-55, 85, z1 + 2)
        pd1_x, pd1_y, _ = projeter(55, 85, z1 + 2)
        pg2_x, pg2_y, _ = projeter(-55, 85, z2 - 2)
        pd2_x, pd2_y, _ = projeter(55, 85, z2 - 2)
        fill(24 * lum, 32 * lum, 48 * lum, 200)
        quad(pg1_x, pg1_y, pd1_x, pd1_y, pd2_x, pd2_y, pg2_x, pg2_y)

        # Murets lateraux gauche et droit en perspective
        fill(18 * lum, 24 * lum, 38 * lum, 210)
        quad(sg1_x, sg1_y, mg1_x, mg1_y, mg2_x, mg2_y, sg2_x, sg2_y)
        quad(sd1_x, sd1_y, md1_x, md1_y, md2_x, md2_y, sd2_x, sd2_y)
def dessiner_tie(sx, sy, ec, z, est_vador=False):
    # Taille proportionnelle a l'echelle de perspective (grossit en approchant)
    t = (26 if est_vador else 21) * ec
    if t < 3: return
    lum = constrain(map(z, 100, 15, 0.4, 1.0), 0.4, 1.0)

    push()
    translate(sx, sy)
    if sx < width / 2:
        scale(-1, 1)

    if est_vador:
        for cote in (-1, 1):
            px_ext = cote * t * 1.25
            px_int = cote * t * 0.85
            fill(22 * lum, 24 * lum, 32 * lum)
            stroke(150 * lum, 160 * lum, 180 * lum)
            strokeWeight(max(1, 0.8 * ec))
            quad(px_int, -t * 1.2, px_ext, -t * 0.65, px_ext, t * 0.65, px_int, t * 1.2)
            stroke(255 * lum, 50 * lum, 50 * lum)
            line(px_ext, -t * 0.65, px_ext, t * 0.65)

        fill(65 * lum, 72 * lum, 85 * lum)
        stroke(150 * lum, 160 * lum, 180 * lum)
        rectMode(CENTER)
        rect(-t * 0.65, 0, t * 0.55, t * 0.26)
        rect(t * 0.65, 0, t * 0.55, t * 0.26)
        rectMode(CORNER)

        fill(55 * lum, 62 * lum, 75 * lum)
        ellipse(0, 0, t * 0.95, t * 0.85)
        fill(15, 5, 8)
        stroke(240 * lum, 60 * lum, 60 * lum)
        circle(-t * 0.08, 0, t * 0.48)
    else:
        for cote in (-1, 1):
            px = cote * t * 1.05
            fill(20 * lum, 28 * lum, 40 * lum)
            stroke(130 * lum, 150 * lum, 175 * lum)
            strokeWeight(max(1, 0.7 * ec))
            quad(px, -t * 1.15, px + cote * t * 0.14, -t * 0.92,
                 px + cote * t * 0.14, t * 0.92, px, t * 1.15)
            line(px, -t * 1.15, px, t * 1.15)
            line(px, 0, px + cote * t * 0.14, 0)

        fill(75 * lum, 85 * lum, 100 * lum)
        stroke(150 * lum, 165 * lum, 185 * lum)
        rectMode(CENTER)
        rect(-t * 0.62, 0, t * 0.75, t * 0.22)
        rect(t * 0.62, 0, t * 0.75, t * 0.22)
        rectMode(CORNER)

        fill(62 * lum, 72 * lum, 88 * lum)
        circle(0, 0, t * 0.82)
        cx_v = -t * 0.06
        fill(12, 18, 26)
        stroke(180 * lum, 200 * lum, 220 * lum)
        circle(cx_v, 0, t * 0.48)
        fill(0, 230 * lum, 255 * lum)
        noStroke()
        circle(cx_v - t * 0.06, -t * 0.06, t * 0.10)
    pop()

def dessiner_tir_ennemi(sx, sy, ec):
    # Grossit clairement de loin (petit point) a pres (grosse boule)
    rayon = constrain(8.5 * ec, 4, 38)
    noStroke()
    fill(30, 255, 60, 45)
    circle(sx, sy, rayon * 2.2)
    noFill()
    stroke(100, 255, 120, 170)
    strokeWeight(max(1, 0.7 * ec))
    circle(sx, sy, rayon * 1.5)
    noStroke()
    fill(50, 255, 80, 235)
    circle(sx, sy, rayon * 1.1)
    fill(245, 255, 245)
    circle(sx, sy, rayon * 0.5)
def dessiner_cockpit_et_radar():
    global recul_canons
    recul = recul_canons * 14
    recul_canons *= 0.78

    stroke(140, 155, 175)
    strokeWeight(4)
    line(-10, 45 - recul, 55 - recul, 65 - recul)
    line(width + 10, 45 - recul, width - 55 + recul, 65 - recul)
    line(-10, height - 35 + recul, 75 - recul, height - 75 + recul)
    line(width + 10, height - 35 + recul, width - 75 + recul, height - 75 + recul)

    fill(255, 50, 50)
    noStroke()
    circle(55 - recul, 65 - recul, 7)
    circle(width - 55 + recul, 65 - recul, 7)
    circle(75 - recul, height - 75 + recul, 8)
    circle(width - 75 + recul, height - 75 + recul, 8)

    stroke(35, 42, 55, 220)
    strokeWeight(7)
    line(0, 110, 95, 0)
    line(width, 110, width - 95, 0)
    line(0, height - 115, 115, height)
    line(width, height - 115, width - 115, height)

    fill(16, 20, 30, 240)
    stroke(70, 85, 105)
    strokeWeight(2)
    quad(170, height, 205, height - 68, width - 205, height - 68, width - 170, height)

    rx, ry = width / 2, height - 34
    fill(5, 25, 20)
    stroke(0, 220, 160)
    strokeWeight(1.5)
    circle(rx, ry, 56)
    line(rx - 28, ry, rx + 28, ry)
    line(rx, ry - 28, rx, ry + 28)

    noStroke()
    fill(0, 255, 120)
    for tie in tie_fighters:
        px = rx + map(tie[0], -95, 95, -24, 24)
        py = ry + map(tie[2], 100, 12, -24, 24)
        circle(px, py, 5)
    if scene == 'VADOR':
        fill(255, 60, 60)
        circle(rx + map(vador['x'], -95, 95, -24, 24), ry + map(vador['z'], 100, 12, -24, 24), 7)
    fill(255, 230, 0)
    for te in tirs_ennemis:
        px = rx + map(te[0], -95, 95, -24, 24)
        py = ry + map(te[2], 100, 12, -24, 24)
        circle(px, py, 4)

def creer_explosion(x, y, nb=18, couleur=(255, 180, 0)):
    for _ in range(nb):
        explosions.append([x, y, random.uniform(-7, 7), random.uniform(-7, 7), 255, couleur])

def lancer_tir_ennemi(x_depart, y_depart, z_depart):
    cible_x = random.uniform(-18, 18)
    cible_y = random.uniform(-12, 12)
    vz = 0.75 * vitesse_jeu
    duree = (z_depart - 12.0) / vz
    if duree < 5: duree = 5
    vx = (cible_x - x_depart) / duree
    vy = (cible_y - y_depart) / duree
    tirs_ennemis.append([x_depart, y_depart, z_depart, vx, vy, vz])

def tirer_laser_3d(cible_sx, cible_sy):
    x_fin, y_fin = ecran_vers_espace(cible_sx, cible_sy, 100.0)
    z_depart = 14.0
    z_fin = 100.0
    vz = 4.2
    duree = (z_fin - z_depart) / vz
    vx = x_fin / duree
    vy = y_fin / duree
    lasers.append([0.0, 0.0, z_depart, vx, vy, vz])

def reinitialiser_jeu(nouvelle_scene='TIE'):
    global score, kills, bouclier, scene, angle_cam, vitesse_rot_cam, secousse_cam
    tie_fighters.clear()
    lasers.clear()
    torpilles.clear()
    tirs_ennemis.clear()
    explosions.clear()
    vador['hp'] = vador['max_hp']
    conduit['z'] = 100.0
    score = 0
    kills = 0
    bouclier = 100
    angle_cam = 0.0
    vitesse_rot_cam = 0.0
    secousse_cam = 0.0
    scene = nouvelle_scene

def setup():
    createCanvas(640, 480)
    noCursor()
    etoiles.clear()
    for _ in range(80):
        etoiles.append([random.uniform(-220, 220), random.uniform(-160, 160), random.uniform(15, 100)])
def draw():
    global score, kills, bouclier, scene, flash_degat
    global angle_cam, vitesse_rot_cam, secousse_cam

    push()
    if abs(angle_cam) > 0.001 or abs(vitesse_rot_cam) > 0.001 or secousse_cam > 0.1:
        vitesse_rot_cam += -angle_cam * 0.12
        vitesse_rot_cam *= 0.82
        angle_cam += vitesse_rot_cam
        secousse_cam *= 0.85
        translate(width / 2 + random.uniform(-secousse_cam, secousse_cam), height / 2 + random.uniform(-secousse_cam, secousse_cam))
        rotate(angle_cam)
        translate(-width / 2, -height / 2)

    background(4, 6, 18)
    dessiner_etoile_mort()

    stroke(255)
    for e in etoiles:
        e[2] -= (1.5 if scene == 'TRANCHEE' else 0.9) * vitesse_jeu
        if e[2] <= 15:
            e[0] = random.uniform(-220, 220)
            e[1] = random.uniform(-160, 160)
            e[2] = 100
        sx, sy, ec = projeter(e[0], e[1], e[2])
        strokeWeight(constrain(ec * 1.1, 1, 3))
        point(sx, sy)

    if scene == 'TITRE':
        pop()
        fill(0, 0, 0, 120)
        noStroke()
        rect(0, 0, width, height)
        dessiner_tie(width / 2 - 175, height / 2 - 115, 1.5, 30, est_vador=False)
        dessiner_tie(width / 2 + 175, height / 2 - 115, 1.5, 30, est_vador=True)

        textAlign(CENTER, CENTER)
        fill(255, 220, 0)
        textSize(32)
        text('STAR VECTOR TRENCH', width / 2, height / 2 - 115)

        fill(255)
        textSize(16)
        text('CHOISISSEZ LA RAPIDITE DU JEU :', width / 2, height / 2 - 30)

        options = [('LENT', 0.35, width / 2 - 150), ('NORMAL', 0.70, width / 2), ('RAPIDE', 1.20, width / 2 + 150)]
        rectMode(CENTER)
        for label, val, bx in options:
            survole = abs(mouseX - bx) < 60 and abs(mouseY - (height / 2 + 25)) < 22
            stroke(0, 255, 220) if survole else stroke(255, 220, 0)
            strokeWeight(2.5 if survole else 1.5)
            fill(0, 180, 180, 120) if survole else fill(20, 20, 40, 200)
            rect(bx, height / 2 + 25, 120, 44, 8)
            noStroke()
            fill(255)
            textSize(16)
            text(label, bx, height / 2 + 25)
        rectMode(CORNER)

        stroke(255, 220, 0)
        strokeWeight(2)
        noFill()
        circle(mouseX, mouseY, 20)
        return

    dessiner_tranchee_3d()
    if scene == 'GAMEOVER':
        pop()
        fill(0, 0, 0, 160)
        noStroke()
        rect(0, 0, width, height)
        fill(255, 40, 40)
        textAlign(CENTER, CENTER)
        textSize(38)
        text('X-WING DETRUIT', width / 2, height / 2 - 35)
        fill(255, 220, 0)
        textSize(22)
        text(f'SCORE FINAL : {score}', width / 2, height / 2 + 15)
        fill(255)
        textSize(16)
        text('Cliquez pour revenir au menu', width / 2, height / 2 + 65)
        return

    if scene == 'TIE':
        if len(tie_fighters) < 3 and random.random() < 0.03 * vitesse_jeu:
            tie_fighters.append([random.uniform(-65, 65), random.uniform(-45, 25), 98.0, random.uniform(-0.55, 0.55) * vitesse_jeu, random.uniform(-0.35, 0.35) * vitesse_jeu, False])
        for tie in sorted(tie_fighters, key=lambda item: item[2], reverse=True):
            tie[0] += tie[3]
            tie[1] += tie[4]
            tie[2] -= 0.55 * vitesse_jeu
            if abs(tie[0]) > 75: tie[3] *= -1
            if tie[1] < -55 or tie[1] > 35: tie[4] *= -1
            sx, sy, ec = projeter(tie[0], tie[1], tie[2])
            dessiner_tie(sx, sy, ec, tie[2], est_vador=False)
            if tie[2] < 65 and not tie[5]:
                lancer_tir_ennemi(tie[0], tie[1], tie[2])
                tie[5] = True
            if tie[2] <= 12.5 and tie in tie_fighters:
                tie_fighters.remove(tie)
        if kills >= 10:
            tie_fighters.clear()
            scene = 'VADOR'

    elif scene == 'VADOR':
        vador['x'] += vador['vx'] * vitesse_jeu
        vador['y'] += vador['vy'] * vitesse_jeu
        vador['z'] = 52 + sin(frameCount * 0.035 * vitesse_jeu) * 28
        if abs(vador['x']) > 72: vador['vx'] *= -1
        if vador['y'] < -50 or vador['y'] > 30: vador['vy'] *= -1
        sx, sy, ec = projeter(vador['x'], vador['y'], vador['z'])
        dessiner_tie(sx, sy, ec, vador['z'], est_vador=True)

        noStroke()
        fill(80, 0, 0)
        rect(width / 2 - 120, 48, 240, 10)
        fill(255, 50, 50)
        rect(width / 2 - 120, 48, 240 * (vador['hp'] / vador['max_hp']), 10)
        fill(255, 220, 0)
        textAlign(CENTER, TOP)
        textSize(14)
        text('BOSS : TIE ADVANCED X1 DE DARK VADOR', width / 2, 62)

        vador['cooldown'] -= vitesse_jeu
        if vador['cooldown'] <= 0:
            lancer_tir_ennemi(vador['x'], vador['y'], vador['z'])
            vador['cooldown'] = 65

    elif scene == 'TRANCHEE':
        conduit['z'] -= 0.35 * vitesse_jeu
        conduit['x'] += conduit['vx'] * vitesse_jeu
        if abs(conduit['x']) > 55: conduit['vx'] *= -1
        if conduit['z'] < 16: conduit['z'] = 98.0
        sx, sy, ec = projeter(conduit['x'], conduit['y'], conduit['z'])
        taille_puit = 18 * ec
        stroke(255, 220, 0)
        strokeWeight(2.5)
        fill(255, 100, 0, 90)
        rectMode(CENTER)
        rect(sx, sy, taille_puit * 1.6, taille_puit)
        stroke(0, 255, 255)
        fill(0, 255, 255, 140)
        circle(sx, sy, taille_puit * 0.7)
        rectMode(CORNER)
        fill(255, 220, 0)
        noStroke()
        textAlign(CENTER, TOP)
        textSize(16)
        text('TIREZ LA TORPILLE A PROTONS DANS LE CONDUIT !', width / 2, 48)

    elif scene == 'VICTOIRE':
        if frameCount % 12 == 0:
            creer_explosion(random.uniform(100, width - 100), random.uniform(80, height - 80), 25, (255, random.randint(100, 255), 0))
        fill(255, 220, 0)
        noStroke()
        textAlign(CENTER, CENTER)
        textSize(34)
        text('ETOILE DE LA MORT DETRUITE !', width / 2, height / 2 - 35)
        fill(0, 255, 220)
        textSize(22)
        text(f'SCORE FINAL : {score}', width / 2, height / 2 + 15)
        fill(255)
        textSize(16)
        text('Cliquez pour revenir au menu', width / 2, height / 2 + 65)
    for te in tirs_ennemis[:]:
        te[0] += te[3]
        te[1] += te[4]
        te[2] -= te[5]
        sx, sy, ec = projeter(te[0], te[1], te[2])
        dessiner_tir_ennemi(sx, sy, ec)
        if te[2] <= 12.5:
            bouclier -= 20
            flash_degat = 14
            vitesse_rot_cam = random.choice([-0.22, 0.22])
            secousse_cam = 16.0
            jouer_son('degat')
            if bouclier <= 0:
                bouclier = 0
                jouer_son('explosion')
                scene = 'GAMEOVER'
            tirs_ennemis.remove(te)

    for l in lasers[:]:
        z_av = l[2]
        l[0] += l[3]
        l[1] += l[4]
        l[2] += l[5]
        z_ap = l[2]

        _, _, ec_t = projeter(l[0], l[1], z_ap)
        coins = [(-65, -45), (65, -45), (-65, 45), (65, 45)]
        stroke(255, 45, 45)
        strokeWeight(constrain(2.5 * ec_t, 1.5, 4.5))
        for cx, cy in coins:
            px1, py1, _ = projeter(l[0] + cx * (14 / z_ap), l[1] + cy * (14 / z_ap), z_ap)
            px2, py2, _ = projeter(l[0] - l[3] + cx * (14 / max(14.0, z_av)), l[1] - l[4] + cy * (14 / max(14.0, z_av)), max(14.0, z_av))
            line(px1, py1, px2, py2)

        touche = False
        for te in tirs_ennemis[:]:
            if abs(te[2] - z_ap) < 10.0 and dist(l[0], l[1], te[0], te[1]) < 14.0:
                sx, sy, _ = projeter(te[0], te[1], te[2])
                creer_explosion(sx, sy, 22, (50, 255, 50))
                jouer_son('intercept')
                tirs_ennemis.remove(te)
                score += 50
                touche = True
                break

        if not touche:
            if scene == 'TIE':
                for tie in tie_fighters[:]:
                    if abs(tie[2] - z_ap) < 10.0 and dist(l[0], l[1], tie[0], tie[1]) < 16.0:
                        sx, sy, _ = projeter(tie[0], tie[1], tie[2])
                        creer_explosion(sx, sy)
                        jouer_son('explosion')
                        tie_fighters.remove(tie)
                        kills += 1
                        score += 100
                        touche = True
                        break
            elif scene == 'VADOR':
                if abs(vador['z'] - z_ap) < 12.0 and dist(l[0], l[1], vador['x'], vador['y']) < 19.0:
                    sx, sy, _ = projeter(vador['x'], vador['y'], vador['z'])
                    creer_explosion(sx, sy, 12, (255, 80, 80))
                    jouer_son('explosion')
                    vador['hp'] -= 1
                    score += 250
                    touche = True
                    if vador['hp'] <= 0:
                        creer_explosion(sx, sy, 45, (255, 220, 0))
                        tirs_ennemis.clear()
                        scene = 'TRANCHEE'

        if touche or z_ap > 105.0:
            lasers.remove(l)

    for tp in torpilles[:]:
        tp[2] += 0.07
        t = tp[2]
        fill(0, 255, 255)
        stroke(255)
        strokeWeight(2)
        circle(lerp(width / 2, tp[0], t), lerp(height - 35, tp[1], t), 18 * (1 - t * 0.6))
        if t >= 0.92:
            sx, sy, ec = projeter(conduit['x'], conduit['y'], conduit['z'])
            if dist(tp[0], tp[1], sx, sy) < max(30, 24 * ec):
                creer_explosion(sx, sy, 60, (0, 255, 255))
                jouer_son('victoire')
                score += 5000
                scene = 'VICTOIRE'
            torpilles.remove(tp)

    for ex in explosions[:]:
        stroke(ex[5][0], ex[5][1], ex[5][2], ex[4])
        strokeWeight(2)
        line(ex[0], ex[1], ex[0] - ex[2] * 2, ex[1] - ex[3] * 2)
        ex[0] += ex[2]
        ex[1] += ex[3]
        ex[4] -= 14
        if ex[4] <= 0:
            explosions.remove(ex)

    dessiner_cockpit_et_radar()
    pop()

    if flash_degat > 0:
        noStroke()
        fill(255, 0, 0, flash_degat * 14)
        rect(0, 0, width, height)
        flash_degat -= 1

    vx = constrain(mouseX, 30, width - 30)
    vy = constrain(mouseY, 30, height - 30)
    stroke(0, 255, 255) if scene == 'TRANCHEE' else stroke(255, 220, 0)
    strokeWeight(2)
    noFill()
    rectMode(CENTER)
    rect(vx, vy, 38, 28)
    line(vx - 28, vy, vx - 12, vy)
    line(vx + 12, vy, vx + 28, vy)
    line(vx, vy - 22, vx, vy - 8)
    line(vx, vy + 8, vx, vy + 22)
    rectMode(CORNER)

    noStroke()
    fill(255, 220, 0)
    textSize(16)
    textAlign(LEFT, TOP)
    text(f'SCORE : {score}', 15, 15)
    textAlign(CENTER, TOP)
    if scene == 'TIE':
        fill(0, 255, 120)
        text(f'TIE DETRUITS : {kills} / 10', width / 2, 15)
    textAlign(RIGHT, TOP)
    fill(0, 220, 255) if bouclier > 40 else fill(255, 50, 50)
    text(f'BOUCLIERS : {bouclier}%', width - 15, 15)

def mousePressed():
    global scene, vitesse_jeu, recul_canons
    if scene == 'TITRE':
        options = [(0.35, width / 2 - 150), (0.70, width / 2), (1.20, width / 2 + 150)]
        for val, bx in options:
            if abs(mouseX - bx) < 60 and abs(mouseY - (height / 2 + 25)) < 22:
                vitesse_jeu = val
                jouer_son('laser')
                reinitialiser_jeu('TIE')
                return
    elif scene in ('VICTOIRE', 'GAMEOVER'):
        jouer_son('laser')
        scene = 'TITRE'
    elif scene == 'TRANCHEE':
        recul_canons = 1.0
        jouer_son('torpille')
        torpilles.append([mouseX, mouseY, 0.0])
    else:
        recul_canons = 1.0
        jouer_son('laser')
        tirer_laser_3d(mouseX, mouseY)

run()
