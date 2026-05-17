class Game:

    def __init__(self, board):

        self.board = board


    def play(self):

        print("Enter moves as: row column value")
        print("Values: S = Sun, M = Moon, . = Empty")
        print("Type exit to stop.\n")

        while True:
            self.board.print_board()

            user_input = input("Input: ").strip()

            if user_input.lower() == "exit":
                print("Game ended.")
                break

            parts = user_input.split()

            if len(parts) != 3:
                print("Invalid input! Example: 1 2 S")
                continue

            try:
                row = int(parts[0])
                col = int(parts[1])
            except ValueError:
                print("Row and column must be numbers.")
                continue

            value = parts[2]
            success = self.board.set_cell(row, col, value)

            if not success:
                print("Move failed.")
                continue

            print("Move applied successfully.")

            violations = self.board.get_violations()
            for violation in violations:
                print("Warning:", violation)

            if self.board.check_win():
                self.board.print_board()
                print("You Win!")
                break
