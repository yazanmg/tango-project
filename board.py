class Board:

    EMPTY = '.'
    SUN = 'S'
    MOON = 'M'
    VALUES = (SUN, MOON)

    def __init__(self, grid, fixed_cells=None, constraints=None):

        self.grid = [row.copy() for row in grid]
        self.fixed_cells = set(fixed_cells or [])
        self.constraints = list(constraints or [])

        if not self.grid or not self.grid[0]:
            raise ValueError("Board cannot be empty")

        if len(self.grid) != len(self.grid[0]):
            raise ValueError("Board must be square")

        if len(self.grid) % 2 != 0:
            raise ValueError("Board size must be even")


    def size(self):

        return len(self.grid)


    def can_edit(self, row, col):

        return (row, col) not in self.fixed_cells


    def is_valid_position(self, row, col):

        return 0 <= row < self.size() and 0 <= col < self.size()


    def set_cell(self, row, col, value):

        value = value.upper()

        if value in ('E', 'EMPTY', '0'):
            value = self.EMPTY

        if not self.is_valid_position(row, col):
            print("Invalid position!")
            return False

        if not self.can_edit(row, col):
            print("This cell cannot be modified!")
            return False

        if value not in (self.SUN, self.MOON, self.EMPTY):
            print("Invalid value! Use S, M, or .")
            return False

        old_value = self.grid[row][col]
        self.grid[row][col] = value

        if not self.is_valid_state():
            self.grid[row][col] = old_value
            print("This move violates the rules!")
            return False

        return True


    def print_board(self):

        print("\nBoard:\n")
        print("   " + " ".join(str(i) for i in range(self.size())))

        for index, row in enumerate(self.grid):
            print(f"{index}: " + " ".join(row))

        if self.constraints:
            print("\nConstraints:")
            for cell1, cell2, relation in self.constraints:
                print(f"{cell1} {relation} {cell2}")

        print()


    def is_full(self):

        for row in self.grid:
            if self.EMPTY in row:
                return False

        return True


    def _valid_line(self, line, require_complete=False):

        half = self.size() // 2

        if line.count(self.SUN) > half or line.count(self.MOON) > half:
            return False

        if require_complete and (line.count(self.SUN) != half or line.count(self.MOON) != half):
            return False

        for i in range(len(line) - 2):
            if line[i] != self.EMPTY and line[i] == line[i + 1] == line[i + 2]:
                return False

        return True


    def is_valid_row(self, row_index, require_complete=False):

        return self._valid_line(self.grid[row_index], require_complete)


    def is_valid_column(self, col_index, require_complete=False):

        column = [row[col_index] for row in self.grid]
        return self._valid_line(column, require_complete)


    def check_constraints(self):

        for cell1, cell2, relation in self.constraints:
            row1, col1 = cell1
            row2, col2 = cell2

            value1 = self.grid[row1][col1]
            value2 = self.grid[row2][col2]

            if value1 == self.EMPTY or value2 == self.EMPTY:
                continue

            if relation == '=' and value1 != value2:
                return False

            if relation.lower() in ('x', '*') and value1 == value2:
                return False

        return True


    def is_valid_state(self):

        for row_index in range(self.size()):
            if not self.is_valid_row(row_index):
                return False

        for col_index in range(self.size()):
            if not self.is_valid_column(col_index):
                return False

        return self.check_constraints()


    def get_violations(self):

        violations = []

        for row_index in range(self.size()):
            if not self.is_valid_row(row_index):
                violations.append(f"Row {row_index} violates the row rules")

        for col_index in range(self.size()):
            if not self.is_valid_column(col_index):
                violations.append(f"Column {col_index} violates the column rules")

        if not self.check_constraints():
            violations.append("One or more equality/difference constraints are violated")

        return violations


    def check_win(self):

        if not self.is_full():
            return False

        for row_index in range(self.size()):
            if not self.is_valid_row(row_index, require_complete=True):
                return False

        for col_index in range(self.size()):
            if not self.is_valid_column(col_index, require_complete=True):
                return False

        return self.check_constraints()


    def get_actions(self):

        actions = []

        for row in range(self.size()):
            for col in range(self.size()):
                if self.grid[row][col] != self.EMPTY or not self.can_edit(row, col):
                    continue

                for value in self.VALUES:
                    action = (row, col, value)
                    new_state = self.move(action)

                    if new_state.is_valid_state():
                        actions.append(action)

        return actions


    def move(self, action):

        row, col, value = action

        if not self.is_valid_position(row, col):
            raise ValueError("Invalid move position")

        if not self.can_edit(row, col):
            raise ValueError("Cannot modify a fixed cell")

        if value not in self.VALUES:
            raise ValueError("Invalid move value")

        new_grid = [r.copy() for r in self.grid]
        new_grid[row][col] = value

        return Board(new_grid, self.fixed_cells, self.constraints)


    def get_next_states(self):

        return [self.move(action) for action in self.get_actions()]


    def get_hash(self):

        return "".join("".join(row) for row in self.grid)
