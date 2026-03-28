"""Seed demo user, practice sets, and problem catalog."""

from sqlmodel import select

from database.session import get_session
from models.practice_set import PracticeSet
from models.problem import Problem
from models.user import User
from repositories.user_repository import UserRepository


def seed_demo_user() -> None:
    with get_session() as session:
        if session.exec(select(User)).first():
            return
    UserRepository.create_demo_user("demo", "demo123", "Demo learner")


def seed_practice_sets() -> None:
    with get_session() as session:
        if session.exec(select(PracticeSet)).first():
            return
        session.add(
            PracticeSet(
                name="Python practice",
                slug="python",
                description="Language concepts, idioms, and small exercises",
                kind="python",
                sort_order=0,
            )
        )
        session.add(
            PracticeSet(
                name="DSA (Python)",
                slug="dsa",
                description="Data structures & algorithms — patterns you can reuse",
                kind="dsa",
                sort_order=1,
            )
        )
        session.commit()


def seed_problems() -> None:
    with get_session() as session:
        if session.exec(select(Problem)).first():
            return
        py = session.exec(select(PracticeSet).where(PracticeSet.slug == "python")).first()
        dsa = session.exec(select(PracticeSet).where(PracticeSet.slug == "dsa")).first()
        if not py or not dsa:
            return

        session.add(
            Problem(
                practice_set_id=py.id,
                slug="list-comprehensions",
                title="List comprehensions",
                description="Rewrite the loop using a list comprehension that squares even numbers from 0..n.",
                starter_code='''n = 10
# TODO: replace the loop with a single list comprehension
out = []
for x in range(n + 1):
    if x % 2 == 0:
        out.append(x * x)
print(out)
''',
                difficulty="easy",
                sort_order=0,
            )
        )
        session.add(
            Problem(
                practice_set_id=py.id,
                slug="context-managers",
                title="Context managers (with)",
                description="Implement a minimal context manager using contextlib.contextmanager that prints enter/exit.",
                starter_code='''from contextlib import contextmanager

@contextmanager
def my_resource(name: str):
    # TODO: print before yield and after
    yield name

with my_resource("db") as r:
    print("using", r)
''',
                difficulty="medium",
                sort_order=1,
            )
        )
        session.add(
            Problem(
                practice_set_id=dsa.id,
                slug="two-sum",
                title="Two Sum",
                description="Given nums and target, return indices i, j such that nums[i]+nums[j]==target. Classic hash map.",
                starter_code='''from typing import List

def two_sum(nums: List[int], target: int) -> List[int]:
    # TODO
    return []

print(two_sum([2, 7, 11, 15], 9))
''',
                difficulty="easy",
                sort_order=0,
            )
        )
        session.add(
            Problem(
                practice_set_id=dsa.id,
                slug="valid-parentheses",
                title="Valid parentheses",
                description="Return True if brackets (), [], {} are balanced.",
                starter_code='''def is_valid(s: str) -> bool:
    # TODO: use a stack
    return False

print(is_valid("()[]{}"))
''',
                difficulty="easy",
                sort_order=1,
            )
        )
        session.commit()


def seed_problem_sample_io() -> None:
    """Backfill sample stdin/stdout hints + add extra DSA rows (idempotent)."""
    with get_session() as session:
        backfill: list[tuple[str, str | None, str | None]] = [
            (
                "two-sum",
                "nums = [2,7,11,15], target = 9 (embedded in starter)",
                "[0, 1]",
            ),
            (
                "valid-parentheses",
                's = "()[]{}" (embedded in starter)',
                "True",
            ),
            (
                "list-comprehensions",
                "n = 10 (embedded)",
                "[0, 4, 16, 36, 64, 100]",
            ),
            (
                "context-managers",
                None,
                "using db",
            ),
        ]
        for slug, sin, sout in backfill:
            p = session.exec(select(Problem).where(Problem.slug == slug)).first()
            if p and not p.sample_output:
                p.sample_input = sin
                p.sample_output = sout
                session.add(p)

        dsa = session.exec(select(PracticeSet).where(PracticeSet.slug == "dsa")).first()
        if dsa:
            extras: list[tuple[str, str, str, str, str | None, str | None, str, int]] = [
                (
                    "max-subarray-kadane",
                    "Maximum subarray (Kadane)",
                    "Return the largest sum of a contiguous subarray.",
                    '''def max_sub(nums: list[int]) -> int:
    # TODO: Kadane
    return 0


print(max_sub([-2, 1, -3, 4, -1, 2, 1, -5, 4]))
''',
                    "embedded in starter",
                    "6",
                    "medium",
                    3,
                ),
                (
                    "contains-duplicate",
                    "Contains duplicate",
                    "Return True if any value appears at least twice.",
                    '''from typing import List


def has_duplicate(nums: List[int]) -> bool:
    # TODO
    return False


print(has_duplicate([1, 2, 3, 1]))
''',
                    "embedded in starter",
                    "True",
                    "easy",
                    4,
                ),
                (
                    "binary-search",
                    "Binary search",
                    "Given sorted nums and target, return index or -1.",
                    '''from typing import List


def search(nums: List[int], target: int) -> int:
    # TODO
    return -1


print(search([-1, 0, 3, 5, 9, 12], 9))
''',
                    "embedded in starter",
                    "4",
                    "easy",
                    5,
                ),
            ]
            for slug, title, desc, code, si, so, diff, order in extras:
                if session.exec(select(Problem).where(Problem.slug == slug)).first():
                    continue
                session.add(
                    Problem(
                        practice_set_id=dsa.id,
                        slug=slug,
                        title=title,
                        description=desc,
                        starter_code=code,
                        sample_input=si,
                        sample_output=so,
                        difficulty=diff,
                        sort_order=order,
                    )
                )
        session.commit()
