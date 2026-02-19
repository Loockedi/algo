#coding: utf-8
# =============================================================================
# MORPION (Tic Tac Toe) - Jeu graphique avec tkiteasy
# =============================================================================
# Jeu de morpion pour 2 joueurs (humain vs humain ou humain vs IA).
# Le plateau est une grille 3x3. Les joueurs cliquent pour placer X ou O.
# Modes : Joueur vs Joueur, Joueur vs IA (aleatoire), Joueur vs IA (intelligente)
# =============================================================================

from tkiteasy import ouvrirFenetre
import random

# --- Constantes du jeu ---
TAILLE_FENETRE = 600
TAILLE_CASE = 150
MARGE = 75
COULEUR_GRILLE = "white"
COULEUR_X = "#e74c3c"
COULEUR_O = "#3498db"
COULEUR_FOND = "black"
COULEUR_TEXTE = "white"
COULEUR_VICTOIRE = "#2ecc71"


# =============================================================================
# FONCTIONS DE GESTION DU PLATEAU
# =============================================================================

def creer_plateau():
    """
    Cree et renvoie un plateau de jeu vide.
    Le plateau est une liste de 9 elements (3x3 en ligne),
    chaque case vaut 0 (vide), 1 (joueur X) ou 2 (joueur O).
    Renvoie : liste de 9 entiers initialises a 0
    """
    return [0] * 9


def case_vide(plateau, index):
    """
    Verifie si la case d'indice 'index' est vide.
    Parametres : plateau (liste), index (entier 0-8)
    Renvoie : True si la case est vide, False sinon
    """
    return plateau[index] == 0


def placer_pion(plateau, index, joueur):
    """
    Place le pion du joueur dans la case d'indice 'index'.
    Parametres : plateau (liste), index (entier 0-8), joueur (1 ou 2)
    Renvoie : nouveau plateau avec le pion place
    """
    nouveau = list(plateau)
    nouveau[index] = joueur
    return nouveau


def cases_libres(plateau):
    """
    Renvoie la liste des indices des cases encore libres.
    Parametres : plateau (liste)
    Renvoie : liste d'entiers (indices des cases vides)
    """
    return [i for i in range(9) if plateau[i] == 0]


def plateau_plein(plateau):
    """
    Verifie si le plateau est entierement rempli.
    Parametres : plateau (liste)
    Renvoie : True si aucune case n'est vide, False sinon
    """
    return len(cases_libres(plateau)) == 0


# =============================================================================
# FONCTIONS DE DETECTION DE VICTOIRE
# =============================================================================

def lignes_victoire():
    """
    Renvoie la liste des 8 combinaisons gagnantes (lignes, colonnes, diagonales).
    Chaque combinaison est un tuple de 3 indices.
    Renvoie : liste de 8 tuples
    """
    return [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),  # lignes
        (0, 3, 6), (1, 4, 7), (2, 5, 8),  # colonnes
        (0, 4, 8), (2, 4, 6)               # diagonales
    ]


def verifier_victoire(plateau, joueur):
    """
    Verifie si le joueur a gagne.
    Parametres : plateau (liste), joueur (1 ou 2)
    Renvoie : tuple (gagne, combinaison) ou gagne est un booleen
              et combinaison est le tuple gagnant ou None
    """
    for combo in lignes_victoire():
        a, b, c = combo
        if plateau[a] == joueur and plateau[b] == joueur and plateau[c] == joueur:
            return True, combo
    return False, None


def verifier_fin(plateau):
    """
    Verifie si la partie est terminee (victoire ou match nul).
    Parametres : plateau (liste)
    Renvoie : (termine, gagnant, combinaison)
              termine : booleen, gagnant : 0 (nul), 1 ou 2, combinaison : tuple ou None
    """
    gagne_x, combo_x = verifier_victoire(plateau, 1)
    if gagne_x:
        return True, 1, combo_x

    gagne_o, combo_o = verifier_victoire(plateau, 2)
    if gagne_o:
        return True, 2, combo_o

    if plateau_plein(plateau):
        return True, 0, None

    return False, 0, None


# =============================================================================
# FONCTIONS DE COORDONNEES
# =============================================================================

def index_vers_position(index):
    """
    Convertit un indice de case (0-8) en coordonnees pixel (centre de la case).
    Parametres : index (entier 0-8)
    Renvoie : tuple (x, y) en pixels
    """
    ligne = index // 3
    colonne = index % 3
    x = MARGE + colonne * TAILLE_CASE + TAILLE_CASE // 2
    y = MARGE + ligne * TAILLE_CASE + TAILLE_CASE // 2
    return x, y


def position_vers_index(px, py):
    """
    Convertit des coordonnees pixel en indice de case (0-8).
    Parametres : px (entier), py (entier) - position du clic
    Renvoie : indice (0-8) ou -1 si hors grille
    """
    if px < MARGE or px > MARGE + 3 * TAILLE_CASE:
        return -1
    if py < MARGE or py > MARGE + 3 * TAILLE_CASE:
        return -1

    colonne = (px - MARGE) // TAILLE_CASE
    ligne = (py - MARGE) // TAILLE_CASE

    # Securite : rester dans les bornes
    colonne = min(colonne, 2)
    ligne = min(ligne, 2)

    return ligne * 3 + colonne


# =============================================================================
# FONCTIONS D'AFFICHAGE
# =============================================================================

def dessiner_grille(canvas):
    """
    Dessine la grille de morpion (4 lignes).
    Parametres : canvas (objet Canevas tkiteasy)
    Renvoie : None
    """
    # Lignes verticales
    for i in range(1, 3):
        x = MARGE + i * TAILLE_CASE
        canvas.dessinerLigne(x, MARGE, x, MARGE + 3 * TAILLE_CASE, COULEUR_GRILLE, 3)
    # Lignes horizontales
    for i in range(1, 3):
        y = MARGE + i * TAILLE_CASE
        canvas.dessinerLigne(MARGE, y, MARGE + 3 * TAILLE_CASE, y, COULEUR_GRILLE, 3)


def dessiner_x(canvas, cx, cy, couleur):
    """
    Dessine un X au centre (cx, cy) de la case.
    Parametres : canvas, cx (int), cy (int), couleur (str)
    Renvoie : None
    """
    offset = 40
    canvas.dessinerLigne(cx - offset, cy - offset, cx + offset, cy + offset, couleur, 4)
    canvas.dessinerLigne(cx + offset, cy - offset, cx - offset, cy + offset, couleur, 4)


def dessiner_o(canvas, cx, cy, couleur):
    """
    Dessine un O au centre (cx, cy) de la case.
    Parametres : canvas, cx (int), cy (int), couleur (str)
    Renvoie : None
    """
    canvas.dessinerCercle(cx, cy, 40, couleur)


def dessiner_pion(canvas, index, joueur):
    """
    Dessine le symbole du joueur (X ou O) dans la case donnee.
    Parametres : canvas, index (0-8), joueur (1 ou 2)
    Renvoie : None
    """
    cx, cy = index_vers_position(index)
    if joueur == 1:
        dessiner_x(canvas, cx, cy, COULEUR_X)
    else:
        dessiner_o(canvas, cx, cy, COULEUR_O)


def dessiner_ligne_victoire(canvas, combinaison):
    """
    Dessine une ligne verte reliant les 3 cases de la combinaison gagnante.
    Parametres : canvas, combinaison (tuple de 3 indices)
    Renvoie : None
    """
    x1, y1 = index_vers_position(combinaison[0])
    x2, y2 = index_vers_position(combinaison[2])
    canvas.dessinerLigne(x1, y1, x2, y2, COULEUR_VICTOIRE, 5)


def afficher_message(canvas, texte, obj_message):
    """
    Affiche un message sous la grille. Supprime l'ancien message s'il existe.
    Parametres : canvas, texte (str), obj_message (ObjetGraphique ou None)
    Renvoie : nouvel ObjetGraphique du message
    """
    if obj_message is not None:
        canvas.supprimer(obj_message)
    return canvas.afficherTexte(texte, TAILLE_FENETRE // 2, MARGE + 3 * TAILLE_CASE + 40,
                                COULEUR_TEXTE, 20)


def afficher_score(canvas, score, obj_score):
    """
    Affiche le score en haut de l'ecran. Supprime l'ancien affichage s'il existe.
    Parametres : canvas, score (dict), obj_score (ObjetGraphique ou None)
    Renvoie : nouvel ObjetGraphique du score
    """
    if obj_score is not None:
        canvas.supprimer(obj_score)
    texte = "X: {}  |  O: {}  |  Nul: {}".format(score["X"], score["O"], score["nul"])
    return canvas.afficherTexte(texte, TAILLE_FENETRE // 2, 30, COULEUR_TEXTE, 16)


def afficher_tour(canvas, joueur, obj_tour):
    """
    Affiche a qui c'est le tour. Supprime l'ancien affichage s'il existe.
    Parametres : canvas, joueur (1 ou 2), obj_tour (ObjetGraphique ou None)
    Renvoie : nouvel ObjetGraphique
    """
    if obj_tour is not None:
        canvas.supprimer(obj_tour)
    symbole = "X" if joueur == 1 else "O"
    couleur = COULEUR_X if joueur == 1 else COULEUR_O
    return canvas.afficherTexte("Tour de " + symbole, TAILLE_FENETRE // 2, 55, couleur, 14)


# =============================================================================
# INTELLIGENCE ARTIFICIELLE
# =============================================================================

def ia_aleatoire(plateau):
    """
    Choisit une case libre au hasard.
    Parametres : plateau (liste)
    Renvoie : indice de la case choisie (entier)
    """
    libres = cases_libres(plateau)
    return random.choice(libres)


def minimax(plateau, joueur, est_maximisant):
    """
    Algorithme Minimax pour determiner le meilleur coup.
    Le joueur IA (O=2) maximise, le joueur humain (X=1) minimise.
    Parametres : plateau (liste), joueur (1 ou 2), est_maximisant (bool)
    Renvoie : score (-1, 0 ou 1)
    """
    # Verification de la fin de partie
    gagne_ia, _ = verifier_victoire(plateau, 2)
    if gagne_ia:
        return 1

    gagne_humain, _ = verifier_victoire(plateau, 1)
    if gagne_humain:
        return -1

    if plateau_plein(plateau):
        return 0

    if est_maximisant:
        meilleur = -2
        for i in cases_libres(plateau):
            nouveau = placer_pion(plateau, i, 2)
            score = minimax(nouveau, 1, False)
            meilleur = max(meilleur, score)
        return meilleur
    else:
        meilleur = 2
        for i in cases_libres(plateau):
            nouveau = placer_pion(plateau, i, 1)
            score = minimax(nouveau, 2, True)
            meilleur = min(meilleur, score)
        return meilleur


def ia_intelligente(plateau):
    """
    Choisit le meilleur coup en utilisant l'algorithme Minimax.
    L'IA joue en tant que joueur 2 (O).
    Parametres : plateau (liste)
    Renvoie : indice de la case choisie (entier)
    """
    meilleur_score = -2
    meilleur_coup = -1
    libres = cases_libres(plateau)
    # Melange pour varier les parties quand plusieurs coups ont le meme score
    random.shuffle(libres)

    for i in libres:
        nouveau = placer_pion(plateau, i, 2)
        score = minimax(nouveau, 1, False)
        if score > meilleur_score:
            meilleur_score = score
            meilleur_coup = i

    return meilleur_coup


# =============================================================================
# MENU PRINCIPAL
# =============================================================================

def dessiner_menu(canvas):
    """
    Affiche le menu principal avec les 3 modes de jeu.
    Parametres : canvas (objet Canevas)
    Renvoie : None
    """
    cx = TAILLE_FENETRE // 2
    canvas.afficherTexte("MORPION", cx, 80, COULEUR_TEXTE, 40)
    canvas.afficherTexte("Tic Tac Toe", cx, 130, "#888888", 16)

    # Bouton 1 : Joueur vs Joueur
    canvas.dessinerRectangle(cx - 150, 190, 300, 60, "#2c3e50")
    canvas.afficherTexte("1 - Joueur vs Joueur", cx, 220, COULEUR_TEXTE, 18)

    # Bouton 2 : Joueur vs IA aleatoire
    canvas.dessinerRectangle(cx - 150, 280, 300, 60, "#2c3e50")
    canvas.afficherTexte("2 - Joueur vs IA (aleatoire)", cx, 310, COULEUR_TEXTE, 18)

    # Bouton 3 : Joueur vs IA intelligente
    canvas.dessinerRectangle(cx - 150, 370, 300, 60, "#2c3e50")
    canvas.afficherTexte("3 - Joueur vs IA (imbattable)", cx, 400, COULEUR_TEXTE, 18)

    canvas.afficherTexte("Appuyez sur 1, 2 ou 3", cx, 500, "#888888", 14)


def choisir_mode(canvas):
    """
    Attend que le joueur choisisse un mode de jeu via le clavier.
    Parametres : canvas (objet Canevas)
    Renvoie : entier (1, 2 ou 3) representant le mode choisi
    """
    dessiner_menu(canvas)
    while True:
        touche = canvas.attendreTouche()
        if touche in ("1", "KP_1"):
            return 1
        elif touche in ("2", "KP_2"):
            return 2
        elif touche in ("3", "KP_3"):
            return 3


# =============================================================================
# BOUCLE DE JEU PRINCIPALE
# =============================================================================

def jouer_partie(canvas, mode, score):
    """
    Gere le deroulement d'une partie complete.
    Parametres :
      - canvas : objet Canevas tkiteasy
      - mode : 1 (JvJ), 2 (J vs IA aleatoire), 3 (J vs IA intelligente)
      - score : dictionnaire {"X": int, "O": int, "nul": int}
    Renvoie : score mis a jour (dictionnaire)
    """
    plateau = creer_plateau()
    joueur = 1  # X commence toujours
    partie_finie = False
    obj_message = None
    obj_score = None
    obj_tour = None

    # Effacer l'ecran et dessiner
    canvas.supprimerTout()
    dessiner_grille(canvas)
    obj_score = afficher_score(canvas, score, obj_score)
    obj_tour = afficher_tour(canvas, joueur, obj_tour)

    while not partie_finie:
        coup_joue = False

        # Tour de l'IA
        if joueur == 2 and mode != 1:
            canvas.pause(0.4)  # Petite pause pour simuler la reflexion
            if mode == 2:
                index = ia_aleatoire(plateau)
            else:
                index = ia_intelligente(plateau)
            plateau = placer_pion(plateau, index, joueur)
            dessiner_pion(canvas, index, joueur)
            coup_joue = True

        # Tour du joueur humain
        else:
            clic = canvas.attendreClic()
            index = position_vers_index(clic.x, clic.y)
            if index >= 0 and case_vide(plateau, index):
                plateau = placer_pion(plateau, index, joueur)
                dessiner_pion(canvas, index, joueur)
                coup_joue = True

        # Verification fin de partie apres chaque coup
        if coup_joue:
            termine, gagnant, combinaison = verifier_fin(plateau)

            if termine:
                partie_finie = True
                if gagnant == 1:
                    score["X"] += 1
                    dessiner_ligne_victoire(canvas, combinaison)
                    obj_message = afficher_message(canvas, "X gagne !", obj_message)
                elif gagnant == 2:
                    score["O"] += 1
                    dessiner_ligne_victoire(canvas, combinaison)
                    obj_message = afficher_message(canvas, "O gagne !", obj_message)
                else:
                    score["nul"] += 1
                    obj_message = afficher_message(canvas, "Match nul !", obj_message)

                obj_score = afficher_score(canvas, score, obj_score)
                if obj_tour is not None:
                    canvas.supprimer(obj_tour)
                    obj_tour = None
                canvas.afficherTexte("Clic pour continuer | Q pour quitter",
                                     TAILLE_FENETRE // 2,
                                     MARGE + 3 * TAILLE_CASE + 70,
                                     "#888888", 12)
            else:
                # Changer de joueur
                joueur = 2 if joueur == 1 else 1
                obj_tour = afficher_tour(canvas, joueur, obj_tour)

    return score


def attendre_choix_fin(canvas):
    """
    Apres une partie, attend que le joueur clique (rejouer) ou appuie sur Q (quitter).
    Parametres : canvas (objet Canevas)
    Renvoie : "rejouer" ou "quitter"
    """
    while True:
        touche = canvas.recupererTouche()
        if touche in ("q", "Q"):
            return "quitter"
        clic = canvas.recupererClic()
        if clic is not None:
            return "rejouer"
        canvas.pause(0.05)


# =============================================================================
# POINT D'ENTREE
# =============================================================================

def main():
    """
    Fonction principale : ouvre la fenetre, affiche le menu,
    et lance la boucle de jeu.
    """
    canvas = ouvrirFenetre(TAILLE_FENETRE, TAILLE_FENETRE)

    continuer = True
    while continuer:
        # Menu de selection du mode
        canvas.supprimerTout()
        mode = choisir_mode(canvas)

        # Reinitialiser le score pour chaque session
        score = {"X": 0, "O": 0, "nul": 0}

        # Boucle de parties
        jouer = True
        while jouer:
            score = jouer_partie(canvas, mode, score)
            choix = attendre_choix_fin(canvas)
            if choix == "quitter":
                jouer = False
                continuer = False

    canvas.fermerFenetre()


# Lancement du programme
if __name__ == "__main__":
    main()
