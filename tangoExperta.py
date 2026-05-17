try:
    import collections
    import collections.abc

    if not hasattr(collections, 'Mapping'):
        collections.Mapping = collections.abc.Mapping

    from experta import Fact, KnowledgeEngine, Rule, MATCH, TEST
    EXPERTA_AVAILABLE = True
except Exception:
    EXPERTA_AVAILABLE = False

    class Fact:
        pass

    class KnowledgeEngine:
        def reset(self):
            pass

        def declare(self, *args, **kwargs):
            pass

        def run(self):
            pass


class Cell(Fact):
    pass


class Constraint(Fact):
    pass


def _opposite(value):

    if value == 'S':
        return 'M'

    if value == 'M':
        return 'S'

    return '.'


def _suggest(row, col, value, rule_name, suggestions):

    if value == '.':
        return

    key = (row, col, value, rule_name)

    if key not in suggestions:
        suggestions.add(key)
        print(f"[{rule_name}] Cell ({row}, {col}) should be {value}")


if EXPERTA_AVAILABLE:
    class TangoExpertSystem(KnowledgeEngine):

        @Rule(
            Constraint(cell1=MATCH.c1, cell2=MATCH.c2, relation='='),
            Cell(row=MATCH.r1, col=MATCH.col1, value=MATCH.v),
            TEST(lambda c1, r1, col1, v: c1 == (r1, col1) and v != '.')
        )
        def equality_rule(self, c2, v):
            print(f"[Equality Rule] {c2} must be {v}")


        @Rule(
            Constraint(cell1=MATCH.c1, cell2=MATCH.c2, relation='x'),
            Cell(row=MATCH.r1, col=MATCH.col1, value=MATCH.v),
            TEST(lambda c1, r1, col1, v: c1 == (r1, col1) and v != '.')
        )
        def difference_rule(self, c2, v):
            print(f"[Difference Rule] {c2} must be {_opposite(v)}")


        @Rule(
            Cell(row=MATCH.r, col=MATCH.c1, value=MATCH.v),
            Cell(row=MATCH.r, col=MATCH.c2, value=MATCH.v),
            Cell(row=MATCH.r, col=MATCH.c3, value='.'),
            TEST(lambda c1, c2, c3, v: v != '.' and c2 == c1 + 1 and c3 == c2 + 1)
        )
        def no_three_row_rule(self, r, c3, v):
            print(f"[No Three In Row Rule] Cell ({r}, {c3}) must be {_opposite(v)}")


        @Rule(
            Cell(row=MATCH.r1, col=MATCH.c, value=MATCH.v),
            Cell(row=MATCH.r2, col=MATCH.c, value=MATCH.v),
            Cell(row=MATCH.r3, col=MATCH.c, value='.'),
            TEST(lambda r1, r2, r3, v: v != '.' and r2 == r1 + 1 and r3 == r2 + 1)
        )
        def no_three_column_rule(self, r3, c, v):
            print(f"[No Three In Column Rule] Cell ({r3}, {c}) must be {_opposite(v)}")


        @Rule(
            Cell(row=MATCH.r, col=MATCH.c1, value=MATCH.v),
            Cell(row=MATCH.r, col=MATCH.c2, value='.'),
            Cell(row=MATCH.r, col=MATCH.c3, value=MATCH.v),
            TEST(lambda c1, c2, c3, v: v != '.' and c2 == c1 + 1 and c3 == c2 + 1)
        )
        def separated_pair_row_rule(self, r, c2, v):
            print(f"[Separated Pair Row Rule] Cell ({r}, {c2}) must be {_opposite(v)}")

else:
    class TangoExpertSystem(KnowledgeEngine):
        pass


def analyze_board(board):

    suggestions = set()
    size = board.size()

    print("\nRunning Expert System...\n")

    if EXPERTA_AVAILABLE:
        engine = TangoExpertSystem()
        engine.reset()

        for row in range(size):
            for col in range(size):
                engine.declare(Cell(row=row, col=col, value=board.grid[row][col]))

        for cell1, cell2, relation in board.constraints:
            engine.declare(Constraint(cell1=cell1, cell2=cell2, relation=relation))

        engine.run()
    else:
        print("experta is not installed, local rule functions will be used.\n")

    for cell1, cell2, relation in board.constraints:
        row1, col1 = cell1
        row2, col2 = cell2
        value1 = board.grid[row1][col1]
        value2 = board.grid[row2][col2]

        if relation == '=':
            if value1 != '.' and value2 == '.':
                _suggest(row2, col2, value1, "Equality Rule", suggestions)
            if value2 != '.' and value1 == '.':
                _suggest(row1, col1, value2, "Equality Rule", suggestions)

        if relation.lower() in ('x', '*'):
            if value1 != '.' and value2 == '.':
                _suggest(row2, col2, _opposite(value1), "Difference Rule", suggestions)
            if value2 != '.' and value1 == '.':
                _suggest(row1, col1, _opposite(value2), "Difference Rule", suggestions)

    for row in range(size):
        for col in range(size - 2):
            values = board.grid[row][col:col + 3]
            if values[0] == values[1] != '.' and values[2] == '.':
                _suggest(row, col + 2, _opposite(values[0]), "No Three In Row Rule", suggestions)
            if values[1] == values[2] != '.' and values[0] == '.':
                _suggest(row, col, _opposite(values[1]), "No Three In Row Rule", suggestions)
            if values[0] == values[2] != '.' and values[1] == '.':
                _suggest(row, col + 1, _opposite(values[0]), "Separated Pair Row Rule", suggestions)

    for col in range(size):
        for row in range(size - 2):
            values = [board.grid[row + offset][col] for offset in range(3)]
            if values[0] == values[1] != '.' and values[2] == '.':
                _suggest(row + 2, col, _opposite(values[0]), "No Three In Column Rule", suggestions)
            if values[1] == values[2] != '.' and values[0] == '.':
                _suggest(row, col, _opposite(values[1]), "No Three In Column Rule", suggestions)
            if values[0] == values[2] != '.' and values[1] == '.':
                _suggest(row + 1, col, _opposite(values[0]), "Separated Pair Column Rule", suggestions)

    half = size // 2

    for row in range(size):
        line = board.grid[row]
        if line.count('S') == half:
            for col, value in enumerate(line):
                if value == '.':
                    _suggest(row, col, 'M', "Row Equal Count Rule", suggestions)
        if line.count('M') == half:
            for col, value in enumerate(line):
                if value == '.':
                    _suggest(row, col, 'S', "Row Equal Count Rule", suggestions)

    for col in range(size):
        line = [board.grid[row][col] for row in range(size)]
        if line.count('S') == half:
            for row, value in enumerate(line):
                if value == '.':
                    _suggest(row, col, 'M', "Column Equal Count Rule", suggestions)
        if line.count('M') == half:
            for row, value in enumerate(line):
                if value == '.':
                    _suggest(row, col, 'S', "Column Equal Count Rule", suggestions)

    if not suggestions:
        print("No direct expert suggestion was found for this board.")
