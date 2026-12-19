import csv
# import json
import random as rd
import numpy as np
import math
import pandas as pd

def damerau_levenshtein_distance(s1, s2):
    """
    Returns the Damerau-Levenshtein distance between two strings
    This makes it easier to compare two strings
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

def convert_csv(file_path):
    """
    Gives the whole matrix of the csv file
    path : input file
    nbcol : number of columns of the csv file
    """
    csvreader = pd.read_csv(file_path,header = None)
    result = csvreader.values.tolist()
    return result

def fill_csv(path:str,matrix:list):
    """
    Overwrite the csv file by writing the matrix 'matrix' in it
    path : path of file rewritten
    matrix : data that you want stored
    """
    df = pd.DataFrame(matrix)
    df.to_csv(path,index = False, header = False)

# def extract_cards(file_path:str):
#     """
#     Return a matrix containing all the content of file_path in JSON
#     NOT USEFUL FOR THIS PROJECT YET
#     """
#     file = open(file_path,encoding = 'UTF-8')
#     cards = json.load(file)
#     cards = []
#     for item in (cards['valeurs']):
#         cards.append([item['francais'],item["anglais"]])
#     file.close()
#     return cards

def permutation(n:int):
    """
    Returns a permutation of the set [|0,n-1|] in O(n)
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

def get_list(sigma:list,cards:list):
    """
    Returns a list sorted first according to the order defined by the sigma permutation and then by the scores of each word
    sigma : permutation of [|0,n-1|]
    cards : n cards
    """
    new_cards = []
    for i in range(len(cards)):
        new_cards.append(cards[sigma[i]])
    new_cards.sort(key = lambda l : l[2])
    return new_cards

def routine(path:str):
    """
    Decreases the card score each time the program is used
    Ensures greater score security by adding a default score of 0 while checking that each word has its translation
    """
    cards = convert_csv(path)
    for i in range(len(cards)):
        if len(cards[i]) == 2: 
            cards[i].append('0')
            cards[i][2] = str(max(0,int(float(cards[i][2])) - math.floor(len(cards)/7)))
        elif len(cards[i]) < 2:
            print("Il manque un mot à la ligne "+str(i))
            assert False # the program cannot go on if a word is missing in a file
        else:
            if np.isnan(cards[i][2]):
                # ensures that there will be no attempt at converting a NaN into a float
                cards[i][2] = 0
            cards[i][2] = str(max(0,int(float(cards[i][2])) - math.floor(len(cards)/7)))
    fill_csv(path,cards)
    
def is_in(item,list):
    for triplet in list:
        if item[0] == triplet[0] and item[1] == triplet[1] and int(item[2]) == int(triplet[2]):
            return True
    return False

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
    # ajout de la protection afin d'éviter les doublons
    new_cards = []
    for item in other_cards:
        if len(item) <= 2:
            item.append("0")
        else:
            item[2] = "0"
        new_cards.append(item)
    other_cards = new_cards 
    everything_cards = convert_csv(path_everything)
    for item in other_cards:
        if is_in(item,everything_cards):
            pass
        else:
            everything_cards.append(item)
    fill_csv(path_everything,everything_cards)
    print("The everything file has been updated")

def reset(path:str):
    """
    Reset the word score of the path file
    """
    cards = convert_csv(path)
    new_cards = []
    for item in cards:
        if len(item) <= 2:
            item.append("0")
        else:
            item[2] = "0"
        new_cards.append(item)
    fill_csv(path,new_cards)

def remove_score(path:str):
    """
    Removes the last column of the selected csv file, thereby removing the score functionality
    """
    reset(path) # Added safety
    cards = convert_csv(path)
    new_cards = []
    for item in cards:
        item.pop()
        new_cards.append(item)
    fill_csv(path,new_cards)

def normalize(string:str):
    """
    Normalizes the input string
    """
    return "".join(letter.lower() for letter in string if letter.isalnum())

def extended_normalize(l:list):
    """
    Normalise the list of input strings
    """
    return [normalize(word) for word in l]

def get_closest(s:str,l:list):
    """
    Returns the distance to the closest word to 's' in the list 'l'
    and the index of this word in the list
    """
    if l == []:
        return -1,damerau_levenshtein_distance(s,"") # No more words to do the comparison
    index = -1
    distance = 100000 # Arbitrary big number, a word will not be 10000 characters long
    for i in range(len(l)):
        d = damerau_levenshtein_distance(l[i],s)
        if d < distance:
            distance = d
            index = i
    return (index,distance)

def cut(str):
    """
    Returns the string in an array containing the string in pieces delimited by ";" or ","
    For example : "abcde,fghij;klmno;" becomes ["abcde,","fghij;","klmno;"]
    This part is crucial when it comes to languages where order in a sentence matters, such as german
    """
    result = []
    i = 0
    for j in range(len(str)):
        if j == len(str)-1:
            result.append(str[i:j+1])
        elif str[j] == "," or str[j] == ";":
            result.append(str[i:j+1])
            i = j + 1
    return result

def compare(str1,str2):
    """
    Compares two character strings and returns the distance between them
    """
    answer = extended_normalize(cut(str1))
    user = extended_normalize(cut(str2))
    total_distance = 0
    for correct_word in answer:
        index, distance = get_closest(correct_word,user)
        if distance <= 2 and user != []: # The nearest correct word is the correct one, to within two approximations
            user.pop(index) # Remove it from the list
            total_distance += distance
        else: # The word was not found in the list
            total_distance += distance 
    return total_distance

def save_score(path:str,score:list):
    """
    Saves the user's score
    """
    cards = convert_csv(path)
    new_cards = []
    default_score = len(cards)/np.sqrt(2)
    for item in cards:
        for answer in score:
            if compare(item[0],answer[0]) == 0 or compare(item[0],answer[1]) == 0: 
                # Card update
                if answer[3] <= 1:
                    item[2] = math.floor(default_score*(1-(answer[3])/2))
                    # The player was - almost - right, the card is removed from the pool
                elif answer[3] > 1:
                    item[2] = 0 # the player has made a mistake, the card is back in the pool
        new_cards.append(item)
    fill_csv(path,new_cards)

# # Use when you want a whole reset on your scores 
# reset("vocabulaire/poetic.csv")
# reset("vocabulaire/everything.csv")
# reset("vocabulaire/general.csv")
# reset("vocabulaire/crucial.csv")

# Use when update is needed for the everything file
# update("vocabulaire/everything.csv","vocabulaire/poetic.csv")
# update("vocabulaire/everything.csv","vocabulaire/general.csv")
# update("vocabulaire/everything.csv","vocabulaire/idioms.csv")

# # Example usage of Damerau Levenshtein
# s1 = "kitten"
# s2 = "sitting"
# s3 = "a sitting"
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s1, s2, damerau_levenshtein_distance(s1, s2)))
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s1, s3, damerau_levenshtein_distance(s1, s3)))
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s3, s2, damerau_levenshtein_distance(s3, s2)))