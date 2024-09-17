"""
Ce projet a pour but de remplacer Quizlet car pay-to-win
Il n'y a pour l'instant que le mode TEST qui demande des réponses écrites et propose une correction et un score
Il faut donc donner en argument le fichier de cards et le nombre de cards souhaité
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
    number_of_cards = int(sys.argv[2])
else:
    number_of_cards = int(input("Quel nombre de cards voulez vous traiter : "))
if len(sys.argv) >= 4:
    language = sys.argv[3]
else:
    language = str(input("Dans quelle langue voulez vous que ces cards vous soient présentées (fr/eng): "))
if len(sys.argv) >= 5:
    save = sys.argv[4] == "o"
else:
    save = str(input("Voulez vous que votre tentative et votre score soient sauvegardés (o/n): ")) == "o"

if path[-4:] != ".csv": # Ajout de l'extension du fichier si inexistante
    path = path + ".csv"

rd.seed(seed)

def fetch(pair,i):
    """
    Displays the definition nicely and waits for a response from the user
    pair: [key,value]
    i = 0 or 1
    """
    width =os.get_terminal_size().columns 
    print("\033[2A", end="")
    pair[i].replace(";",",")
    print(" "*width+"\n"+ "\033[1A", end="")
    print(pair[i].replace(";",","))
    print(" "*width+"\n"+ "\033[1A", end="")
    answer = str(input("-> "))
    return answer

def format(mat):
    """
    The matrix obtained from the CSV is ugly because of the CSV format. This function corrects this defect.
    """
    res = []
    for i in range(len(mat)):
        temp = [mat[i][0].replace(";",","),mat[i][1].replace(";",",")]
        if len(mat[i]) == 3:
            temp.append(mat[i][2])
        res.append(temp) 
    return res

def final_score(score):
    """
    Returns the player's number of points
    """
    res = 0
    for i in range(len(score)):
        if score[i][3] == 0: # Correct answer
            res += 1
        elif score[i][3] <= 1: # Almost correct answer
            res += 0.5
    return res

def tri(score):
    """
    Sort the list of player responses to display : 
     - Errors (red) last in the terminal 
     - Approximations (orange) just before
    """
    for i in range(len(score)-1):
        for j in range(len(score)-i-1):
            if score[j][3] > score[j+1][3]: # La réponse j est fausse
                score[j],score[j+1] = score[j+1],score[j] # On echange les places

def display_score(score):
    """
    Displays the player's score at the end of the game
    The score must be formatted: [[question asked, expected answer, player answer, score],...].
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
    print("Score final : "+str(final_score(score))+"/"+str(number_of_cards))
    
def test(cards:list,language:str):
    """
    def_first = 0 <=> fr donné
    def_first = 1 <=> en donné
    """
    def_first = 1 - int(language == "fr")
    n = min(number_of_cards,len(cards))
    score = []
    sigma = tools.permutation(len(cards))
    cards = tools.get_list(sigma,cards)
    for i in range(n):
        given = cards[i][def_first]
        answer = cards[i][1-def_first]
        user_output = fetch(cards[i],def_first)
        score.append([given,answer,user_output,tools.compare(answer,user_output)])
    width = os.get_terminal_size().columns 
    print("\n"+int(width*0.15)*" "+int(width*0.7) * "="+"\n")
    display_score(score)
    if save:
        tools.save_score(path,score)
    
print("\n")
tools.routine(path)
mat = format(tools.convert_csv(path))

if len(mat[-1]) <= 2:
    tools.reset(path) # Used to ensure good reading of the CSV file 
    mat = format(tools.convert_csv(path))
test(mat,language)

