import time
import copy
import random
# Ont a mis que les éléments nouveau/modifier dans ce fichier donc c'est normal que le fichier ne fonctionne pas

# la classe grille qui permet de manipuler le joueur et la grille
class Grille:
    def __init__(self, grille, style):

        self.grille_ini = copy.deepcopy(grille) # sert à faire une vrai copie de notre grille

    # sert à définir une grille, prend en parametre grille, une liste de liste
    def set_grille(self, grille):
        self.grille = grille
        self.grille_ini = copy.deepcopy(grille) # sert à faire une vrai copie de notre grille
        self.y, self.x = self.position_joueur() # on définit la position du joueur en la récuperant avec notre fonction position_joueur


    def set_position(self, y, x):
        self.grille[self.y][self.x] = "X"
        self.y, self.x = y, x
        self.grille[self.y][self.x] = "J"

    # permet de renitialiser la grille
    def reset(self):
        self.grille = copy.deepcopy(self.grille_ini) # on lui définit une copie de notre grille initiale pour ne pas la modifier par la suite
        self.y, self.x = self.position_joueur() # on définit la position du joueur en la récuperant avec notre fonction position_joueur

    # permet de savoir si il y a un mur devant nous sur notre gauche ou notre droite
    def peut_aller_gauche_ou_droite(self, val):  # -1 pour gauche 1 pour droite
        y, x = self.position_joueur()
        case_suivante = self.grille[y][x + val]
        return self.collision(case_suivante) == False # on verifie avec self.collision pour savoir si la case est un mur

    # permet de savoir si il y a un mur devant nous en bas ou en haut
    def peut_aller_haut_ou_bas(self, val):  # -1 pour le haut et 1 pour le bas
        y, x = self.position_joueur()
        case_suivante = self.grille[y + val][x]
        return self.collision(case_suivante) == False # on verifie avec self.collision pour savoir si la case est un mur


    def peut_aller_gauche(self):
        return self.peut_aller_gauche_ou_droite(-1)

    def peut_aller_droite(self):
        return self.peut_aller_gauche_ou_droite(1)

    def peut_aller_haut(self):
        return self.peut_aller_haut_ou_bas(-1)

    def peut_aller_bas(self):
        return self.peut_aller_haut_ou_bas(1)



# permet d'obtenir une liste des directions possible à partir de la position du joueur pour connaitre de futur sommet
def possible(grille):
    directions = []
    if grille.peut_aller_droite():
        directions.append("D")
    if grille.peut_aller_gauche():
        directions.append("G")
    if grille.peut_aller_haut():
        directions.append("H")
    if grille.peut_aller_bas():
        directions.append("B")
    return directions


# sert à visiter les sommets non explorer
def completer_sommet(grille, sommet_visite, v, i, y, x, voisin_sommet):
    # on recupere les coordonées de la nouvelle position avec la méthode position_joueur()
    sommet = grille.position_joueur()

    # et si le sommet n'a pas été visiter
    if not sommet in sommet_visite:
        # on l'ajoute au sommet visiter
        sommet_visite.append(sommet)
        # et on ajoute le nouveau sommet avec une liste de des direction possible à prendre
        voisin_sommet.append([sommet, possible(grille)])

    # on remplace la lettre par la position
    v[1][i] = sommet
    # on revien à la position initiale
    grille.set_position(y, x)


# fonction pour parcourir ma grille. renvoie une liste de liste avec comme 1er valeur le sommet et dans la seconde la liste de ses sommets voisin
def parcour(grille):
    j_ini = grille.position_joueur() #notre position de départ

    voisin_sommet = [[(j_ini), possible(grille)]] # le sommeet de départ avec ses voisin possible pas encore explorer
    sommet_visite = [j_ini] # sommet est visité donc pas besoin de le revisiter


    # on parcour les sommets
    for v in voisin_sommet:
        # on se mets à la position du sommet avec J
        y, x = v[0][0], v[0][1]
        grille.set_position(y, x)

        # on va prendre l'index et la valeur des chemin non explorer qui sont possible (G, D, H, B)
        for i, direction in enumerate(v[1]):

            # si la direction est G
            if direction == "G":
                # on va à gauche
                grille.aller_a_gauche()

                # voir fonction completer sommet au dessus
                # sert à visiter les sommets non explorer
                completer_sommet(grille, sommet_visite, v, i, y, x, voisin_sommet)

            if direction == "D":
                grille.aller_a_droite()

                # voir fonction completer sommet au dessus
                # sert à visiter les sommets non explorer
                completer_sommet(grille, sommet_visite, v, i, y, x, voisin_sommet)

            if direction == "H":
                grille.aller_en_haut()

                # voir fonction completer sommet au dessus
                # sert à visiter les sommets non explorer
                completer_sommet(grille, sommet_visite, v, i, y, x, voisin_sommet)

            if direction == "B":
                grille.aller_en_bas()

                # voir fonction completer sommet au dessus
                # sert à visiter les sommets non explorer
                completer_sommet(grille, sommet_visite, v, i, y, x, voisin_sommet)

    # on réinitialise la grille
    grille.reset()
    return voisin_sommet


# prend en parametre la liste de tout les sommet possible à explorer et leur voisin, le sommet de départ et le sommet d'arriver
def dijkstra(liste_adjacence, depart, arrivee):
    # on va surveillez les erreurs
    try:
        distances = {}  # stocke la distance minimale connue pour atteindre chaque sommet
        predecesseurs = {}  # memorise le sommet precedent pour pouvoir reconstruire le chemin
        non_visites = []  # liste des sommets à explorer

        # on parcour chaque sommets dans notre liste de sommets
        for sommet, _ in liste_adjacence:
            distances[sommet] = float('inf')  # on part du principe que la distance pour atteindre ce sommet est infinit
            predecesseurs[sommet] = None  # aucun predecesseur au debut
            non_visites.append(sommet)  # tout les sommets doivent être visiter

        distances[depart] = 0  # la distance entre le point de depart et lui meme est toujours 0

        # tant qu'il reste des sommets à explorer
        while non_visites:
            # On prend le sommet non visité ayant la distance minimale depuis le départ
            sommet_actuel = min(non_visites, key=lambda s: distances[s]) #permet de selectionner le sommet non visiter ayant la plus petite distance depuis le point de départ.

            # Si le sommet actuel est le sommet d'arriver, on peut s'arrêter
            if sommet_actuel == arrivee:
                break

            # On retire ce sommet de la liste des sommets à visiter
            non_visites.remove(sommet_actuel)

            # On explore la liste de voisins de notre sommet actuelle
            for sommet, voisins in liste_adjacence:
                if sommet == sommet_actuel:  # Si c'est bien le sommet actuelle
                    # pour chaque voisin
                    for voisin in voisins:
                        nouvelle_distance = distances[sommet_actuel] + 1  # le coût de déplacement est toujours 1 coup

                        # Si la nouvelle distance est plus courte que celle connue pour se rendre à se sommet, on met a jour
                        if nouvelle_distance < distances[voisin]:
                            distances[voisin] = nouvelle_distance
                            predecesseurs[voisin] = sommet_actuel  # On note que le chemin vers ce voisin passe par sommet_actuel
                    break  # On a trouver les voisins de notre sommet donc on arrête

        # crée notre chemin optimal
        chemin = []
        sommet = arrivee
        while sommet is not None:
            chemin.append(sommet)  # On remonte le chemin de la fin vers le début
            sommet = predecesseurs[sommet]  # On passe au prédécesseur suivant

        # on inverse la liste pour avoir le chemin dans l'ordre
        result_chemin = list(reversed(chemin))

        # On convertie le chemin en suite de direction à prendre pour obtenir une solution à donner à l'utilisateur
        chemin_direction = ""
        sommet_actu = result_chemin[0]  # point de depart
        for sommet in result_chemin[1:]:  # on parcour chaque sommet du chemin
            # si le y à grandi c'est qu'il faut aller en haut
            if sommet_actu[0] > sommet[0]:
                chemin_direction += "H"  # Le joueur doit aller en haut
            elif sommet_actu[0] < sommet[0]:
                chemin_direction += "B"  # Le joueur doit aller en bas
            elif sommet_actu[1] > sommet[1]:
                chemin_direction += "G"  # Le joueur doit aller a gauche
            else:
                chemin_direction += "D"  # Le joueur doit aller à droite

            sommet_actu = sommet  # On met à jour le sommet actuel

        # On renvoie le chemin sous forme de directions et le nombre de coup pour atteindre l'arriver
        return (chemin_direction, distances[arrivee])

    except:
        # Si une erreur survient C'est que la grille n'a pas de solution et renvoie (-1, -1)
        return (-1, -1)


# permet de generer une grille aléatoire en prennant une largeur, une hauteur et un pourcentage de mur dans la grille
def generer_grille(largeur, hauteur, pourcentage):

    # permet de crée une grille vide entourer de mur
    g = []
    g.append(["M"]*largeur) #on ajoute des mur sur tout la largeur du haut
    for i in range(hauteur-2): # on fait faire hauteur fois -2 ajouter une liste avec un mur au début que du sol et un mur en dernier
        g.append(["M"] + ["X"]*(largeur-2) + ["M"])
    g.append(["M"] * largeur) #on ajoute des mur sur tout la largeur du bas


    # On crée des coordoner aléatoire pour le joueur dans une zone possible
    y_j, x_j = random.randint(1, hauteur - 2), random.randint(1, largeur - 2)
    g[y_j][x_j] = "J"

    # sert à mettre une position d'arriver qui ne soit pas déjà sur le joueur
    (y_a, x_a) = (y_j, x_j)
    while (y_a, x_a) == (y_j, x_j):
        y_a, x_a = random.randint(1, hauteur - 2), random.randint(1, largeur - 2)

    # on place la case d'arriver
    g[y_a][x_a] = "A"

    # on calcul le nombre de mur qu'il faut placer
    nb_mur = int((largeur-1)*(hauteur-1)*(pourcentage/100))

    # on les place aléatoirement uniquement sur des sols
    i = 0
    while i != nb_mur:
        y, x = random.randint(1, hauteur - 2), random.randint(1, largeur - 2)
        if g[y][x] == "X":
            g[y][x] = "M"
            i += 1

    # On renvoie notre grille
    return g

# permet generer une grille possible en prennant en parametre notre classe grille, et renvoie la solution et le nombre de coup minimum
def generer_grille_possible(g, largeur, hauteur, pourcentage, nb_coup_minimum):
    # la solution est -1 au départ car on a pas de solution
    solution = -1
    # le nombre de coup minimum
    mini = 0

    # on refait une grille tant qu'il n'y a pas de solution et que le nombre de coup minimum est plus petit que celui que l'on veut
    while solution == -1 or mini < nb_coup_minimum:
        # on genere une grille avec notre pourcentage de mur la hauteur et la largeur voulu
        grille = generer_grille(largeur, hauteur, pourcentage)
        # on mets notre grille à notre Objet Grille
        g.set_grille(grille)
        # on obtient la liste des adjacents de chaque sommet
        voisin_sommet = parcour(g)
        # On recupere le resultat avec dijkstra ou on a la solution en premiere valeur et le nombre de coup minimum en deuxieme
        result = dijkstra(voisin_sommet, g.position_joueur(), g.position_drapeau())
        # on recupere dans une variable la solution et le nombre de coup minimum
        solution, mini = result[0], result[1]

    # on les renvoies
    return solution, mini

# permet de choisir la direction et indiquer la direction à prendre si la triche est activer
def choisir_direction(grille, solution, triche_activer=False): # A demande et effectue le déplacement
    print("Vous avez le choix entre : \nz) aller en haut \ns) aller en bas \nd) aller à droite \nq) aller à gauche \nf) reset")

    rep = ""
    choix_possible = "zsdqf"
    signification = {"z": "H", "d": "D", "q": "G", "s": "B", "f": "reset"} # permet de savoir quelle direction le joueur prend

    # on affiche la direction à prendre si la triche est activer
    if triche_activer:
        print(solution[0])

    while not rep in choix_possible or rep == "":
        rep = input("Choisissez une direction : ")

        if not rep in choix_possible:
            print("Veuillez entrer une valeur valide.\n")

    # Si la direction a été prise correctement on retire le premuer élément de solution
    if signification[rep] == solution[0] and len(solution) > 1 and triche_activer:
        solution = solution[1:]

    # on renvoie la solution
    if rep == "z":
        return (grille.aller_en_haut(), solution)

    elif rep == "s":
        return (grille.aller_en_bas(), solution)

    elif rep == "d":
        return (grille.aller_a_droite(), solution)

    elif rep == "q":
        return (grille.aller_a_gauche(), solution)

    else:
        #permet de revenir à la grille d'origine
        grille.reset()
        # renvoie False pour dire que le niveau n'est pas completer et False pour reset la solution
        return (False, False)


# sauf pour jeux ont a tout mis au complet
# La triche est à False par défaut mais elle permet de savoir quelle coup jouer pour réussir (une maniere pour nous de tester le jeux)
def jeux(triche=False):

    choix = 0
    # permet de choisir si on veux les regle, jouer ou voir le tableau des score
    while choix != 1 :
        print()
        choix = choisir()
        if choix == 2:
            afficher_score()

        if choix == 3:
            presenter_jeu()
        print()

    # permet à l'utilisateur de choisir un style
    style = choisir_style()

    print("\nJouons !\n")

    # on rentre notre pseudo les espace et les speudo de moin de 3 caratère sont interdit
    pseudo = " "
    while pseudo == "" or " " in pseudo or len(pseudo) <= 3:
        pseudo = input("Quel est votre pseudo ? : ").lower()
        if pseudo == "" or " " in pseudo:
            print("Veuiller mettre que des caractères")

        elif len(pseudo) <= 3:
            print("Un pseudo de 4 caractères minimum stp")

    # on mets le temps total et  nb_coup_total à 0
    temps_total = 0
    nb_coup_total = 0

    # notre grille à une valeur par défaut, avec le style choisit
    grille = Grille([["J", "A"]], style)
    for lv in range(1, 10):

        # on genere une grille possible de plus en plus dificile et on recupere la solution et le nombre de coup minimum
        result = generer_grille_possible(grille, 10+(lv*2), 10+(lv*2), 20+lv, 5+lv)
        solution = result[0] # on enregistre la solution
        solution_ini = solution # on fait une copie de notre solution
        print(f"niveau {lv}:")
        # on affiche notre grille
        grille.afficher_grille()

        nb_coup = 0
        lv_fini = False
        # on regarde la date en seconde
        depart = time.time()

        while lv_fini is False:
            lv_result = choisir_direction(grille, solution, triche) # on recupere notre solution et si le niveau à été finit
            lv_fini = lv_result[0] # on recupere si le niveau à été finit
            if lv_result[1] is False:
                solution = solution_ini # on reset la solution si elle vaut False
            else:
                solution = lv_result[1] # on recupere notre solution
            nb_coup += 1 # on augmente notre nombre de coup fait
            grille.afficher_grille() #on affiche la grille au joueur

        fin = time.time() # Quand le niveau est finit on regarde la date en seconde
        temps = fin - depart # on les soustrait et on obtient le temps en seconde

        temps_total += temps # on aditionne le temps mis au temps total
        nb_coup_total += nb_coup_total # on aditionne le nombre de coup au total

        print(f"Bien jouer ! \nVous l'avez réalisé en {temps} seconde et en {nb_coup} coup(s)")
        print(f"La meilleur solution était en {result[1]} coup(s): {result[0]}")


        if arreter():
            print("Au revoir !")
            return -1

    # permet de calculer le score avec 4 chiffre deriere la virgule max
    score = round(100000000 / (nb_coup_total*6 + temps_total), 4)
    meilleur_score(temps_total, nb_coup_total, score, pseudo)

    print("Vous avez finit le jeux.")
    print("Félicitation vous avez perdu 10 minutes de votre vie pour ce jeu et lire ce message !")
    input()
    print("Merci d'avoir jouer :)")

if __name__ == "__main__":
    jeux()
    input("Press to leave")
    connection.close()