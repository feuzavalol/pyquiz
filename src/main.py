"""
Ce projet a pour but de remplacer Quizlet car pay-to-win
Il n'y a pour l'instant que le mode TEST qui demande des réponses écrites et propose une correction et un score
Il faut donc donner en argument le fichier de cartes et le nombre de cartes souhaité
"""

import random as rd
import sys
import time 
import colors as c
import tools
import os

seed = round(time.time())

if len(sys.argv) <= 1:
    path = str(input("Quel fichier voulez vous utiliser : "))
    nombre_de_cartes = int(input("Quel nombre de cartes voulez vous traiter : "))
    langage = str(input("Dans quelle langue voulez vous que ces cartes vous soient présentées (fr/eng): "))
elif len(sys.argv) <= 2:
    path = sys.argv[1]
    nombre_de_cartes = int(input("Quel nombre de cartes voulez vous traiter : "))
    langage = str(input("Dans quelle langue voulez vous que ces cartes vous soient présentées (fr/eng): "))
elif len(sys.argv) <= 3:
    path = sys.argv[1]
    nombre_de_cartes = sys.argv[2]
    langage = str(input("Dans quelle langue voulez vous que ces cartes vous soient présentées (fr/eng): "))
else:
    path = sys.argv[1]
    nombre_de_cartes = int(sys.argv[2])
    langage = sys.argv[3]
rd.seed(seed)

def affiche(couple,i):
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

def normalize(string:str):
    """
    Normalise la chaîne de caractères en entrée
    """
    return "".join(letter.lower() for letter in string if letter.isalnum())

def extended_normalize(l:list):
    """
    Normalise la liste de chaînes de caractères en entrée
    """
    return [normalize(word) for word in l]

def get_closest(s:str,l:list):
    """
    Renvoie la distance au mot le plus proche de s présent dans la liste l
    et l'indice de ce mot dans la liste
    """
    if l == []:
        return -1,tools.damerau_levenshtein_distance(s,"") # Il n'y a plus de mots pour effectuer la comparaison
    indice = -1
    distance = 100000 # Valeur arbitrairement grande, un mot ne faisant pas 100000 caractères de long
    for i in range(len(l)):
        d = tools.damerau_levenshtein_distance(l[i],s)
        if d < distance:
            distance = d
            indice = i
    return (indice,distance)

def compare(str1,str2):
    """
    Compare deux chaînes de caractères et renvoie la distance entre ces chaînes
    """
    answer = extended_normalize(str1.split())
    user = extended_normalize(str2.split())
    total_distance = 0
    for correct_word in answer:
        indice, distance = get_closest(correct_word,user)
        if distance <= 2 and user != []: # Le mot correct le plus proche est le bon, à deux approximation près
            user.pop(indice) # On l'enlève de la liste
            total_distance += distance
        else: # Le mot n'a pas été trouvé dans la liste
            total_distance += distance 
    return total_distance

def format(mat):
    """
    La matrice obtenue du CSV est moche, cette fonction corrige ce défaut
    """
    res = []
    for i in range(len(mat)):
        res.append([mat[i][0][0].replace(";",","),mat[i][0][1].replace(";",",")]) 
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
    Le score doit être formaté : [[valeur donnée, réponse attendue, réponse du joueur, succès],...]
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
    for i in range(n):
        given = cartes[sigma[i]][def_first]
        answer = cartes[sigma[i]][1-def_first]
        user_output = affiche(cartes[sigma[i]],def_first)
        score.append([given,answer,user_output,compare(answer,user_output)])
    largeur = os.get_terminal_size().columns 
    print("\n"+int(largeur*0.15)*" "+int(largeur*0.7) * "="+"\n")
    affiche_score(score)
    

print("\n")
mat = format(tools.convert_csv(path,1))
test(mat,langage)

