"""
Syllabus aligned with the learning path on https://www.pythontutorial.net/ (sections & topic families).
Reference links point to the same site’s tutorial style; paths are best-effort (site may reorganize).
"""

from __future__ import annotations

from data.syllabus_models import SyllabusTopic


def _u(path: str) -> str:
    p = path if path.startswith("/") else f"/{path}"
    return f"https://www.pythontutorial.net{p}"


# Mirrors https://www.pythontutorial.net/ outline: Getting Started → Fundamentals → … → Packages + Advanced topics.
SECTIONS_ORDER = [
    "Getting Started",
    "Python Fundamentals",
    "Operators",
    "Control Flow",
    "Functions",
    "Python List",
    "Python Dictionary",
    "Python Set",
    "Exception Handling",
    "Python Loop with Else Clause",
    "More on Functions",
    "Modules",
    "File I/O",
    "Directory",
    "Managing Third-party Packages",
    "Object-oriented Python",
    "Concurrency",
    "Regular expressions",
    "Unit testing",
    "NumPy",
]

TOPICS: list[SyllabusTopic] = [
    # --- Getting Started ---
    SyllabusTopic(
        "pt-what-is-python",
        "What is Python",
        "High-level, readable language — great for scripting, web, data, and automation.",
        '''print("Python is readable and widely used in industry and interviews.")
''',
        "Getting Started",
        _u("/getting-started/what-is-python/"),
    ),
    SyllabusTopic(
        "pt-install-hello",
        "Hello World & your first script",
        "A minimal program; extend it with variables and prints.",
        '''# Hello, Python — edit and Run
name = "learner"
print("Hello,", name)
print("Tip: run `python --version` in a terminal too.")
''',
        "Getting Started",
        _u("/getting-started/python-hello-world/"),
    ),
    SyllabusTopic(
        "pt-vscode-setup",
        "Editor setup (VS Code style workflow)",
        "Keep a .py file, Run from terminal or IDE — same code.",
        '''# Save as main.py and run: python main.py
def main() -> None:
    print("Editor + terminal = dev loop")

if __name__ == "__main__":
    main()
''',
        "Getting Started",
        _u("/getting-started/setup-vs-code-for-python/"),
    ),
    # --- Python Fundamentals ---
    SyllabusTopic(
        "pt-syntax",
        "Python syntax & indentation",
        "Blocks use indentation (4 spaces); no braces.",
        '''if True:
    print("indented block")
print("top level")
''',
        "Python Fundamentals",
        _u("/python-basics/python-syntax/"),
    ),
    SyllabusTopic(
        "pt-variables",
        "Variables & assignment",
        "Names refer to objects; reassignment changes the binding.",
        '''x = 10
x = "now a string"
print(x)
''',
        "Python Fundamentals",
        _u("/python-basics/python-variables/"),
    ),
    SyllabusTopic(
        "pt-strings",
        "Strings",
        "Indexing, slicing, methods, and f-strings.",
        '''s = "hello"
print(s[0], s[-1], s[1:4])
print(f"upper: {s.upper()}")
''',
        "Python Fundamentals",
        _u("/python-basics/python-strings/"),
    ),
    SyllabusTopic(
        "pt-numbers",
        "Numbers (int, float)",
        "Arithmetic, division modes, powers.",
        '''a, b = 7, 3
print(a // b, a % b, a / b, a ** 2)
''',
        "Python Fundamentals",
        _u("/python-basics/python-numbers/"),
    ),
    SyllabusTopic(
        "pt-boolean",
        "Boolean & truthiness",
        "and / or / not; empty collections are falsy.",
        '''print(bool(""), bool("x"), bool([]), bool([1]))
print(True and False, True or False)
''',
        "Python Fundamentals",
        _u("/python-basics/python-boolean/"),
    ),
    SyllabusTopic(
        "pt-constants-comments",
        "Constants & comments",
        "ALL_CAPS by convention; # line comments.",
        '''PI = 3.14159  # convention for "constant"
# full-line comment
print(PI)
''',
        "Python Fundamentals",
        _u("/python-basics/python-constants/"),
    ),
    SyllabusTopic(
        "pt-type-conversion",
        "Type conversion",
        "int(), float(), str(), explicit is better than implicit.",
        '''print(int("42"), float("3.5"), str(100))
try:
    print(int("oops"))
except ValueError as e:
    print("caught:", e)
''',
        "Python Fundamentals",
        _u("/python-basics/python-type-conversion/"),
    ),
    # --- Operators ---
    SyllabusTopic(
        "pt-arithmetic-ops",
        "Arithmetic operators",
        "+ - * / // % **",
        '''print(10 + 3, 10 - 3, 10 * 3, 10 / 3, 10 // 3, 10 % 3, 10 ** 3)
''',
        "Operators",
        _u("/python-basics/python-arithmetic-operators/"),
    ),
    SyllabusTopic(
        "pt-assignment-ops",
        "Assignment operators",
        "+= -= *= and walrus := (3.8+) in expressions.",
        '''n = 5
n += 2
print(n)
if (m := len("abc")) == 3:
    print("walrus len", m)
''',
        "Operators",
        _u("/python-basics/python-assignment-operators/"),
    ),
    SyllabusTopic(
        "pt-comparison-ops",
        "Comparison operators",
        "== != < > <= >= chaining like a < b < c.",
        '''print(1 == 1.0, 3 < 5 < 10)
''',
        "Operators",
        _u("/python-basics/python-comparison-operators/"),
    ),
    SyllabusTopic(
        "pt-logical-ops",
        "Logical operators",
        "and or not; short-circuit evaluation.",
        '''print(True and False, True or False, not True)
''',
        "Operators",
        _u("/python-basics/python-logical-operators/"),
    ),
    # --- Control Flow ---
    SyllabusTopic(
        "pt-if-else",
        "if / elif / else",
        "Branching on conditions.",
        '''score = 82
if score >= 90:
    print("A")
elif score >= 80:
    print("B")
else:
    print("keep going")
''',
        "Control Flow",
        _u("/python-basics/python-if-else/"),
    ),
    SyllabusTopic(
        "pt-ternary",
        "Ternary conditional expression",
        "x if cond else y — one-line choice.",
        '''a, b = 3, 7
m = a if a > b else b
print(m)
''',
        "Control Flow",
        _u("/python-basics/python-ternary-operator/"),
    ),
    SyllabusTopic(
        "pt-for-loop",
        "for loops",
        "Iterate iterables; range(); enumerate().",
        '''for i in range(3):
    print(i)
for idx, ch in enumerate("ab"):
    print(idx, ch)
''',
        "Control Flow",
        _u("/python-basics/python-for-loop/"),
    ),
    SyllabusTopic(
        "pt-while-loop",
        "while loops",
        "Condition-checked each iteration.",
        '''n = 3
while n > 0:
    print(n)
    n -= 1
''',
        "Control Flow",
        _u("/python-basics/python-while-loop/"),
    ),
    SyllabusTopic(
        "pt-break-continue-pass",
        "break, continue, pass",
        "Control loop flow; pass is a no-op placeholder.",
        '''for i in range(5):
    if i == 2:
        continue
    if i == 4:
        break
    print(i)


def todo():
    pass
''',
        "Control Flow",
        _u("/python-basics/python-break-continue-pass/"),
    ),
    SyllabusTopic(
        "pt-match",
        "Structural pattern matching (match)",
        "Python 3.10+ dispatch with match/case.",
        '''cmd = "add"
match cmd:
    case "add":
        print(1 + 1)
    case _:
        print("other")
''',
        "Control Flow",
        _u("/python-basics/python-match-case/"),
    ),
    # --- Functions ---
    SyllabusTopic(
        "pt-def-functions",
        "Defining functions",
        "def, return, nested defs.",
        '''def add(a: int, b: int) -> int:
    return a + b

print(add(2, 3))
''',
        "Functions",
        _u("/python-basics/python-functions/"),
    ),
    SyllabusTopic(
        "pt-default-params",
        "Default parameters",
        "Defaults evaluated at def time — beware mutable defaults.",
        '''def greet(name: str = "world") -> None:
    print("hello", name)

greet()
greet("Ada")
''',
        "Functions",
        _u("/python-basics/python-default-parameters/"),
    ),
    SyllabusTopic(
        "pt-keyword-args",
        "Keyword arguments",
        "Call with name=value; order flexible after pos args.",
        '''def f(a: int, b: int, c: int = 0) -> None:
    print(a, b, c)

f(1, 2, c=3)
''',
        "Functions",
        _u("/python-basics/python-keyword-arguments/"),
    ),
    SyllabusTopic(
        "pt-recursion",
        "Recursive functions",
        "Base case + recursive step (e.g. factorial).",
        '''def fact(n: int) -> int:
    if n <= 1:
        return 1
    return n * fact(n - 1)

print(fact(5))
''',
        "Functions",
        _u("/python-basics/python-recursive-functions/"),
    ),
    SyllabusTopic(
        "pt-lambda",
        "Lambda expressions",
        "Small anonymous functions.",
        '''square = lambda x: x * x
print(square(5))
print(sorted([(1, 2), (0, 3)], key=lambda t: t[1]))
''',
        "Functions",
        _u("/python-basics/python-lambda-expressions/"),
    ),
    SyllabusTopic(
        "pt-docstrings",
        "Function docstrings",
        "First string in function; help(f).",
        '''def add(a: int, b: int) -> int:
    """Return sum of a and b."""
    return a + b

print(add.__doc__)
''',
        "Functions",
        _u("/python-basics/python-function-docstrings/"),
    ),
    # --- Python List ---
    SyllabusTopic(
        "pt-list-basics",
        "List basics",
        "Ordered, mutable sequence.",
        '''xs = [1, 2, 3]
xs.append(4)
print(xs, xs[0], xs[-1])
''',
        "Python List",
        _u("/python-basics/python-list/"),
    ),
    SyllabusTopic(
        "pt-tuple",
        "Tuple",
        "Immutable sequence; unpacking.",
        '''t = (1, 2, 3)
a, b, c = t
print(a, b, c)
''',
        "Python List",
        _u("/python-basics/python-tuple/"),
    ),
    SyllabusTopic(
        "pt-sort-sorted",
        "sort() vs sorted()",
        "In-place list.sort() vs new list sorted().",
        '''nums = [3, 1, 2]
print(sorted(nums), nums)
nums.sort()
print(nums)
''',
        "Python List",
        _u("/python-basics/python-sorting-list-in-place-sort/"),
    ),
    SyllabusTopic(
        "pt-slicing",
        "List slicing [::]",
        "start:stop:step; reversal with [::-1].",
        '''xs = list(range(10))
print(xs[2:7:2], xs[::-1])
''',
        "Python List",
        _u("/python-basics/python-slicing-list/"),
    ),
    SyllabusTopic(
        "pt-list-comp",
        "List comprehensions",
        "Compact construction [expr for x in it if cond].",
        '''evens_sq = [x * x for x in range(10) if x % 2 == 0]
print(evens_sq)
''',
        "Python List",
        _u("/python-basics/python-list-comprehension/"),
    ),
    SyllabusTopic(
        "pt-map-filter",
        "map, filter, reduce",
        "Functional style over iterables.",
        '''from functools import reduce

nums = [1, 2, 3, 4]
print(list(map(lambda x: x * 2, nums)))
print(list(filter(lambda x: x % 2 == 0, nums)))
print(reduce(lambda a, b: a + b, nums, 0))
''',
        "Python List",
        _u("/python-basics/python-map-filter-reduce/"),
    ),
    # --- Dictionary & Set ---
    SyllabusTopic(
        "pt-dict-basics",
        "Dictionary",
        "Key–value mapping; fast lookup.",
        '''d = {"a": 1, "b": 2}
d["c"] = 3
print(d.get("a"), d.keys(), d.items())
''',
        "Python Dictionary",
        _u("/python-basics/python-dictionary/"),
    ),
    SyllabusTopic(
        "pt-dict-comp",
        "Dictionary comprehension",
        "{k: v for ...}",
        '''squares = {x: x * x for x in range(4)}
print(squares)
''',
        "Python Dictionary",
        _u("/python-basics/python-dictionary-comprehension/"),
    ),
    SyllabusTopic(
        "pt-set-basics",
        "Set",
        "Unordered unique elements.",
        '''s = {1, 2, 2, 3}
print(s, s | {4}, s & {2, 9})
''',
        "Python Set",
        _u("/python-basics/python-set/"),
    ),
    SyllabusTopic(
        "pt-set-ops",
        "Set operations",
        "Union, intersection, difference, symmetric difference.",
        '''a, b = {1, 2, 3}, {2, 3, 4}
print(a | b, a & b, a - b, a ^ b)
print(a.issubset({1, 2, 3, 4}))
''',
        "Python Set",
        _u("/python-basics/python-union-of-sets/"),
    ),
    # --- Exceptions ---
    SyllabusTopic(
        "pt-try-except",
        "try / except / else / finally",
        "Handle errors; else runs if no exception; finally always runs.",
        '''try:
    x = int("42")
except ValueError as e:
    print("bad", e)
else:
    print("ok", x)
finally:
    print("cleanup")
''',
        "Exception Handling",
        _u("/python-basics/python-try-except/"),
    ),
    # --- Loop else ---
    SyllabusTopic(
        "pt-for-else",
        "for…else and while…else",
        "else runs if loop completes without break.",
        '''for i in range(3):
    if i == 10:
        break
else:
    print("no break")

n = 0
while n < 2:
    n += 1
else:
    print("while done")
''',
        "Python Loop with Else Clause",
        _u("/python-basics/python-for-else/"),
    ),
    # --- More on functions ---
    SyllabusTopic(
        "pt-args-kwargs",
        "*args and **kwargs",
        "Variable positional and keyword arguments.",
        '''def f(*args: int, **kwargs: str) -> None:
    print("args", args)
    print("kwargs", kwargs)

f(1, 2, a="x", b="y")
''',
        "More on Functions",
        _u("/python-basics/python-args-kwargs/"),
    ),
    SyllabusTopic(
        "pt-partial",
        "Partial functions",
        "functools.partial fixes some arguments.",
        '''import functools

def power(base: int, exp: int) -> int:
    return base ** exp

square = functools.partial(power, exp=2)
print(square(5))
''',
        "More on Functions",
        _u("/python-basics/python-partial-functions/"),
    ),
    SyllabusTopic(
        "pt-type-hints",
        "Type hints (basics)",
        "Annotate parameters and return types (PEP 484 style).",
        '''def greet(name: str) -> str:
    return f"Hello, {name}"

print(greet("Ada"))
''',
        "More on Functions",
        _u("/python-basics/python-type-hints/"),
    ),
    # --- Modules ---
    SyllabusTopic(
        "pt-modules",
        "Modules & import",
        "import module; from pkg import name.",
        '''import math
from itertools import count
print(math.sqrt(16))
print(next(count(10)))
''',
        "Modules",
        _u("/python-basics/python-modules/"),
    ),
    SyllabusTopic(
        "pt-packages",
        "Packages & __init__",
        "Namespace packages; relative imports in larger apps.",
        '''# In real projects: mypkg/__init__.py and submodules
print("Use packages to organize large codebases.")
''',
        "Modules",
        _u("/python-basics/python-packages/"),
    ),
    # --- File I/O ---
    SyllabusTopic(
        "pt-read-text",
        "Reading a text file",
        "Pathlib or open(); encoding=utf-8.",
        '''from pathlib import Path
p = Path("_tmp_syllabus_demo.txt")
p.write_text("hello\\nworld", encoding="utf-8")
print(p.read_text(encoding="utf-8"))
p.unlink(missing_ok=True)
''',
        "File I/O",
        _u("/python-basics/python-reading-text-file/"),
    ),
    SyllabusTopic(
        "pt-csv",
        "CSV read & write",
        "csv module for tabular data.",
        '''import csv
import io

buf = io.StringIO("a,b\\n1,2\\n")
print(list(csv.DictReader(buf)))
''',
        "File I/O",
        _u("/python-basics/python-reading-from-csv-file/"),
    ),
    # --- Directory ---
    SyllabusTopic(
        "pt-directory",
        "Working with directories",
        "pathlib.Path.iterdir(), mkdir.",
        '''from pathlib import Path
root = Path(".")
print("sample entries:", [p.name for p in root.iterdir()][:5])
''',
        "Directory",
        _u("/python-basics/python-working-with-directory/"),
    ),
    # --- Third-party ---
    SyllabusTopic(
        "pt-venv-pip",
        "PyPI, pip & virtual environments",
        "Isolate dependencies per project.",
        '''# In terminal (not executed here):
# python -m venv .venv && source .venv/bin/activate
# pip install requests
print("Use venv + pip for reproducible environments.")
''',
        "Managing Third-party Packages",
        _u("/python-basics/python-virtual-environments/"),
    ),
    # --- OOP ---
    SyllabusTopic(
        "pt-class-basic",
        "Classes & objects",
        "__init__, methods, attributes.",
        '''class Point:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def norm_sq(self) -> float:
        return self.x * self.x + self.y * self.y

print(Point(3, 4).norm_sq())
''',
        "Object-oriented Python",
        _u("/python-oop/python-classes/"),
    ),
    SyllabusTopic(
        "pt-inheritance",
        "Inheritance",
        "Subclassing and method override.",
        '''class Animal:
    def speak(self) -> str:
        return "..."

class Dog(Animal):
    def speak(self) -> str:
        return "woof"

print(Dog().speak())
''',
        "Object-oriented Python",
        _u("/python-oop/python-inheritance/"),
    ),
    # --- Concurrency / Regex / Testing / NumPy (intro) ---
    SyllabusTopic(
        "pt-threading-intro",
        "Threading (introduction)",
        "For I/O-bound tasks; GIL limits CPU-bound parallelism.",
        '''import threading

def work():
    print("from thread")

t = threading.Thread(target=work)
t.start()
t.join()
''',
        "Concurrency",
        _u("/python-concurrency/"),
    ),
    SyllabusTopic(
        "pt-regex-intro",
        "Regular expressions (re module)",
        "Search and match patterns in strings.",
        '''import re

print(re.findall(r"\\d+", "a1b2c3"))
''',
        "Regular expressions",
        _u("/python-regex/"),
    ),
    SyllabusTopic(
        "pt-unittest-intro",
        "unittest basics",
        "Assertions for automated checks.",
        '''import unittest

def add(a: int, b: int) -> int:
    return a + b

class TestAdd(unittest.TestCase):
    def test_add(self) -> None:
        self.assertEqual(add(2, 3), 5)

if __name__ == "__main__":
    unittest.main(argv=["first-arg-is-ignored"], exit=False)
''',
        "Unit testing",
        _u("/python-unit-testing/"),
    ),
    SyllabusTopic(
        "pt-numpy-intro",
        "NumPy introduction",
        "Arrays for numeric work (data science / ML stack).",
        '''try:
    import numpy as np
    a = np.array([1, 2, 3])
    print(a * 2, a.sum())
except ImportError:
    print("Install numpy: pip install numpy")
''',
        "NumPy",
        _u("/python-numpy/"),
    ),
]
