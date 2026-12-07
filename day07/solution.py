from vec import V as VECT
from collections import defaultdict
from fractions import Fraction

def to_int(value_str):
    return int(value_str.replace('+', ''))

def to_expr(parsed_instruction):
    value, transform = parsed_instruction
    if transform[0] == "at":
        return f"{value} = VECT({transform[1]})"
    elif transform[0] == "between":
        return f"{value} = ({transform[1][0]}+{transform[1][1]}) / 2"
    else:
        return f"{value} = VECT({transform[1]}) + {transform[2]}"

def parse(instruction):
    value, operation = instruction.split(' is ')
    transform = None
    if operation.startswith('at'):
        transform = ["at", operation[3:]]
    elif operation.startswith('between'):
        transform = ["between", operation[len("between") + 1:].split(' and ')]
    else:
        parts = operation.split(' ')
        transform = ["from", parts[0].replace('+', '').replace('-0', '0'), parts[2]]
        
    return to_expr([value, transform])

# Works only for forward instructions
def solve_forward(reader):
    instructions = reader.read_lines()
    if any('X' in instruction.replace(',', ' ').split() for instruction in instructions):
        return

    parsed_instructions = list(map(parse, instructions))
    n = len(parsed_instructions)
    prev_num_of_errors = -1
    for i in range(n):
        num_of_errors = 0
        for j in range(n):
            try:
                exec(parsed_instructions[j])
            except Exception as e:
                num_of_errors += 1
        if num_of_errors == prev_num_of_errors:
            break
        prev_num_of_errors = num_of_errors

    exec(f"print(str(SHOVEL).strip('()').replace(' ', ''))")


def eliminate_variables_gauss(equations, preserved):
    variables = set().union(*(set(row) for row in equations)) - set(preserved)
    while variables:
        counts = dict.fromkeys(variables, 0)
        for row in equations:
            for key in row.keys() & variables:
                counts[key] += 1
        key = min(variables, key=lambda name: (counts[name], name))
        variables.remove(key)
        matching = [i for i, row in enumerate(equations) if key in row]
        if not matching:
            continue
        pivot = min(matching, key=lambda i: len(equations[i]))
        pivot_row = equations[pivot]
        for i in matching:
            if i == pivot:
                continue
            row = equations[i]
            factor = row[key] / pivot_row[key]
            for name, value in pivot_row.items():
                updated = row.get(name, 0) - factor * value
                if updated:
                    row[name] = updated
                else:
                    row.pop(name, None)
        equations.pop(pivot)
    return equations


def solve_position(instructions, target):
    equations = []
    for instruction in instructions:
        name, operation = instruction.split(' is ')
        row = defaultdict(Fraction, {name: Fraction(1)})

        if operation.startswith('at '):
            x, y = map(int, operation[3:].split(','))
        elif operation.startswith('between '):
            left, right = operation[8:].split(' and ')
            # SHOVEL - F * 1/2 - C * 1/2 = 0, for example
            row[left] -= Fraction(1, 2)
            row[right] -= Fraction(1, 2)
            x, y = 0, 0
        else:
            offset, source = operation.split(' from ')
            x, y = map(int, offset.split(','))
            row[source] -= 1
        row['#x'], row['#y'] = -Fraction(x), -Fraction(y) # ... - (x, y) = 0 form
        equations.append({key: value for key, value in row.items() if value})
    
    equations = eliminate_variables_gauss(equations, {target, '#x', '#y'})

    result = None
    for row in equations:
        if target in row:
            result = tuple(-row.get(axis, 0) / row[target] for axis in ('#x', '#y'))
    return result


def solve(reader):
    # solve_forward(reader) Only for Part 1
    instructions = reader.read_lines()
    targets = ['SHOVEL']
    if any('X' in instruction.replace(',', ' ').split() for instruction in instructions):
        targets.append('X')
    for target in targets:
        x, y = solve_position(instructions, target)
        print(f'{x},{y}')
