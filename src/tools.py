import csv
import json
import random as rd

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

def convert_csv(path:str,nbcol:int): 
    """
    Gives the whole matrix of the csv file
    path : input file
    nbcol : number of columns of the csv file
    """
    with open(path,'r') as file:
        csvreader = csv.reader(file)
        result=[]
        for row in csvreader:
            temp = []
            for i in range(nbcol):
                temp.append(row)
            result.append(temp)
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
            print(matrix[i][0])
            writer.writerow(matrix[i][0])
        print("le nombre de mots est : "+str(len(matrix)))
        

def update(path_everything:str,path_other:str):
    """
    Updates the file 'path_everything' with the words from 'path_other'
    path_everything : file name containing all the words
    path_other : file name containing all the words you want to add
    The use of this function is strictly restricted to update the 'everything' file
    """
    if path_everything[len(path_everything) - 14:] != "everything.csv":
        assert False
    
    other_cards = convert_csv(path_other,1)
    everything_cards = convert_csv(path_everything,1)

    for item in other_cards:
        if item in everything_cards:
            pass
        else:
            everything_cards.append(item)
    fill_csv(path_everything,everything_cards)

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