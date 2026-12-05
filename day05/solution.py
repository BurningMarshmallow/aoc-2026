from aoc import Reader
from functools import cache

def solve(reader: Reader):
    @cache
    def rec(curr, num_of_presses):
        ans.add(curr)
        if num_of_presses == 0:
            return
        for button in buttons:
            if button == "bksp":
                new = curr // 10
            elif button == "oct":
                new = int(oct(curr)[2:])
            elif "->" in button:
                new = int(str(curr).replace(button[0], button[-1]))
            elif "*" in button:
                new = curr * int(button[-1])
            elif "/" in button:
                new = curr // int(button[-1])
            else:
                new = curr * 10 + int(button)
            if new > 9999:
                new = curr
            rec(new, num_of_presses - 1)

    line = reader.read_str()
    buttons = tuple(button.strip('[]') for button in line.split(' '))

    # Part 1
    ans = set()
    rec(0, 3)
    print(sum(ans))

    # Part 2
    ans = set()
    rec(0, 20)
    print(sum(ans))
