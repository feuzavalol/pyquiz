"""
Ce projet a pour but de remplacer Quizlet car pay-to-win
Il n'y a pour l'instant que le mode TEST qui demande des réponses écrites et propose une correction et un score
Il faut donc donner en argument le fichier de cartes et le nombre de cartes souhaité
"""

import random as rd
import time 
import colors as c
import tools
import os
import sys

seed = round(time.time())

if len(sys.argv) >= 2:
    path = sys.argv[1]
else:
    path = str(input("Quel fichier voulez vous utiliser : "))
if len(sys.argv) >= 3:
    nombre_de_cartes = int(sys.argv[2])
else:
    nombre_de_cartes = int(input("Quel nombre de cartes voulez vous traiter : "))
if len(sys.argv) >= 4:
    langage = sys.argv[3]
else:
    langage = str(input("Dans quelle langue voulez vous que ces cartes vous soient présentées (fr/eng): "))
if len(sys.argv) >= 5:
    save = sys.argv[4] == "o"
else:
    save = str(input("Voulez vous que votre tentative et votre score soient sauvegardés (o/n): ")) == "o"

if path[-4:] != ".csv": # Ajout de l'extension du fichier si inexistante
    path = path + ".csv"

rd.seed(seed)

def fetch(couple,i):
    """
    Affiche joliment la définition et attend une réponse de l'utilisateur
    couple : [clef,valeur]
    i = 0 ou 1
    """
    largeur =os.get_terminal_size().columns 
    print("\033[2A", end="")
    couple[i].replace(";",",")
    print(" "*largeur+"\n"+ "\033[1A", end="")
    print(couple[i].replace(";",","))
    print(" "*largeur+"\n"+ "\033[1A", end="")
    reponse = str(input("-> "))
    return reponse

def format(mat):
    """
    La matrice obtenue du CSV est moche à cause du format CSV, cette fonction corrige ce défaut
    """
    res = []
    for i in range(len(mat)):
        temp = [mat[i][0].replace(";",","),mat[i][1].replace(";",",")]
        if len(mat[i]) == 3: # Impossible (pour l'instant) que les cartes soient plus grandes
            temp.append(mat[i][2])
        res.append(temp) 
    return res

def score_final(score):
    """
    Renvoie le nombre de point du joueur
    """
    res = 0
    for i in range(len(score)):
        if score[i][3] == 0: # Réponse exacte
            res += 1
        elif score[i][3] <= 1: # Réponse presque bonne
            res += 0.5
    return res

def tri(score):
    """
    Tri la liste des réponses du joueur afin d'afficher : 
     - Les erreurs (rouge) en dernier dans le terminal 
     - Les approximations (orange) juste avant
    """
    for i in range(len(score)-1):
        for j in range(len(score)-i-1):
            if score[j][3] > score[j+1][3]: # La réponse j est fausse
                score[j],score[j+1] = score[j+1],score[j] # On echange les places

def affiche_score(score):
    """
    Affiche le score du joueur à la fin de sa partie
    Le score doit être formaté : [[question posée, réponse attendue, réponse du joueur, score],...]
    """
    tri(score)
    for i in range(len(score)):
        if score[i][3] == 0: # La distance entre les chaînes de caractères est nulle
            print(c.CGREEN + score[i][0]+ " -> "+ score[i][1]+c.CBOLD+" ✔")
        elif score[i][3] <= 1:  # Les deux chaînes de caractères sont pratiquement identiques
            print(c.CYELLOW + score[i][0] + " -> " + score[i][1]+ " ≈ " + score[i][2]+c.CBOLD+" ~")
        else:
            if score[i][2] :
                print(c.CRED + score[i][0] + " -> " + score[i][1]+ " ≠ " + score[i][2]+c.CBOLD+" X")
            else:
                print(c.CRED + score[i][0] + " -> " + score[i][1]+c.CBOLD+" X")
        print(c.CEND)
    print("Score final : "+str(score_final(score))+"/"+str(nombre_de_cartes))
    
def test(cartes:list,langage:str):
    """
    def_first = 0 <=> fr donné
    def_first = 1 <=> en donné
    """
    def_first = int(langage == "eng")
    n = min(nombre_de_cartes,len(cartes))
    score = []
    sigma = tools.permutation(len(cartes))
    cartes = tools.get_list(sigma,cartes)
    for i in range(n):
        given = cartes[i][def_first]
        answer = cartes[i][1-def_first]
        user_output = fetch(cartes[i],def_first)
        score.append([given,answer,user_output,tools.compare(answer,user_output)])
    largeur = os.get_terminal_size().columns 
    print("\n"+int(largeur*0.15)*" "+int(largeur*0.7) * "="+"\n")
    affiche_score(score)
    if save:
        tools.save_score(path,score)
    
print("\n")
tools.decrease(path) # Already solved words will come back
mat = format(tools.convert_csv(path))

if len(mat[-1]) <= 2:
    tools.reset(path) # Used to ensure good reading of the CSV file 
    mat = format(tools.convert_csv(path))
test(mat,langage)

