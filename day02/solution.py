from aoc import Reader

COLOR_ORDER = "roygbv"
WORST_CASE_ORDER = "rvbgyo"

def worst_case_position(color):
    return WORST_CASE_ORDER.index(color)

def solve(reader: Reader):
    program = reader.read_str().strip()
    print(simulate(program))

    worst_case_program = sorted(program, key=worst_case_position)
    print(simulate(worst_case_program))

def simulate(program):
    distance = 0
    current_position = 0

    for color in program:
        next_position = COLOR_ORDER.index(color)
        if next_position <= current_position:
            distance += len(COLOR_ORDER) - current_position + next_position
        else:
            distance += next_position - current_position
        current_position = next_position

    return distance
