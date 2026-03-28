"""Extra drills: standard library + interview patterns (kept from earlier syllabus)."""

from __future__ import annotations

from data.syllabus_models import SyllabusTopic

SECTIONS_ORDER = [
    "9 · Standard library (drills)",
    "10 · Interview patterns (templates)",
]

TOPICS: list[SyllabusTopic] = [
    SyllabusTopic(
        "stdlib-collections",
        "collections: Counter, deque, defaultdict",
        "Count frequencies, queue with deque, default dict for grouping.",
        '''from collections import Counter, defaultdict, deque

nums = [1, 2, 2, 3, 3, 3]
print("counts", Counter(nums))

dd = defaultdict(list)
for i, x in enumerate(["a", "b", "a"]):
    dd[x].append(i)
print("groups", dict(dd))

q = deque([1, 2, 3])
q.appendleft(0)
print("deque", list(q))
''',
        "9 · Standard library (drills)",
        "https://www.pythontutorial.net/python-standard-library/",
    ),
    SyllabusTopic(
        "stdlib-heapq",
        "heapq: top-k and streaming minima",
        "Use heaps for k-largest / k-smallest without full sort.",
        '''import heapq

nums = [3, 2, 1, 5, 6, 4]
k = 2
print("k largest", heapq.nlargest(k, nums))
print("k smallest", heapq.nsmallest(k, nums))

heap = [3, 1, 4]
heapq.heapify(heap)
heapq.heappush(heap, 0)
print("pop smallest", heapq.heappop(heap), "heap", heap)
''',
        "9 · Standard library (drills)",
        None,
    ),
    SyllabusTopic(
        "stdlib-bisect",
        "bisect: binary search on sorted lists",
        "Insertion points and membership checks on sorted data.",
        '''import bisect

a = [1, 3, 3, 5, 7]
x = 3
print("left", bisect.bisect_left(a, x), "right", bisect.bisect_right(a, x))

i = bisect.bisect_left(a, 5)
print("found", i < len(a) and a[i] == 5)
''',
        "9 · Standard library (drills)",
        None,
    ),
    SyllabusTopic(
        "stdlib-itertools",
        "itertools: product, permutations, groupby",
        "Combinatorial helpers and grouping sorted runs.",
        '''import itertools

print("pairs", list(itertools.product([0, 1], repeat=2)))
print("perms", list(itertools.permutations([1, 2, 3], 2)))

rows = [("a", 1), ("a", 2), ("b", 3)]
for k, grp in itertools.groupby(rows, key=lambda r: r[0]):
    print(k, list(grp))
''',
        "9 · Standard library (drills)",
        None,
    ),
    SyllabusTopic(
        "stdlib-functools",
        "functools: lru_cache and partial",
        "Memoize pure functions; bind arguments.",
        '''import functools

@functools.lru_cache(maxsize=None)
def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print("fib(20)", fib(20))

add5 = functools.partial(lambda a, b: a + b, 5)
print("add5(3)", add5(3))
''',
        "9 · Standard library (drills)",
        None,
    ),
    SyllabusTopic(
        "stdlib-json-csv",
        "json & csv: quick serialization",
        "Parse structured text — common in take-home tasks.",
        '''import csv
import io
import json

payload = {"ok": True, "values": [1, 2, 3]}
s = json.dumps(payload)
print(json.loads(s)["values"])

buf = io.StringIO("name,score\\nada,10\\n")
reader = csv.DictReader(buf)
print(list(reader))
''',
        "9 · Standard library (drills)",
        None,
    ),
    SyllabusTopic(
        "stdlib-datetime",
        "datetime & time zones (basics)",
        "Work with timestamps and formatting.",
        '''from datetime import datetime, timedelta, timezone

now = datetime.now(timezone.utc)
print("iso", now.isoformat())
later = now + timedelta(days=1)
print("tomorrow date", later.date())
''',
        "9 · Standard library (drills)",
        None,
    ),
    SyllabusTopic(
        "pattern-sliding-window",
        "Template: sliding window (fixed / variable)",
        "Maintain a window over an array or string.",
        '''from typing import List


def max_sum_window(nums: List[int], k: int) -> int:
    if not nums or k <= 0:
        return 0
    cur = sum(nums[:k])
    best = cur
    for i in range(k, len(nums)):
        cur += nums[i] - nums[i - k]
        best = max(best, cur)
    return best


print(max_sum_window([2, 1, 5, 1, 3, 2], 3))
''',
        "10 · Interview patterns (templates)",
        None,
    ),
    SyllabusTopic(
        "pattern-two-pointers",
        "Template: two pointers",
        "Opposite ends or same-direction scans.",
        '''from typing import List, Optional, Tuple


def pair_sum_sorted(nums: List[int], target: int) -> Optional[Tuple[int, int]]:
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        s = nums[lo] + nums[hi]
        if s == target:
            return lo, hi
        if s < target:
            lo += 1
        else:
            hi -= 1
    return None


print(pair_sum_sorted([1, 2, 4, 6, 10], 8))
''',
        "10 · Interview patterns (templates)",
        None,
    ),
    SyllabusTopic(
        "pattern-prefix-sum",
        "Template: prefix sums",
        "Answer range queries on static arrays in O(1) after O(n) prep.",
        '''from itertools import accumulate
from typing import List


def range_sum(prefix: List[int], l: int, r: int) -> int:
    return prefix[r + 1] - prefix[l]


nums = [1, -2, 3, 5, -1]
prefix = [0, *accumulate(nums)]
print("sum(1..3)", range_sum(prefix, 1, 3))
''',
        "10 · Interview patterns (templates)",
        None,
    ),
    SyllabusTopic(
        "pattern-graph-bfs",
        "Template: BFS on an adjacency list",
        "Level-order style traversal from a start node.",
        '''from collections import deque
from typing import Dict, List


def bfs(graph: Dict[int, List[int]], start: int) -> List[int]:
    out: List[int] = []
    q = deque([start])
    seen = {start}
    while q:
        u = q.popleft()
        out.append(u)
        for v in graph.get(u, []):
            if v not in seen:
                seen.add(v)
                q.append(v)
    return out


g = {0: [1, 2], 1: [3], 2: [], 3: []}
print(bfs(g, 0))
''',
        "10 · Interview patterns (templates)",
        None,
    ),
    SyllabusTopic(
        "pattern-binary-search-answer",
        "Template: binary search on an answer",
        "When the search space is monotonic (minimize/maximize feasible value).",
        '''from typing import Callable


def first_true(lo: int, hi: int, pred: Callable[[int], bool]) -> int:
    while lo < hi:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


print(first_true(0, 100, lambda n: n * n >= 50))
''',
        "10 · Interview patterns (templates)",
        None,
    ),
    SyllabusTopic(
        "dsa-two-sum-warmup",
        "DSA warm-up: hash map pattern",
        "Classic pattern for arrays + targets.",
        '''from typing import List

def two_sum(nums: List[int], target: int) -> List[int]:
    # TODO: value -> index
    return []

print(two_sum([2, 7, 11, 15], 9))
''',
        "10 · Interview patterns (templates)",
        None,
    ),
]
