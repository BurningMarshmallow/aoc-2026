from aoc import Reader
from vec import V

def solve(reader: Reader):
    grid, rows, columns = reader.read_grid_str()
    print(count_squares(grid, rows, columns, allow_tilted=False))
    print(count_squares(grid, rows, columns, allow_tilted=True))

def count_squares(grid, rows, columns, allow_tilted):
    squares = set()
    for row in range(rows):
        for column in range(columns):
            side_start = V(row, column)
            if not is_tree(grid, side_start):
                continue
            for end_row in range(row + 1):
                if not allow_tilted and end_row != row:
                    continue
                for end_column in range(column, columns):
                    if end_row == row and end_column == column:
                        continue
                    side_end = V(end_row, end_column)
                    if not is_tree(grid, side_end):
                        continue
                    row_offset = end_row - row
                    column_offset = end_column - column
                    rotated_offset = V(column_offset, -row_offset)
                    other_start = side_start + rotated_offset
                    other_end = side_end + rotated_offset
                    if not inside_grid(grid, other_start) or not inside_grid(grid, other_end):
                        continue
                    if is_tree(grid, other_start) and is_tree(grid, other_end):
                        vertices = (side_start, side_end, other_start, other_end)
                        squares.add(tuple(sorted(vertices)))

    return len(squares)

def inside_grid(grid, position):
    return 0 <= position.x < len(grid) and 0 <= position.y < len(grid[0])

def is_tree(grid, position):
    return grid[position.x][position.y] == "#"
