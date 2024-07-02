import csv
import json
import random as rd
import numpy as np
import math

def damerau_levenshtein_distance(s1, s2):
    """
    Renvoies la distance de Damerau-Levenshtein entre deux chaînes de caractères
    Cela permet de comparer deux chaînes de caractères plus facilement
    """
    # Initialize a matrix to store the distances
    len_s1 = len(s1)
    len_s2 = len(s2)
    matrix = [[0] * (len_s2 + 1) for _ in range(len_s1 + 1)]

    # Initialize the first row and column
    for i in range(len_s1 + 1):
        matrix[i][0] = i
    for j in range(len_s2 + 1):
        matrix[0][j] = j

    # Fill in the rest of the matrix
    for i in range(1, len_s1 + 1):
        for j in range(1, len_s2 + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            matrix[i][j] = min(matrix[i - 1][j] + 1,            # Deletion
                               matrix[i][j - 1] + 1,            # Insertion
                               matrix[i - 1][j - 1] + cost)    # Substitution

            # Check for transposition
            if i > 1 and j > 1 and s1[i - 1] == s2[j - 2] and s1[i - 2] == s2[j - 1]:
                matrix[i][j] = min(matrix[i][j], matrix[i - 2][j - 2] + cost)

    # Return the final distance
    return matrix[len_s1][len_s2]

def convert_csv(path:str): 
    """
    Gives the whole matrix of the csv file
    path : input file
    nbcol : number of columns of the csv file
    """
    with open(path,'r') as file:
        csvreader = csv.reader(file)
        result=[]
        for row in csvreader:
            result.append(row)
        file.close()
    return result

def extract_cards(file_path:str):
    """
    Return a matrix containing all the content of file_path in JSON
    """
    file = open(file_path,encoding = 'UTF-8')
    cards = json.load(file)
    cartes = []
    for item in (cards['valeurs']):
        cartes.append([item['francais'],item["anglais"]])
    file.close()
    return cartes

def permutation(n:int):
    """
    Renvoie une permutation de l'ensemble [|0,n-1|] en O(n)
    """
    if n < 1:
        return []
    permutation = []
    absent = [True for i in range(n)]
    while len(permutation) < n:
        i = rd.randint(0,n-1)
        if absent[i-1]:
            permutation.append(i)
            absent[i-1] = False
    return permutation

def fill_csv(path:str,matrix:list):
    """
    Overwrite the csv file by writing the matrix 'matrix' in it
    path : path of file rewritten
    matrix : data that you want stored
    """
    with open(path, 'w',newline = '') as csvfile:
        writer = csv.writer(csvfile)
        for i in range(len(matrix)):
            writer.writerow(matrix[i])
        # print("le nombre de mots est : "+str(len(matrix)))

def get_list(sigma:list,cartes:list):
    """
    Renvoie une liste triée d'abord selon l'ordre défini par la permutation sigma puis par les scores de chaque mot
    sigma : permutation de [|0,n-1|]
    cartes : n cartes
    """
    nouvelles_cartes = []
    for i in range(len(cartes)):
        nouvelles_cartes.append(cartes[sigma[i]])
        if len(cartes[sigma[i]]) <= 2 or len(cartes[sigma[i]]) > 3:
            # Permet de repérer les mots mal formatés
            print(cartes[sigma[i]])
            break
    nouvelles_cartes.sort(key = lambda l : l[2])
    return nouvelles_cartes

def decrease(path:str):
    cartes = convert_csv(path)
    for i in range(len(cartes)):
        # A chaque entraînement, toutes les cartes voient leur score baisser 
        cartes[i][2] = str(max(0,int(cartes[i][2]) - math.floor(len(cartes)/7)))
    fill_csv(path,cartes)
    
def update(path_everything:str,path_other:str):
    """
    Updates the file 'path_everything' with the words from 'path_other'
    path_everything : file name containing all the words
    path_other : file name containing all the words you want to add
    The use of this function is strictly restricted to update the 'everything' file
    Make sure the everything file is reset before use (as it will create duplicates otherwise)
    """
    if path_everything[len(path_everything) - 14:] != "everything.csv":
        assert False
    
    other_cards = convert_csv(path_other)
    # to ensure the reset of cards in the everything file and add protection regarding duplicates
    # ajoute de la protection afin d'éviter les doublons
    nouvelles_cartes = []
    for item in other_cards:
        if len(item) <= 2:
            item.append("0")
        else:
            item[2] = "0"
        nouvelles_cartes.append(item)
    other_cards = nouvelles_cartes 
    everything_cards = convert_csv(path_everything)
    for item in other_cards:
        print(item)
        if item in everything_cards:
            pass
        else:
            everything_cards.append(item)
    fill_csv(path_everything,everything_cards)
    print("Le fichier everything a bien été mis à jour")

def reset(path:str):
    """
    Reset le score des mots du fichier path
    """
    cartes = convert_csv(path)
    nouvelles_cartes = []
    for item in cartes:
        if len(item) <= 2:
            item.append("0")
        else:
            item[2] = "0"
        nouvelles_cartes.append(item)
    fill_csv(path,nouvelles_cartes)

def remove_score(path:str):
    """
    Retire la dernière colonne du fichier csv sélectionné, permettant de retirer la fonctionnalité de score
    """
    reset(path) # Permet de ne pas retirer des colonnes utiles du fichier csv malgré un appel de la fonction maladroit
    cartes = convert_csv(path)
    nouvelles_cartes = []
    for item in cartes:
        item.pop()
        nouvelles_cartes.append(item)
    fill_csv(path,nouvelles_cartes)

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
        return -1,damerau_levenshtein_distance(s,"") # Il n'y a plus de mots pour effectuer la comparaison
    indice = -1
    distance = 100000 # Valeur arbitrairement grande, un mot ne faisant pas 100000 caractères de long
    for i in range(len(l)):
        d = damerau_levenshtein_distance(l[i],s)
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

def save_score(path:str,score:list):
    """
    Permet de sauvegarder le score de l'utilisateur
    """
    cartes = convert_csv(path)
    nouvelles_cartes = []
    default_score = len(cartes)/np.sqrt(2)
    for item in cartes:
        for reponse in score:
            if compare(item[0],reponse[0]) == 0 or compare(item[0],reponse[1]) == 0: 
                # Update de la carte
                if reponse[3] <= 1:
                    item[2] = math.floor(default_score*(1-(reponse[3])/2))
                    # Le joueur a eu bon, ou presque, la carte est plus ou moins ecartée de la pool
                elif reponse[3] > 1:
                    item[2] = 0 # Le joueur s'est trompé, la carte revient dans la pool
        nouvelles_cartes.append(item)
    fill_csv(path,nouvelles_cartes)

# # Use when you want a whole reset on your scores 
# reset("vocabulaire/poetic.csv")
# reset("vocabulaire/everything.csv")
# reset("vocabulaire/general.csv")
# reset("vocabulaire/crucial.csv")

# # Use when update is needed for the everything file
# update("vocabulaire/everything.csv","vocabulaire/poetic.csv")
# update("vocabulaire/everything.csv","vocabulaire/general.csv")

# # Example usage of Damerau Levenshtein
# s1 = "kitten"
# s2 = "sitting"
# s3 = "a sitting"
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s1, s2, damerau_levenshtein_distance(s1, s2)))
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s1, s3, damerau_levenshtein_distance(s1, s3)))
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s3, s2, damerau_levenshtein_distance(s3, s2)))