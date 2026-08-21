class Helpers:
    @staticmethod
    def _build_rail_matrix(text: str, key: int) -> list[list[str]]:
        rail = [['' for _ in range(len(text))] for _ in range(key)]
        dir_down = False
        row, col = 0, 0
        for i in range(len(text)):
            if row == 0 or row == key - 1:
                dir_down = not dir_down
            rail[row][col] = text[i]
            col += 1
            if dir_down:
                row += 1
            else:
                row -= 1
        return rail