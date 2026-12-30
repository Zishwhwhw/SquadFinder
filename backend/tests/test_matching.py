import pytest

from app.matching import compatibility


@pytest.mark.parametrize(
    ("skills", "required", "primary", "secondary", "free", "team", "score"),
    [
        (["SQL", "python"], ["Python", "SQL"], "Backend", "", ["a", "b", "c"], ["a", "b"], 100),
        ([], [], "QA", "", [], [], 0),
        (["SQL"], ["sql", "git"], "QA", "Backend", ["a"], ["a", "b"], 50),
        (["SQL", "SQL"], ["SQL"], "Frontend", "", [], [], 50),
        (["SQL", "git"], ["git", "react"], "Backend", "", ["a"], ["b"], 47),
        ([], ["js"], "QA", "Backend", [], ["a"], 15),
    ],
)
def test_weighted_score(skills, required, primary, secondary, free, team, score):
    result = compatibility(skills, required, primary, secondary, "Backend", free, team)
    assert result.percent == score
    assert all(0 <= part <= 1 for part in (result.stack, result.role, result.time))
