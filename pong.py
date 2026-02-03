import pygame
import sys

# 1. Configuration initiale
pygame.init()
LARGEUR, HAUTEUR = 800, 600
ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Mon Jeu Pong")
horloge = pygame.time.Clock()

# Dimensions des raquettes
R_LARGEUR, R_HAUTEUR = 10, 100

# Création des rectangles (x, y, largeur, hauteur)
joueur = pygame.Rect(50, HAUTEUR//2 - R_HAUTEUR//2, R_LARGEUR, R_HAUTEUR)
adversaire = pygame.Rect(LARGEUR - 50 - R_LARGEUR, HAUTEUR//2 - R_HAUTEUR//2, R_LARGEUR, R_HAUTEUR)

vitesse_raquette = 7
# Couleurs
BLANC = (255, 255, 255)
NOIR = (0, 0, 0)

# La balle (au centre de l'écran)
balle = pygame.Rect(LARGEUR//2 - 15, HAUTEUR//2 - 15, 30, 30)

# Vitesse de la balle (x = droite/gauche, y = haut/bas)
vitesse_balle_x = 5
vitesse_balle_y = 5

score_joueur = 0
score_adversaire = 0
# Police pour le texte (None = police par défaut, 50 = taille)
police = pygame.font.Font(None, 50)

pygame.mixer.init()

# Chargement des sons
son_rebond = pygame.mixer.Sound("all_sounds/Bfxr/Pickup1.wav")
son_mur = pygame.mixer.Sound("all_sounds/Bfxr/Pickup.wav")
son_score = pygame.mixer.Sound("all_sounds/Bfxr/PowerUp.wav")
son_defaite = pygame.mixer.Sound("all_sounds/Bfxr/Boom.wav")

# Optionnel : Ajuster le volume (0.0 à 1.0)
son_rebond.set_volume(0.5)
son_mur.set_volume(0.5)
son_score.set_volume(0.5)
son_defaite.set_volume(0.5)

def reinitialiser_balle():
    global vitesse_balle_x
    vitesse_balle_x = 5
    global vitesse_balle_y
    vitesse_balle_y = 5
    balle.center = (LARGEUR//2, HAUTEUR//2)
    vitesse_balle_x *= -1 # La balle part vers celui qui vient de marquer

# 2. Boucle principale
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
    # Récupérer les touches pressées
    touches = pygame.key.get_pressed()

    # Mouvement du Joueur (Touches Z et S ou Flèches)
    if touches[pygame.K_UP] and joueur.top > 0:
        joueur.y -= vitesse_raquette
    if touches[pygame.K_DOWN] and joueur.bottom < HAUTEUR:
        joueur.y += vitesse_raquette
        
    # Mouvement de l'Adversaire (Touches Z et S pour l'exemple)
    #if touches[pygame.K_z] and adversaire.top > 0:
    #    adversaire.y -= vitesse_raquette
    #if touches[pygame.K_s] and adversaire.bottom < HAUTEUR:
    #    adversaire.y += vitesse_raquette
    # Intelligence Artificielle pour la raquette de gauche (adversaire)
    # On compare le milieu de la raquette avec le milieu de la balle
    # IA avec une petite marge d'erreur (25 pixels) pour ne pas être imbattable
    if abs(adversaire.centery - balle.centery) > 25:
        if adversaire.centery < balle.centery:
            adversaire.y += vitesse_raquette - 2 # Un peu plus lente que le joueur
        else:
            adversaire.y -= vitesse_raquette - 2
    
    # Déplacement de la balle
    balle.x += vitesse_balle_x
    balle.y += vitesse_balle_y

    # Rebondir sur les murs (Haut et Bas)
    if balle.top <= 0 or balle.bottom >= HAUTEUR:
        vitesse_balle_y *= -1  # On inverse la direction verticale
        son_mur.play()


    # Rebondir sur les raquettes
    if balle.colliderect(joueur) or balle.colliderect(adversaire):
        vitesse_balle_x *= -1  # On inverse la direction horizontale
        son_rebond.play()
        vitesse_balle_x *= 1.1
        vitesse_balle_y *= 1.1

    # Si la balle sort par la droite
    if balle.right >= LARGEUR:
        score_joueur += 1
        son_score.play()
        reinitialiser_balle()

    # Si la balle sort par la gauche
    if balle.left <= 0:
        score_adversaire += 1
        son_defaite.play()
        reinitialiser_balle()
    
    # Si un des joueurs atteint 10 points, on quitte la boucle
    if score_joueur == 10 or score_adversaire == 10:
        pygame.quit()
        sys.exit()
    
    if balle.colliderect(joueur):
        vitesse_balle_x = abs(vitesse_balle_x) # Force la balle vers la droite
    if balle.colliderect(adversaire):
        vitesse_balle_x = -abs(vitesse_balle_x) # Force la balle vers la gauche
    

    # Remplir l'écran de noir
    ecran.fill(NOIR)

    # Dessiner les raquettes
    pygame.draw.rect(ecran, BLANC, joueur)
    pygame.draw.rect(ecran, BLANC, adversaire)

    # Dessiner la balle
    pygame.draw.ellipse(ecran, BLANC, balle)

    # Création des surfaces de texte
    texte_score = police.render(f"{score_joueur}  -  {score_adversaire}", True, BLANC)
    # Affichage au milieu en haut
    ecran.blit(texte_score, (LARGEUR//2 - 40, 20))

    # Mise à jour de l'affichage
    pygame.display.flip()
    
    # Limiter à 60 images par seconde
    horloge.tick(60)