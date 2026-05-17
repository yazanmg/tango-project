from board import Board
from game import Game
from search import bfs, dfs
from tangoExperta import analyze_board


def create_default_board():

    grid = [
        ['S', '.', '.', 'M'],
        ['.', 'M', '.', '.'],
        ['.', '.', '.', '.'],
        ['M', '.', '.', 'S'],
    ]

    fixed_cells = {
        (0, 0),
        (0, 3),
        (1, 1),
        (3, 0),
        (3, 3),
    }

    constraints = [
        ((0, 1), (0, 2), 'x'),
        ((1, 1), (1, 2), '='),
    ]

    return Board(grid, fixed_cells, constraints)


def create_empty_board():

    while True:
        try:
            size = int(input("Enter board size (even number): "))
        except ValueError:
            print("Please enter a number.")
            continue

        if size > 0 and size % 2 == 0:
            break

        print("Board size must be a positive even number.")

    grid = [['.' for _ in range(size)] for _ in range(size)]
    fixed_cells = set()
    constraints = []

    if size >= 4:
        grid[0][0] = 'S'
        grid[0][size - 1] = 'M'
        grid[1][1] = 'M'
        grid[size - 1][0] = 'M'
        grid[size - 1][size - 1] = 'S'

        fixed_cells = {
            (0, 0),
            (0, size - 1),
            (1, 1),
            (size - 1, 0),
            (size - 1, size - 1),
        }

        constraints = [
            ((0, 1), (0, 2), 'x'),
            ((1, 1), (1, 2), '='),
        ]

    return Board(grid, fixed_cells, constraints)


def apply_solution(board, solution):

    if solution is None:
        print("No solution found.")
        return

    print("Solution Path:")
    print(solution)

    solved_board = board
    for action in solution:
        solved_board = solved_board.move(action)

    solved_board.print_board()


def main():

    print("Tango Game")
    print("1. Use default 4x4 puzzle")
    print("2. Create board by size")

    choice = input("Choose board: ").strip()

    if choice == '2':
        board = create_empty_board()
    else:
        board = create_default_board()

    while True:
        print("\nMenu")
        print("1. Play manually")
        print("2. Solve with BFS")
        print("3. Solve with DFS")
        print("4. Run expert system rules")
        print("5. Print board")
        print("0. Exit")

        command = input("Choose: ").strip()

        if command == '1':
            Game(board).play()
        elif command == '2':
            apply_solution(board, bfs(board))
        elif command == '3':
            apply_solution(board, dfs(board))
        elif command == '4':
            analyze_board(board)
        elif command == '5':
            board.print_board()
        elif command == '0':
            print("Goodbye.")
            break
        else:
            print("Unknown choice.")


if __name__ == "__main__":
    main()
