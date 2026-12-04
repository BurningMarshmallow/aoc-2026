from aoc import Reader

def solve(reader: Reader):
    barcode = "".join(reader.read_lines())
    print(find_shortest_period(barcode))

def find_shortest_period(barcode):
    if not barcode:
        raise NotImplementedError("Not found solution for empty barcode")

    for candidate_length in range(1, len(barcode) + 1):
        if matches_period(barcode, candidate_length):
            return candidate_length

def matches_period(barcode, candidate_length):
    for offset in range(candidate_length):
        known_color = "?"
        for position in range(offset, len(barcode), candidate_length):
            color = barcode[position]
            if color == "?":
                continue
            if known_color != "?" and known_color != color:
                return False
            known_color = color
    return True
