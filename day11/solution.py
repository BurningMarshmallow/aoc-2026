from aoc import Reader


class Instruction:
    def __init__(self, operation, operand, condition=None, threshold=0):
        self.operation = operation
        self.operand = operand
        self.condition = condition
        self.threshold = threshold


def parse_instruction(line):
    expression, _, condition = line.removeprefix("acc = ").partition(" if acc ")
    left, operation, right = expression.split()
    operand = int(right if operation == "+" else left)
    if condition:
        comparison, threshold = condition.split()
        return Instruction(operation, operand, comparison, int(threshold))
    return Instruction(operation, operand)


def forward(instructions, value):
    for instruction in instructions:
        if instruction.condition == "<" and value >= instruction.threshold:
            continue
        if instruction.condition == ">" and value <= instruction.threshold:
            continue
        if instruction.operation == "+":
            value += instruction.operand
        else:
            value = instruction.operand - value
    return value


def merge_ranges(ranges):
    merged = []
    for left, right in sorted(ranges):
        if merged and left <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], right))
        else:
            merged.append((left, right))
    return merged


def reverse(instructions, target=2026):
    # Each range contains values that can still lead to the target
    ranges = [(target, target)]
    for instruction in reversed(instructions):
        previous = []
        for left, right in ranges:
            # Undo the operation to find values for which the condition was true
            if instruction.operation == "+":
                before_left = left - instruction.operand
                before_right = right - instruction.operand
            else:
                before_left = instruction.operand - right
                before_right = instruction.operand - left

            if instruction.condition == "<":
                before_right = min(before_right, instruction.threshold - 1)
                # Values failing the condition pass through unchanged.
                if right >= instruction.threshold:
                    previous.append((max(left, instruction.threshold), right))
            elif instruction.condition == ">":
                before_left = max(before_left, instruction.threshold + 1)
                if left <= instruction.threshold:
                    previous.append((left, min(right, instruction.threshold)))

            if before_left <= before_right:
                previous.append((before_left, before_right))
        ranges = merge_ranges(previous)

    return sum(right - left + 1 for left, right in ranges)


def solve(reader: Reader):
    initial, *lines = reader.read_lines()
    instructions = [parse_instruction(line) for line in lines]
    answer = forward(instructions, int(initial.removeprefix("acc = ")))
    print(answer)
    print(reverse(instructions))
    return answer
