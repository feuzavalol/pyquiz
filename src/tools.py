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

# # Example usage
# s1 = "kitten"
# s2 = "sitting"
# s3 = "a sitting"
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s1, s2, damerau_levenshtein_distance(s1, s2)))
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s1, s3, damerau_levenshtein_distance(s1, s3)))
# print("Damerau-Levenshtein distance between '{}' and '{}': {}".format(s3, s2, damerau_levenshtein_distance(s3, s2)))
