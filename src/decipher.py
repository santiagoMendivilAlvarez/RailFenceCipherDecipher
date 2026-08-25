def decryptRailFence(cipher: str, key: int) -> str:
    """
    Decrypts the given text using the Rail Fence Cipher with the specified key.

    Args:
        cipher (str): The text to be decrypted.
        key (int): The number of rails used for the cipher.

    Returns:
        str: The decrypted plaintext.
    """
    # create the matrix to decipher
    # cipher key = rows ,
    # length(cipher) = columns
    # filling the rail matrix
    # to distinguish filled
    # spaces from blank ones
    rail = [['\n' for i in range(len(cipher))]
                for j in range(key)]

    # to find the direction
    dir_down = None
    row, col = 0, 0

    # mark the places where a letter should be with '*' 
    # following the same zig-zag pattern used to encrypt
    for i in range(len(cipher)):

        if row == 0:
            dir_down = True
        if row == key - 1:
            dir_down = False

        rail[row][col] = '*'
        col += 1

        if dir_down:
            row += 1
        else:
            row -= 1

    # fills the marked places
    # with the cipher text characters
    index = 0
    for i in range(key):
        for j in range(len(cipher)):
            if rail[i][j] == '*' and index < len(cipher):
                rail[i][j] = cipher[index]
                index += 1

    # reads the matrix in zig-zag
    # to construct the result
    result = []
    row, col = 0, 0
    for i in range(len(cipher)):

        if row == 0:
            dir_down = True
        if row == key - 1:
            dir_down = False

        if rail[row][col] != '\n':
            result.append(rail[row][col])
            col += 1

        if dir_down:
            row += 1
        else:
            row -= 1

    return ("".join(result))

if __name__ == "__main__":

    word = str(input("Enter a word to decrypt: "))
    key = int(input("Enter the key used to encrypt it: "))
    print("The decrypted word is: ", decryptRailFence(word, key))