# python 3.12 ou plus requis

import sqlite3
import time
import copy
import random


# Connect to the SQLite database
connection = sqlite3.connect("data.db")
cursor = connection.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS data (
    nom_du_joueur VARCHAR(64) PRIMARY KEY, 
    classement INTEGER, 
    score_final FLOAT(4), 
    nombre_de_coup INTEGER, 
    temps INTEGER
);
""")

connection.commit()


class Grille:
    def __init__(self, grille, style):
        self.grille = grille
        self.couleurs = style.get_couleurs()  # dic des couleurs
        self.symboles = style.get_symboles()  # dic des symboles
        self.y, self.x = self.position_joueur()

        self.grille_ini = copy.deepcopy(grille)

    def set_grille(self, grille):
        self.grille = grille
        self.grille_ini = copy.deepcopy(grille)
        self.y, self.x = self.position_joueur()


    def set_position(self, y, x):
        self.grille[self.y][self.x] = "X"
        self.y, self.x = y, x
        self.grille[self.y][self.x] = "J"


    def reset(self):
        self.grille = copy.deepcopy(self.grille_ini)
        self.y, self.x = self.position_joueur()


    def afficher_grille(self):
        for ligne in self.grille:
            for symbole in ligne:
                symbole = self.symboles[symbole]
                couleur = self.couleurs[symbole]
                print(f"{couleur}{symbole}", end=" ")
            print("\033[0m")
        print()

    def position_joueur(self):  # AT renvoie un tupple avec le y du joueur  et son x
        y = 0
        for ligne in self.grille:
            x = 0
            for caractere in ligne:
                if caractere == "J":
                    return y, x

                x += 1

            y += 1

    def position_drapeau(self):  # AT renvoie un tupple avec le y du drapeau  et son x
        y = 0
        for ligne in self.grille:
            x = 0
            for caractere in ligne:
                if caractere == "A":
                    return y, x

                x += 1

            y += 1

    def collision(self, case_suivante):  # AT
        if case_suivante == "M":
            return True
        return False

    def est_arriver(self, case_suivante):
        if case_suivante == "A":
            return True
        return False

    def droite_ou_gauche(self, val):  # -1: gauche et 1: droite
        x_ini = self.x

        case_suivante = self.grille[self.y][self.x + val]

        while not self.est_arriver(case_suivante) and not self.collision(case_suivante):
            self.x += val
            case_suivante = self.grille[self.y][self.x + val]

        if self.est_arriver(case_suivante):
            self.x += val
            self.grille[self.y][self.x] = "J"
            self.grille[self.y][x_ini] = "X"
            return True

        else:
            self.grille[self.y][x_ini] = "X"
            self.grille[self.y][self.x] = "J"
            return False

    def haut_ou_bas(self, val):  # -1 pour le haut et 1 pour le bas
        y_ini = self.y

        case_suivante = self.grille[self.y + val][self.x]

        while not self.est_arriver(case_suivante) and not self.collision(case_suivante):
            self.y += val
            case_suivante = self.grille[self.y + val][self.x]

        if self.est_arriver(case_suivante):
            self.y += val
            self.grille[self.y][self.x] = "J"
            self.grille[y_ini][self.x] = "X"
            return True

        else:
            self.grille[y_ini][self.x] = "X"
            self.grille[self.y][self.x] = "J"
            return False

    def peut_aller_gauche_ou_droite(self, val):  # -1 pour gauche 1 pour droite
        y, x = self.position_joueur()
        case_suivante = self.grille[y][x + val]
        return self.collision(case_suivante) == False

    def peut_aller_haut_ou_bas(self, val):  # -1 pour le haut et 1 pour le bas
        y, x = self.position_joueur()
        case_suivante = self.grille[y + val][x]
        return self.collision(case_suivante) == False

    def peut_aller_gauche(self):
        return self.peut_aller_gauche_ou_droite(-1)

    def peut_aller_droite(self):
        return self.peut_aller_gauche_ou_droite(1)

    def peut_aller_haut(self):
        return self.peut_aller_haut_ou_bas(-1)

    def peut_aller_bas(self):
        return self.peut_aller_haut_ou_bas(1)

    def aller_en_bas(self):  # T
        return self.haut_ou_bas(1)

    def aller_en_haut(self):
        return self.haut_ou_bas(-1)

    def aller_a_droite(self):  # A
        return self.droite_ou_gauche(1)

    def aller_a_gauche(self):  # A
        return self.droite_ou_gauche(-1)


class CreeStyle: # prend des listes avec en premiere valeur un symbole et en deuxieme une couleur

    def __init__(self, M, X, J, A):
        self.symboles ={
            "M": M[0], "X": X[0], "J": J[0], "A": A[0]
        }

        self.couleurs = {
            self.symboles["M"]: M[1],
            self.symboles["X"]: X[1],
            self.symboles["J"]: J[1],
            self.symboles["A"]: A[1],
        }

    def get_couleurs(self):
        return self.couleurs

    def get_symboles(self):
        return self.symboles


def niveaux():  # prend en parametre un nombre et renvoie le niveau correspondant et le nb de niveaux dans une liste
    grille = [
        ["M", "M", "M", "M", "M"],
        ["M", "A", "X", "X", "M"],
        ["M", "X", "X", "X", "M"],
        ["M", "X", "X", "X", "M"],
        ["M", "X", "X", "X", "M"],
        ["M", "X", "X", "J", "M"],
        ["M", "M", "M", "M", "M"]
    ]
    return grille


def choisir_style(): # renvoie le style choisit par l'utilisateur
    # on crée des style préfait
    style1 = CreeStyle(["|", "\033[34m"], ["X", "\033[36m"], ["J", "\033[33m"], ["A", "\033[31m"])
    style2 = CreeStyle(["T", "\033[37m"], ["U", "\033[34m"], ["F", "\033[32m"], ["H", "\033[35m"])
    style3 = CreeStyle(["I", "\033[35m"], ["O", "\033[36m"], ["P", "\033[34m"], ["B", "\033[32m"])
    style4 = CreeStyle(["|", "\033[34m"], ["X", "\033[36m"], ["J", "\033[31m"], ["A", "\033[33m"])
    style5 = CreeStyle(["|", "\033[34m"], [" ", "\033[36m"], ["J", "\033[31m"], ["A", "\033[33m"])
    style6 = CreeStyle(["#", "\033[34m"], [" ", "\033[36m"], ["J", "\033[33m"], ["A", "\033[31m"])
    # on les mets dans une liste
    l_style = [style1, style2, style3, style4, style5, style6]

    # on affiche les grilles avec les différents style
    i = 1
    for style in l_style:
        print(f"{i})")
        Grille(niveaux(), style).afficher_grille() # on crée l'objet grille que l'on va afficher directement
        print("------------------------------------")
        i+=1


    choix = -1
    print("Les valeur du bord de la grille sont des murs, les plus nombreuses sont le sol, la valeur en bas à droite au dessus du mur est le joueur, et la dernière est la case d'arriver")
            # le nb de grille de niveaux
    while choix > len(l_style) or choix <= 0: # tant que le choix et strictement supérieur au nombre de choix disponible ou qu'il est = à 0
        try: # on va essayer le programe suivant et si il y a une erreur on fait le exept
            choix = int(input("Choisissez un style parmi la liste de style prédéfinie : "))

            if choix > len(l_style) or choix <= 0:
                print("Veuillez choisir un style existant ")

        except ValueError:
            print("Veuillez rentrer une valeur valide")


    return l_style[choix-1]


def choisir_direction(grille, solution, triche_activer=False): # A demande et effectue le déplacement
    print("Vous avez le choix entre : \nz) aller en haut \ns) aller en bas \nd) aller à droite \nq) aller à gauche \nf) reset")

    rep = "p"
    choix_possible = "zsdqf"
    signification = {"z": "H", "d": "D", "q": "G", "s": "B", "f": "reset"}

    if triche_activer:
        print(solution[0])

    while not rep in choix_possible or rep == "":
        rep = input("Choisissez une direction : ")

        if not rep in choix_possible:
            print("Veuillez entrer une valeur valide.\n")

    if signification[rep] == solution[0] and len(solution) > 1 and triche_activer:
        solution = solution[1:]

    if rep == "z":
        return (grille.aller_en_haut(), solution)

    elif rep == "s":
        return (grille.aller_en_bas(), solution)

    elif rep == "d":
        return (grille.aller_a_droite(), solution)

    elif rep == "q":
        return (grille.aller_a_gauche(), solution)

    else:
        grille.reset()
        return (False, False)


def presenter_jeu():
    print("Voici les règle du jeux :")
    print("\nVous êtes dans une grille avec un sol glissant."
            "\nC'est à dire que vous avancez tant qu'il n'y a pas de mur."
            "\nVous choisissez entre haut, bas, droite ou gauche à chaque tour."
            "\nVotre but est d'arriver sur la case d'arriver qui n'est bien sur pas glissante"
            "\nVous passerez ensuite au niveau suivant."
                  )
    input("\n\x1B[3mpress to continue :) \x1B[0m")


def arreter():
    rep = ""
    while rep != "o" and rep != "n":
        rep = input("Voulez vous continuer ? (si vous quittez les données ne seront pas sauvegarder) o/n :").lower()
        if rep != "o" and  rep.lower() != "n":
            print("Veuillez répondre 'o' pour 'oui' ou 'n' pour 'non'")

        elif rep == "o":
            return False

        else:
            return True


def meilleur_score(temps_total, nb_coup_total, score, pseudo):
    # Sélectionne les scores existants pour ce joueur
    cursor.execute("SELECT score_final, nom_du_joueur FROM data WHERE nom_du_joueur = ?", (pseudo,))
    resultats = cursor.fetchone()
    print(f"score : {score}")
    if resultats:
        score_existant = resultats[0]
        if score > score_existant:
            cursor.execute("""
            UPDATE data SET score_final = ?, nombre_de_coup = ?, temps = ?
            WHERE nom_du_joueur = ?
            """, (score, nb_coup_total, temps_total, pseudo))
            print(f"Vous avez battu votre record!")
            connection.commit()
        else:
            print(f"Votre record actuel est de {score_existant}. Essayez encore !")
    else:
        # Ajout d'un nouveau joueur
        cursor.execute("""
        INSERT INTO data (nom_du_joueur, classement, score_final, nombre_de_coup, temps)
        VALUES (?, NULL, ?, ?, ?);
        """, (pseudo, score, nb_coup_total, temps_total))
        print(f"Nouveau joueur ajouté : {pseudo} avec un score de {score} !")

        afficher_score()


def afficher_score():
    # Mise à jour du classement
    cursor.execute("SELECT rowid, nom_du_joueur, score_final FROM data ORDER BY score_final DESC")
    resultats = cursor.fetchall()
    for i, (rowid, nom_du_joueur, score_final) in enumerate(resultats, start=1):
        cursor.execute("UPDATE data SET classement = ? WHERE rowid = ?", (i, rowid))
        print(f"{i}er : {nom_du_joueur} - {score_final}")

    connection.commit()


def choisir():
    rep = 0
    while 1 > rep or rep > 3:
        try:
            print()
            rep = int(input("Que voulez vous faire \n1)Jouer\n2)Voir les score\n3)Avoir les regles du jeux\n>"))
            if  1 > rep or rep > 3:
                print("Veillez rentrez un choix valide")

        except ValueError:
            print("Veillez rentrer une valeur correct")

    return rep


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
    j_ini = grille.position_joueur()  # notre position de départ

    voisin_sommet = [[(j_ini), possible(grille)]]  # le sommeet de départ avec ses voisin possible pas encore explorer
    sommet_visite = [j_ini]  # sommet est visité donc pas besoin de le revisiter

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


def dijkstra(liste_adjacence, depart, arrivee):
    try:
        distances = {}  # distance minimal pour atteindre chaque sommet
        predecesseurs = {}  # permet de construire le chemin
        non_visites = []  # liste des sommets a explorer

        # permet d'avoir tout les sommets
        for sommet, _ in liste_adjacence:
            distances[sommet] = float('inf') # on part du principe que la distance pour aller à ce sommet est infinit
            predecesseurs[sommet] = None
            non_visites.append(sommet)

        distances[depart] = 0  # distance de depart

        # tant qu'il reste des sommets à visiter
        while non_visites:
            # selectionner le sommet avec la plus petite distance
            sommet_actuel = min(non_visites, key=lambda s: distances[s])  #permet de selectionner le sommet non visiter ayant la plus petite distance depuis le point de départ.

            # Si on atteint la destination, on arrête
            if sommet_actuel == arrivee:
                break

            # Retirer le sommet des non visités
            non_visites.remove(sommet_actuel)

            # Mettre à jour les distances des voisins
            for sommet, voisins in liste_adjacence:
                if sommet == sommet_actuel:  # Trouver le bon sommet
                    for voisin in voisins:
                        nouvelle_distance = distances[sommet_actuel] + 1  # Cout toujours égal à 1

                        # Mise à jour si une distance plus courte est trouvée
                        if nouvelle_distance < distances[voisin]:
                            distances[voisin] = nouvelle_distance
                            predecesseurs[voisin] = sommet_actuel
                    break  # Sortir dès qu'on a trouvé les voisins du sommet actuel

        # reconstruire le chemin
        chemin = []
        sommet = arrivee
        while sommet is not None:
            chemin.append(sommet)
            sommet = predecesseurs[sommet]


        result_chemin = list(reversed(chemin))
        chemin_direction = ""
        sommet_actu = result_chemin[0]
        for sommet in result_chemin[1:]:
            if sommet_actu[0] > sommet[0]:
                chemin_direction += "H"

            elif sommet_actu[0] < sommet[0]:
                chemin_direction += "B"

            elif sommet_actu[1] > sommet[1]:
                chemin_direction += "G"

            else:
                chemin_direction += "D"

            sommet_actu = sommet


        return (chemin_direction, distances[arrivee])

    except:
        return (-1, -1)


def generer_grille(largeur, hauteur, pourcentage):
    g = []
    g.append(["M"]*largeur)
    for i in range(hauteur-2):
        g.append(["M"] + ["X"]*(largeur-2) + ["M"])
    g.append(["M"] * largeur)


    y_j, x_j = random.randint(1, hauteur - 2), random.randint(1, largeur - 2)
    g[y_j][x_j] = "J"
    (y_a, x_a) = (y_j, x_j)
    while (y_a, x_a) == (y_j, x_j):
        y_a, x_a = random.randint(1, hauteur - 2), random.randint(1, largeur - 2)

    g[y_a][x_a] = "A"

    nb_mur = int((largeur-1)*(hauteur-1)*(pourcentage/100))

    i = 0
    while i != nb_mur:
        y, x = random.randint(1, hauteur - 2), random.randint(1, largeur - 2)
        if g[y][x] == "X":
            g[y][x] = "M"
            i += 1

    return g


# permet generer une grille possible en prennant en parametre notre classe grille, et renvoie la solution et le nombre de coup minimum
def generer_grille_possible(g, largeur, hauteur, pourcentage, nb_coup_minimum):

    solution = -1
    mini = 0
    while solution == -1 or mini < nb_coup_minimum:
        grille = generer_grille(largeur, hauteur, pourcentage)
        g.set_grille(grille)
        voisin_sommet = parcour(g)
        result = dijkstra(voisin_sommet, g.position_joueur(), g.position_drapeau())
        solution, mini = result[0], result[1]

    return solution, mini

def jeux(triche=False):

    choix = 0

    while choix != 1 :
        print()
        choix = choisir()
        if choix == 2:
            afficher_score()

        if choix == 3:
            presenter_jeu()
        print()

    style = choisir_style()

    print("\nJouons !\n")

    pseudo = " "
    while pseudo == "" or " " in pseudo or len(pseudo) <= 3:
        pseudo = input("Quel est votre pseudo ? : ").lower()
        if pseudo == "" or " " in pseudo:
            print("Veuiller mettre que des caractères")

        elif len(pseudo) <= 3:
            print("Un pseudo de 4 caractères minimum stp")

    temps_total = 0
    nb_coup_total = 0

    grille = Grille([["J", "A"]], style)
    for lv in range(1, 10):

        result = generer_grille_possible(grille, 10+(lv*2), 10+(lv*2), 20+lv, 5+lv)
        solution = result[0]
        solution_ini = solution
        print(f"niveau {lv}:")
        grille.afficher_grille()

        nb_coup = 0
        lv_fini = False

        depart = time.time()

        while lv_fini is False:
            lv_result = choisir_direction(grille, solution, triche)
            lv_fini = lv_result[0]
            if lv_result[1] is False:
                solution = solution_ini
            else:
                solution = lv_result[1]
            nb_coup += 1
            grille.afficher_grille()

        fin = time.time()
        temps = fin - depart

        temps_total += temps
        nb_coup_total += nb_coup_total

        print(f"Bien jouer ! \nVous l'avez réalisé en {temps} seconde et en {nb_coup} coup(s)")
        print(f"La meilleur solution était en {result[1]} coup(s): {result[0]}")


        if arreter():
            print("Au revoir !")
            return -1

    print(f"{temps_total}seconde, {nb_coup_total}coup")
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









