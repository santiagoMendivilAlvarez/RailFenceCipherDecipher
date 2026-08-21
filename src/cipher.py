def encryptRailFence(text: str, key: int) -> str:
    """
    Encrypts the given text using the Rail Fence Cipher with the specified key.

    Args:
        text (str): The plaintext to be encrypted.
        key (int): The number of rails to use for the cipher.
    
    Returns:
        str: The encrypted ciphertext.
    """
    # create the matrix to cipher
    # plain text key = rows ,
    # length(text) = columns
    # filling the rail matrix
    # to distinguish filled
    # spaces from blank ones
    rail = [['\n' for i in range(len(text))]
                for j in range(key)]
    
    # to find the direction
    dir_down = False
    row, col = 0, 0
    
    for i in range(len(text)): # 21
        
        # check the direction of flow
        # reverse the direction if we've just
        # filled the top or bottom rail
        if (row == 0) or (row == key - 1): # 2 = 1
            dir_down = not dir_down # True
        
        # fill the corresponding alphabet
        rail[row][col] = text[i]
        col += 1
        
        # find the next row using
        # direction flag
        if dir_down:
            row += 1
        else:
            row -= 1
    # now we can construct the cipher
    # using the rail matrix
    result = []
    for i in range(key): # 2
        for j in range(len(text)): # 21
            if rail[i][j] != '\n':
                result.append(rail[i][j])
    return("" . join(result))
    
if __name__ == "__main__":

    import random
    word = str(input("Enter a word to encrypt: "))
    option = random.randint(2, len(word) // 2 - 1 ) # -1 to avoid the case where the key is equal to half the length of the word
    print(option)
    print("The encrypted word is: ", encryptRailFence(word, option))
    
