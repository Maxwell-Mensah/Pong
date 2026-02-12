import pygame
import sys
import random
import math

# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------
pygame.init()
pygame.mixer.init()

LARGEUR, HAUTEUR = 900, 650
ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("NEON PONG")
horloge = pygame.time.Clock()

# ---------------------------------------------------------------------------
# Couleurs néon
# ---------------------------------------------------------------------------
NOIR        = (5, 5, 15)
BLANC       = (255, 255, 255)
CYAN        = (0, 255, 255)
MAGENTA     = (255, 0, 255)
JAUNE       = (255, 255, 0)
VERT        = (0, 255, 128)
ROUGE       = (255, 60, 60)
ORANGE      = (255, 165, 0)
BLEU_FONCE  = (15, 15, 40)
GRIS        = (80, 80, 100)

# ---------------------------------------------------------------------------
# Polices
# ---------------------------------------------------------------------------
police_grande = pygame.font.Font(None, 80)
police_moyenne = pygame.font.Font(None, 50)
police_petite = pygame.font.Font(None, 36)
police_mini   = pygame.font.Font(None, 28)

# ---------------------------------------------------------------------------
# Sons
# ---------------------------------------------------------------------------
son_rebond  = pygame.mixer.Sound("all_sounds/Bfxr/Pickup1.wav")
son_mur     = pygame.mixer.Sound("all_sounds/Bfxr/Pickup.wav")
son_score   = pygame.mixer.Sound("all_sounds/Bfxr/PowerUp.wav")
son_defaite = pygame.mixer.Sound("all_sounds/Bfxr/Boom.wav")
son_rebond.set_volume(0.5)
son_mur.set_volume(0.5)
son_score.set_volume(0.7)
son_defaite.set_volume(0.7)

# ---------------------------------------------------------------------------
# Constantes de jeu
# ---------------------------------------------------------------------------
R_LARGEUR, R_HAUTEUR_DEFAUT = 12, 110
VITESSE_RAQUETTE = 8
VITESSE_BALLE_INIT = 6
BALLE_TAILLE = 16
SCORE_MAX = 7

# ---------------------------------------------------------------------------
# Particules
# ---------------------------------------------------------------------------
particules = []

def creer_particules(x, y, couleur, nb=12, vitesse=4):
    for _ in range(nb):
        angle = random.uniform(0, 2 * math.pi)
        v = random.uniform(1, vitesse)
        particules.append({
            "x": x, "y": y,
            "vx": math.cos(angle) * v,
            "vy": math.sin(angle) * v,
            "vie": random.randint(15, 35),
            "couleur": couleur,
            "taille": random.uniform(2, 5)
        })

def maj_particules():
    for p in particules[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["vie"] -= 1
        p["taille"] *= 0.96
        if p["vie"] <= 0:
            particules.remove(p)

def dessiner_particules(surface, offset_x=0, offset_y=0):
    for p in particules:
        alpha = max(0, min(255, int(255 * p["vie"] / 35)))
        c = p["couleur"]
        couleur = (c[0], c[1], c[2])
        pygame.draw.circle(surface, couleur,
                           (int(p["x"]) + offset_x, int(p["y"]) + offset_y),
                           max(1, int(p["taille"])))

# ---------------------------------------------------------------------------
# Traînée de la balle
# ---------------------------------------------------------------------------
trainee = []
MAX_TRAINEE = 12

def maj_trainee(bx, by):
    trainee.append((bx, by))
    if len(trainee) > MAX_TRAINEE:
        trainee.pop(0)

def dessiner_trainee(surface, couleur, offset_x=0, offset_y=0):
    for i, (tx, ty) in enumerate(trainee):
        alpha_ratio = (i + 1) / len(trainee) if trainee else 1
        r = max(2, int(BALLE_TAILLE * 0.5 * alpha_ratio))
        c = (int(couleur[0] * alpha_ratio * 0.5),
             int(couleur[1] * alpha_ratio * 0.5),
             int(couleur[2] * alpha_ratio * 0.5))
        pygame.draw.circle(surface, c, (int(tx) + offset_x, int(ty) + offset_y), r)

# ---------------------------------------------------------------------------
# Power-ups
# ---------------------------------------------------------------------------
POWERUP_TYPES = ["speed_up", "big_paddle", "small_enemy", "multi_ball"]
POWERUP_COULEURS = {
    "speed_up": ROUGE,
    "big_paddle": VERT,
    "small_enemy": ORANGE,
    "multi_ball": JAUNE,
}
POWERUP_LABELS = {
    "speed_up": "TURBO",
    "big_paddle": "GRAND",
    "small_enemy": "MINI",
    "multi_ball": "x2",
}

class PowerUp:
    def __init__(self):
        self.rect = pygame.Rect(
            random.randint(LARGEUR // 4, 3 * LARGEUR // 4),
            random.randint(60, HAUTEUR - 60),
            24, 24
        )
        self.type = random.choice(POWERUP_TYPES)
        self.couleur = POWERUP_COULEURS[self.type]
        self.timer = 0
        self.pulse = 0

    def dessiner(self, surface, offset_x=0, offset_y=0):
        self.pulse += 0.08
        rayon = 14 + int(3 * math.sin(self.pulse))
        glow_r = rayon + 6
        glow_c = (self.couleur[0] // 4, self.couleur[1] // 4, self.couleur[2] // 4)
        pygame.draw.circle(surface, glow_c,
                           (self.rect.centerx + offset_x, self.rect.centery + offset_y), glow_r)
        pygame.draw.circle(surface, self.couleur,
                           (self.rect.centerx + offset_x, self.rect.centery + offset_y), rayon)
        label = police_mini.render(POWERUP_LABELS[self.type], True, NOIR)
        surface.blit(label, (self.rect.centerx - label.get_width() // 2 + offset_x,
                             self.rect.centery - label.get_height() // 2 + offset_y))

# ---------------------------------------------------------------------------
# Balles supplémentaires (multi-balle)
# ---------------------------------------------------------------------------
class BalleSup:
    def __init__(self, x, y, vx, vy):
        self.rect = pygame.Rect(x - BALLE_TAILLE // 2, y - BALLE_TAILLE // 2,
                                BALLE_TAILLE * 2, BALLE_TAILLE * 2)
        self.vx = vx
        self.vy = vy
        self.vie = 300  # frames

    def maj(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if self.rect.top <= 0 or self.rect.bottom >= HAUTEUR:
            self.vy *= -1
        self.vie -= 1

# ---------------------------------------------------------------------------
# Screen shake
# ---------------------------------------------------------------------------
shake_intensite = 0
shake_duree = 0

def declencher_shake(intensite=8, duree=10):
    global shake_intensite, shake_duree
    shake_intensite = intensite
    shake_duree = duree

def obtenir_shake_offset():
    global shake_intensite, shake_duree
    if shake_duree > 0:
        shake_duree -= 1
        ox = random.randint(-int(shake_intensite), int(shake_intensite))
        oy = random.randint(-int(shake_intensite), int(shake_intensite))
        shake_intensite *= 0.85
        return ox, oy
    return 0, 0

# ---------------------------------------------------------------------------
# Flash d'écran
# ---------------------------------------------------------------------------
flash_alpha = 0

def declencher_flash():
    global flash_alpha
    flash_alpha = 120

def dessiner_flash(surface):
    global flash_alpha
    if flash_alpha > 0:
        s = pygame.Surface((LARGEUR, HAUTEUR))
        s.fill(BLANC)
        s.set_alpha(int(flash_alpha))
        surface.blit(s, (0, 0))
        flash_alpha *= 0.8
        if flash_alpha < 2:
            flash_alpha = 0

# ---------------------------------------------------------------------------
# Dessin du terrain
# ---------------------------------------------------------------------------
def dessiner_terrain(surface, offset_x=0, offset_y=0):
    # Ligne centrale pointillée
    for y in range(0, HAUTEUR, 30):
        pygame.draw.rect(surface, GRIS,
                         (LARGEUR // 2 - 2 + offset_x, y + offset_y, 4, 15))
    # Cercle central
    pygame.draw.circle(surface, GRIS, (LARGEUR // 2 + offset_x, HAUTEUR // 2 + offset_y), 60, 2)
    # Bordures haut/bas
    pygame.draw.line(surface, GRIS, (0 + offset_x, 2 + offset_y),
                     (LARGEUR + offset_x, 2 + offset_y), 2)
    pygame.draw.line(surface, GRIS, (0 + offset_x, HAUTEUR - 2 + offset_y),
                     (LARGEUR + offset_x, HAUTEUR - 2 + offset_y), 2)

# ---------------------------------------------------------------------------
# Dessin d'une raquette avec glow
# ---------------------------------------------------------------------------
def dessiner_raquette(surface, rect, couleur, offset_x=0, offset_y=0):
    # Glow
    glow_rect = rect.inflate(10, 10)
    glow_c = (couleur[0] // 5, couleur[1] // 5, couleur[2] // 5)
    pygame.draw.rect(surface, glow_c,
                     glow_rect.move(offset_x, offset_y), border_radius=6)
    # Raquette
    pygame.draw.rect(surface, couleur,
                     rect.move(offset_x, offset_y), border_radius=4)

# ---------------------------------------------------------------------------
# Dessin de la balle avec glow
# ---------------------------------------------------------------------------
def dessiner_balle(surface, rect, couleur, offset_x=0, offset_y=0):
    cx, cy = rect.centerx + offset_x, rect.centery + offset_y
    # Glow
    glow_c = (couleur[0] // 4, couleur[1] // 4, couleur[2] // 4)
    pygame.draw.circle(surface, glow_c, (cx, cy), BALLE_TAILLE + 8)
    pygame.draw.circle(surface, couleur, (cx, cy), BALLE_TAILLE)
    # Reflet
    pygame.draw.circle(surface, BLANC, (cx - 3, cy - 3), max(1, BALLE_TAILLE // 3))

# ---------------------------------------------------------------------------
# Compte à rebours
# ---------------------------------------------------------------------------
def compte_a_rebours():
    for i in range(3, 0, -1):
        ecran.fill(NOIR)
        dessiner_terrain(ecran)
        dessiner_raquette(ecran, joueur, CYAN)
        dessiner_raquette(ecran, adversaire, MAGENTA)
        texte = police_grande.render(str(i), True, BLANC)
        ecran.blit(texte, (LARGEUR // 2 - texte.get_width() // 2,
                           HAUTEUR // 2 - texte.get_height() // 2))
        pygame.display.flip()
        pygame.time.wait(600)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    # "GO!"
    ecran.fill(NOIR)
    dessiner_terrain(ecran)
    dessiner_raquette(ecran, joueur, CYAN)
    dessiner_raquette(ecran, adversaire, MAGENTA)
    texte = police_grande.render("GO!", True, VERT)
    ecran.blit(texte, (LARGEUR // 2 - texte.get_width() // 2,
                       HAUTEUR // 2 - texte.get_height() // 2))
    pygame.display.flip()
    pygame.time.wait(400)

# ---------------------------------------------------------------------------
# Écran titre / Menu
# ---------------------------------------------------------------------------
def ecran_titre():
    difficulte = 1  # 0=facile, 1=moyen, 2=difficile
    mode = 0        # 0=vs IA, 1=2 joueurs
    selection = 0   # 0=difficulté, 1=mode, 2=jouer

    noms_diff = ["FACILE", "MOYEN", "DIFFICILE"]
    couleurs_diff = [VERT, JAUNE, ROUGE]
    noms_mode = ["VS IA", "2 JOUEURS"]

    pulse = 0
    while True:
        pulse += 0.04
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selection = (selection - 1) % 3
                elif event.key == pygame.K_DOWN:
                    selection = (selection + 1) % 3
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    if selection == 0:
                        difficulte = (difficulte + (1 if event.key == pygame.K_RIGHT else -1)) % 3
                    elif selection == 1:
                        mode = 1 - mode
                elif event.key == pygame.K_RETURN:
                    if selection == 2:
                        return difficulte, mode

        ecran.fill(NOIR)

        # Titre
        titre = police_grande.render("NEON PONG", True, CYAN)
        ecran.blit(titre, (LARGEUR // 2 - titre.get_width() // 2, 80))

        # Sous-titre pulsant
        st_alpha = int(128 + 127 * math.sin(pulse))
        sous_titre = police_petite.render("Un classique revisité", True,
                                          (st_alpha // 2, st_alpha, st_alpha))
        ecran.blit(sous_titre, (LARGEUR // 2 - sous_titre.get_width() // 2, 160))

        # Options
        y_base = 260
        espacement = 70

        # Difficulté
        fleche = "> " if selection == 0 else "  "
        c = couleurs_diff[difficulte] if selection == 0 else BLANC
        txt = police_moyenne.render(f"{fleche}Difficulté: < {noms_diff[difficulte]} >", True, c)
        ecran.blit(txt, (LARGEUR // 2 - txt.get_width() // 2, y_base))

        # Mode
        fleche = "> " if selection == 1 else "  "
        c = CYAN if selection == 1 else BLANC
        txt = police_moyenne.render(f"{fleche}Mode: < {noms_mode[mode]} >", True, c)
        ecran.blit(txt, (LARGEUR // 2 - txt.get_width() // 2, y_base + espacement))

        # Jouer
        fleche = "> " if selection == 2 else "  "
        jouer_pulse = int(200 + 55 * math.sin(pulse * 3)) if selection == 2 else 200
        c = (jouer_pulse, jouer_pulse, jouer_pulse) if selection == 2 else GRIS
        txt = police_moyenne.render(f"{fleche}JOUER", True, c)
        ecran.blit(txt, (LARGEUR // 2 - txt.get_width() // 2, y_base + espacement * 2))

        # Contrôles
        ctrl1 = police_mini.render("Joueur 1 (gauche): Z / S", True, GRIS)
        ctrl2 = police_mini.render("Joueur 2 / IA (droite): Flèches Haut / Bas", True, GRIS)
        nav = police_mini.render("Navigation: Flèches + Entrée", True, GRIS)
        ecran.blit(ctrl1, (LARGEUR // 2 - ctrl1.get_width() // 2, HAUTEUR - 120))
        ecran.blit(ctrl2, (LARGEUR // 2 - ctrl2.get_width() // 2, HAUTEUR - 90))
        ecran.blit(nav, (LARGEUR // 2 - nav.get_width() // 2, HAUTEUR - 55))

        # Balles décoratives
        for i in range(5):
            bx = int(LARGEUR // 2 + 300 * math.cos(pulse + i * 1.25))
            by = int(HAUTEUR // 2 + 200 * math.sin(pulse * 0.7 + i * 1.25))
            pygame.draw.circle(ecran, MAGENTA, (bx, by), 6)

        pygame.display.flip()
        horloge.tick(60)

# ---------------------------------------------------------------------------
# Écran de fin
# ---------------------------------------------------------------------------
def ecran_fin(gagnant_texte, couleur_gagnant):
    pulse = 0
    while True:
        pulse += 0.05
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return True   # Rejouer
                if event.key == pygame.K_ESCAPE:
                    return False  # Quitter

        ecran.fill(NOIR)

        # Texte gagnant
        taille_pulse = int(80 + 10 * math.sin(pulse * 2))
        font_win = pygame.font.Font(None, taille_pulse)
        txt = font_win.render(gagnant_texte, True, couleur_gagnant)
        ecran.blit(txt, (LARGEUR // 2 - txt.get_width() // 2,
                         HAUTEUR // 2 - 80))

        # Options
        r = police_petite.render("Appuyez sur ENTRÉE pour rejouer", True, BLANC)
        q = police_petite.render("Appuyez sur ÉCHAP pour quitter", True, GRIS)
        ecran.blit(r, (LARGEUR // 2 - r.get_width() // 2, HAUTEUR // 2 + 30))
        ecran.blit(q, (LARGEUR // 2 - q.get_width() // 2, HAUTEUR // 2 + 70))

        # Particules festives
        if random.random() < 0.3:
            creer_particules(random.randint(100, LARGEUR - 100),
                             random.randint(100, HAUTEUR - 100),
                             couleur_gagnant, nb=3, vitesse=2)
        maj_particules()
        dessiner_particules(ecran)

        pygame.display.flip()
        horloge.tick(60)

# ---------------------------------------------------------------------------
# Boucle de jeu principale
# ---------------------------------------------------------------------------
def jeu(difficulte, mode_2j):
    global flash_alpha, shake_intensite, shake_duree

    # Paramètres IA selon difficulté
    ia_vitesse_offset = [3, 2, 0.5][difficulte]
    ia_marge = [40, 25, 10][difficulte]

    # Raquettes
    r_hauteur_j = R_HAUTEUR_DEFAUT
    r_hauteur_a = R_HAUTEUR_DEFAUT
    joueur = pygame.Rect(40, HAUTEUR // 2 - r_hauteur_j // 2, R_LARGEUR, r_hauteur_j)
    adversaire = pygame.Rect(LARGEUR - 40 - R_LARGEUR, HAUTEUR // 2 - r_hauteur_a // 2,
                             R_LARGEUR, r_hauteur_a)

    # Balle
    balle = pygame.Rect(LARGEUR // 2 - BALLE_TAILLE, HAUTEUR // 2 - BALLE_TAILLE,
                         BALLE_TAILLE * 2, BALLE_TAILLE * 2)
    vb_x = VITESSE_BALLE_INIT * random.choice([-1, 1])
    vb_y = VITESSE_BALLE_INIT * random.uniform(-0.6, 0.6)

    score_j = 0
    score_a = 0

    # Power-ups
    powerups = []
    powerup_timer = random.randint(300, 600)
    effets_actifs = {}  # type -> frames restantes

    # Balles supplémentaires
    balles_sup = []

    # Traînée & particules
    trainee.clear()
    particules.clear()

    # Couleur balle
    couleur_balle = BLANC

    # Combo
    combo = 0
    combo_timer = 0

    flash_alpha = 0
    shake_intensite = 0
    shake_duree = 0

    # Compte à rebours initial
    # (on passe joueur/adversaire pour le dessin)
    # Petit hack : on utilise les variables locales
    def dessiner_etat_base():
        ecran.fill(NOIR)
        dessiner_terrain(ecran)
        dessiner_raquette(ecran, joueur, CYAN)
        dessiner_raquette(ecran, adversaire, MAGENTA)

    for i in range(3, 0, -1):
        dessiner_etat_base()
        texte = police_grande.render(str(i), True, BLANC)
        ecran.blit(texte, (LARGEUR // 2 - texte.get_width() // 2,
                           HAUTEUR // 2 - texte.get_height() // 2))
        pygame.display.flip()
        pygame.time.wait(550)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    dessiner_etat_base()
    texte = police_grande.render("GO!", True, VERT)
    ecran.blit(texte, (LARGEUR // 2 - texte.get_width() // 2,
                       HAUTEUR // 2 - texte.get_height() // 2))
    pygame.display.flip()
    pygame.time.wait(350)

    def reinitialiser_balle(direction):
        nonlocal vb_x, vb_y, couleur_balle
        balle.center = (LARGEUR // 2, HAUTEUR // 2)
        vb_x = VITESSE_BALLE_INIT * direction
        vb_y = VITESSE_BALLE_INIT * random.uniform(-0.5, 0.5)
        couleur_balle = BLANC
        trainee.clear()

    # -----------------------------------------------------------------------
    # Boucle
    # -----------------------------------------------------------------------
    while True:
        dt = horloge.tick(60) / 16.67  # normalisation ~1.0 à 60fps

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None  # retour menu

        touches = pygame.key.get_pressed()

        # --- Mouvement Joueur 1 (gauche) : Z / S ---
        if touches[pygame.K_z] and joueur.top > 0:
            joueur.y -= VITESSE_RAQUETTE
        if touches[pygame.K_s] and joueur.bottom < HAUTEUR:
            joueur.y += VITESSE_RAQUETTE

        # --- Mouvement Joueur 2 / IA (droite) : Flèches ---
        if mode_2j:
            if touches[pygame.K_UP] and adversaire.top > 0:
                adversaire.y -= VITESSE_RAQUETTE
            if touches[pygame.K_DOWN] and adversaire.bottom < HAUTEUR:
                adversaire.y += VITESSE_RAQUETTE
        else:
            # IA
            vitesse_ia = VITESSE_RAQUETTE - ia_vitesse_offset
            if abs(adversaire.centery - balle.centery) > ia_marge:
                if adversaire.centery < balle.centery:
                    adversaire.y += vitesse_ia
                else:
                    adversaire.y -= vitesse_ia

        # Clamp raquettes
        joueur.clamp_ip(pygame.Rect(0, 0, LARGEUR, HAUTEUR))
        adversaire.clamp_ip(pygame.Rect(0, 0, LARGEUR, HAUTEUR))

        # --- Gestion des effets actifs ---
        for etype in list(effets_actifs.keys()):
            effets_actifs[etype] -= 1
            if effets_actifs[etype] <= 0:
                del effets_actifs[etype]
                # Reset effets
                if etype == "big_paddle":
                    joueur.height = R_HAUTEUR_DEFAUT
                    joueur.y = max(0, min(joueur.y, HAUTEUR - joueur.height))
                elif etype == "small_enemy":
                    adversaire.height = R_HAUTEUR_DEFAUT
                    adversaire.y = max(0, min(adversaire.y, HAUTEUR - adversaire.height))

        # --- Déplacement balle ---
        speed_mult = 1.4 if "speed_up" in effets_actifs else 1.0
        balle.x += int(vb_x * speed_mult)
        balle.y += int(vb_y * speed_mult)

        if "speed_up" in effets_actifs:
            couleur_balle = ROUGE
        else:
            couleur_balle = BLANC

        maj_trainee(balle.centerx, balle.centery)

        # --- Rebond murs haut/bas ---
        if balle.top <= 0:
            balle.top = 0
            vb_y = abs(vb_y)
            son_mur.play()
            creer_particules(balle.centerx, balle.top, GRIS, nb=5, vitesse=2)
        if balle.bottom >= HAUTEUR:
            balle.bottom = HAUTEUR
            vb_y = -abs(vb_y)
            son_mur.play()
            creer_particules(balle.centerx, balle.bottom, GRIS, nb=5, vitesse=2)

        # --- Rebond raquettes avec angle variable ---
        def rebond_raquette(raquette, direction):
            nonlocal vb_x, vb_y, combo, combo_timer
            # Position relative sur la raquette (-1 à 1)
            rel = (balle.centery - raquette.centery) / (raquette.height / 2)
            rel = max(-1, min(1, rel))
            # Angle : plus on touche le bord, plus l'angle est prononcé
            angle_max = math.pi / 3  # 60°
            angle = rel * angle_max
            vitesse = math.sqrt(vb_x ** 2 + vb_y ** 2) * 1.05  # accélération légère
            vitesse = min(vitesse, 18)  # cap
            vb_x = direction * vitesse * math.cos(angle)
            vb_y = vitesse * math.sin(angle)
            son_rebond.play()
            creer_particules(balle.centerx, balle.centery,
                             CYAN if direction > 0 else MAGENTA, nb=10, vitesse=3)
            declencher_flash()
            combo += 1
            combo_timer = 90

        if balle.colliderect(joueur) and vb_x < 0:
            balle.left = joueur.right
            rebond_raquette(joueur, 1)
        elif balle.colliderect(adversaire) and vb_x > 0:
            balle.right = adversaire.left
            rebond_raquette(adversaire, -1)

        # --- Balles supplémentaires ---
        for bs in balles_sup[:]:
            bs.maj()
            if bs.rect.colliderect(joueur) and bs.vx < 0:
                bs.vx = abs(bs.vx)
                son_rebond.play()
            if bs.rect.colliderect(adversaire) and bs.vx > 0:
                bs.vx = -abs(bs.vx)
                son_rebond.play()
            if bs.rect.right >= LARGEUR:
                score_j += 1
                son_score.play()
                declencher_shake(6, 8)
                creer_particules(bs.rect.centerx, bs.rect.centery, CYAN, nb=15)
                balles_sup.remove(bs)
            elif bs.rect.left <= 0:
                score_a += 1
                son_defaite.play()
                declencher_shake(6, 8)
                creer_particules(bs.rect.centerx, bs.rect.centery, MAGENTA, nb=15)
                balles_sup.remove(bs)
            elif bs.vie <= 0:
                balles_sup.remove(bs)

        # --- Score ---
        if balle.right >= LARGEUR:
            score_j += 1
            son_score.play()
            declencher_shake(10, 15)
            creer_particules(LARGEUR, balle.centery, CYAN, nb=25, vitesse=5)
            combo = 0
            reinitialiser_balle(-1)
        if balle.left <= 0:
            score_a += 1
            son_defaite.play()
            declencher_shake(10, 15)
            creer_particules(0, balle.centery, MAGENTA, nb=25, vitesse=5)
            combo = 0
            reinitialiser_balle(1)

        # --- Vérification fin de partie ---
        if score_j >= SCORE_MAX:
            return ("JOUEUR 1 GAGNE!", CYAN, score_j, score_a)
        if score_a >= SCORE_MAX:
            if mode_2j:
                return ("JOUEUR 2 GAGNE!", MAGENTA, score_j, score_a)
            else:
                return ("L'IA GAGNE!", MAGENTA, score_j, score_a)

        # --- Power-ups ---
        powerup_timer -= 1
        if powerup_timer <= 0 and len(powerups) < 2:
            powerups.append(PowerUp())
            powerup_timer = random.randint(400, 800)

        for pu in powerups[:]:
            if balle.colliderect(pu.rect):
                # Appliquer l'effet
                if pu.type == "speed_up":
                    effets_actifs["speed_up"] = 300
                elif pu.type == "big_paddle":
                    joueur.height = int(R_HAUTEUR_DEFAUT * 1.6)
                    effets_actifs["big_paddle"] = 400
                elif pu.type == "small_enemy":
                    adversaire.height = int(R_HAUTEUR_DEFAUT * 0.6)
                    effets_actifs["small_enemy"] = 400
                elif pu.type == "multi_ball":
                    balles_sup.append(BalleSup(balle.centerx, balle.centery,
                                               -vb_x * 0.8,
                                               vb_y + random.uniform(-2, 2)))
                creer_particules(pu.rect.centerx, pu.rect.centery,
                                 pu.couleur, nb=20, vitesse=4)
                son_score.play()
                powerups.remove(pu)

        # --- Combo timer ---
        if combo_timer > 0:
            combo_timer -= 1

        # --- Particules ---
        maj_particules()

        # ===================================================================
        # RENDU
        # ===================================================================
        offset_x, offset_y = obtenir_shake_offset()

        ecran.fill(NOIR)

        # Fond subtil dégradé
        for y in range(0, HAUTEUR, 4):
            ratio = y / HAUTEUR
            c = (int(5 + 10 * ratio), int(5 + 5 * ratio), int(15 + 25 * ratio))
            pygame.draw.line(ecran, c, (0, y), (LARGEUR, y))

        dessiner_terrain(ecran, offset_x, offset_y)

        # Traînée
        dessiner_trainee(ecran, couleur_balle, offset_x, offset_y)

        # Raquettes
        dessiner_raquette(ecran, joueur, CYAN, offset_x, offset_y)
        dessiner_raquette(ecran, adversaire, MAGENTA, offset_x, offset_y)

        # Balle principale
        dessiner_balle(ecran, balle, couleur_balle, offset_x, offset_y)

        # Balles supplémentaires
        for bs in balles_sup:
            dessiner_balle(ecran, bs.rect, JAUNE, offset_x, offset_y)

        # Power-ups
        for pu in powerups:
            pu.dessiner(ecran, offset_x, offset_y)

        # Particules
        dessiner_particules(ecran, offset_x, offset_y)

        # Flash
        dessiner_flash(ecran)

        # --- HUD ---
        # Score
        score_txt = police_grande.render(f"{score_j}   {score_a}", True, BLANC)
        ecran.blit(score_txt, (LARGEUR // 2 - score_txt.get_width() // 2, 15))

        # Noms
        nom_j = police_mini.render("J1", True, CYAN)
        nom_a = police_mini.render("IA" if not mode_2j else "J2", True, MAGENTA)
        ecran.blit(nom_j, (LARGEUR // 2 - 80, 22))
        ecran.blit(nom_a, (LARGEUR // 2 + 60, 22))

        # Combo
        if combo >= 3 and combo_timer > 0:
            combo_txt = police_petite.render(f"COMBO x{combo}!", True, JAUNE)
            ecran.blit(combo_txt, (LARGEUR // 2 - combo_txt.get_width() // 2,
                                   HAUTEUR - 50))

        # Effets actifs (indicateurs)
        ey = 80
        for etype, frames in effets_actifs.items():
            c = POWERUP_COULEURS.get(etype, BLANC)
            label = POWERUP_LABELS.get(etype, etype)
            secs = max(1, frames // 60)
            txt = police_mini.render(f"{label} {secs}s", True, c)
            ecran.blit(txt, (10, ey))
            ey += 25

        pygame.display.flip()

# ---------------------------------------------------------------------------
# Boucle principale du programme
# ---------------------------------------------------------------------------
while True:
    difficulte, mode = ecran_titre()
    mode_2j = (mode == 1)

    resultat = jeu(difficulte, mode_2j)

    if resultat is None:
        # Retour au menu (Échap pendant le jeu)
        continue

    gagnant_texte, couleur_gagnant, sj, sa = resultat
    rejouer = ecran_fin(f"{gagnant_texte}  ({sj}-{sa})", couleur_gagnant)
    if not rejouer:
        pygame.quit()
        sys.exit()