from collections import deque


def bfs(initial_board):

    queue = deque([(initial_board, [])])
    visited = set()

    while queue:
        current_board, path = queue.popleft()
        state_hash = current_board.get_hash()

        if state_hash in visited:
            continue

        visited.add(state_hash)

        if current_board.check_win():
            return path

        for action in current_board.get_actions():
            new_board = current_board.move(action)
            new_hash = new_board.get_hash()

            if new_hash not in visited:
                queue.append((new_board, path + [action]))

    return None


def dfs(initial_board):

    stack = [(initial_board, [])]
    visited = set()

    while stack:
        current_board, path = stack.pop()
        state_hash = current_board.get_hash()

        if state_hash in visited:
            continue

        visited.add(state_hash)

        if current_board.check_win():
            return path

        for action in reversed(current_board.get_actions()):
            new_board = current_board.move(action)
            new_hash = new_board.get_hash()

            if new_hash not in visited:
                stack.append((new_board, path + [action]))

    return None
