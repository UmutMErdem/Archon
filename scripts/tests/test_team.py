import json
import os
import subprocess
import sys

import pytest

import team


def task(name, owns=None, **extra):
    return {"id": name, "title": name, "owns": owns or [f"src/{name}.py"], "done": "works", **extra}


@pytest.fixture
def run(tmp_path):
    project = tmp_path / "project"
    project.mkdir()

    def call(*args, plan=None):
        args = list(args)
        if plan is not None:
            path = tmp_path / "plan.json"
            path.write_text(json.dumps({"goal": "Ship", "tasks": plan}), encoding="utf-8")
            args += ["--plan", str(path)]
        return team.main([*args, "--target", str(project)])

    call.project = project
    call.board = lambda: team.load_json(team.board_path(str(project)))
    return call


def mode(tasks):
    return team.formation(team.parse_plan({"goal": "g", "tasks": tasks})[1])


@pytest.mark.parametrize(
    ("tasks", "expected", "workers"),
    [
        ([task("a", size="l")], "solo", 1),
        ([task("a", size="s"), task("b", size="s"), task("c", size="s")], "solo", 1),
        ([task("a"), task("b", depends=["a"])], "solo", 1),
        ([task("a", risk="high")], "pair", 1),
        ([task("a"), task("b"), task("c", depends=["a", "b"])], "team", 2),
        ([task(f"t{i}") for i in range(9)], "department", 9),
    ],
)
def test_team_size_follows_independent_work(tasks, expected, workers):
    form = mode(tasks)
    assert (form["mode"], form["workers"]) == (expected, workers)


@pytest.mark.parametrize(
    ("main_model", "chosen", "expected"),
    [
        ("claude-opus-5-6", "", ["claude-haiku-5-5", "claude-sonnet-5-6", "claude-opus-5-6"]),
        ("claude-sonnet-5-6", "", ["claude-haiku-5-5", "claude-sonnet-5-6", "claude-sonnet-5-6"]),
        ("claude-haiku-5-5", "", ["claude-haiku-5-5"] * 3),
        ("other-pro", "", ["other-pro"] * 3),
        ("other-pro", "pro, base, mini", ["mini", "base", "pro"]),
        ("", "", [""] * 3),
    ],
)
def test_worker_models_follow_the_main_model(main_model, chosen, expected):
    assert list(team.pick_models(main_model, chosen).values()) == expected


def test_escalated_task_moves_to_the_stronger_model(run, capsys):
    plan = [task("a", size="s", check="pytest")]
    assert run("start", "--model", "claude-opus-5-6", plan=plan) == 0
    run("post", "a", "--status", "doing", "--by", "ali")
    run("post", "a", "--status", "blocked", "--by", "ali", "--note", "unclear")
    capsys.readouterr()
    run("brief", "a")
    assert "Model: claude-sonnet-5-6" in capsys.readouterr().out


def test_models_need_three_names(run):
    assert run("start", "--models", "one,two", plan=[task("a")]) == 1


def test_reviewers_grow_with_the_team():
    assert mode([task(f"t{i}") for i in range(9)])["reviewers"] == 3


@pytest.mark.parametrize(
    ("extra", "level"),
    [
        ({"size": "s", "check": "pytest"}, "junior"),
        ({"size": "s"}, "mid"),
        ({}, "mid"),
        ({"size": "s", "check": "pytest", "risk": "high"}, "senior"),
        ({"level": "senior"}, "senior"),
        ({"risk": "high", "level": "junior"}, "senior"),
    ],
)
def test_level_follows_risk_and_size_and_cannot_be_lowered(extra, level):
    assert team.parse_plan({"goal": "g", "tasks": [task("a", **extra)]})[1]["a"]["level"] == level


@pytest.mark.parametrize(
    ("tasks", "message"),
    [
        ([task("a", ["src/"]), task("b", ["SRC/x.py"])], "both own"),
        ([task("a", depends=["b"]), task("b", depends=["a"])], "circle"),
        ([task("a", depends=["z"])], "unknown"),
        ([task("a", ["../x"])], "inside the project"),
        ([task("a", ["src/*.py"])], "globs"),
        ([task("a"), task("a")], "unique"),
        ([task("a", owner="x")], "keys from"),
        ([{"id": "a", "title": "a", "owns": ["x"]}], "`done` is missing"),
        ([task("a", size="xl")], "size is"),
    ],
)
def test_bad_plans_are_refused(run, tasks, message, capsys):
    assert run("start", plan=tasks) == 1
    assert message in capsys.readouterr().err
    assert run.board() == {}


def test_shared_file_is_fine_when_one_task_waits_for_the_other(run):
    assert run("start", plan=[task("a", ["x.py"]), task("b", ["x.py"], depends=["a"])]) == 0


def test_dry_run_opens_no_board(run):
    assert run("start", "--dry-run", plan=[task("a")]) == 0
    assert not (run.project / ".archon").exists()


def test_workflow_needs_order_evidence_and_another_reviewer(run, capsys):
    run("start", plan=[task("a"), task("b", depends=["a"])])
    refused = [
        ("post", "b", "--status", "doing", "--by", "ali"),
        ("post", "a", "--status", "done", "--by", "ali", "--note", "x"),
    ]
    for args in refused:
        assert run(*args) == 1
    assert run("post", "a", "--status", "doing", "--by", "ali") == 0
    assert run("post", "a", "--status", "review", "--by", "ali") == 1
    assert run("post", "a", "--status", "review", "--by", "ali", "--note", "9 passed") == 0
    assert run("post", "a", "--status", "done", "--by", "Ali", "--note", "ok") == 1
    assert "own task" in capsys.readouterr().err
    assert run("post", "a", "--status", "done", "--by", "vera", "--note", "9 passed") == 0
    assert run("post", "b", "--status", "doing", "--by", "ali") == 0
    assert run("close") == 1
    assert run("close", "--abandon") == 0
    assert run("status") == 1


def test_blocked_and_repeated_rework_go_up_a_level():
    entry = {"level": "junior", "status": "doing", "by": "ali", "rework": 0, "notes": []}
    team.move(entry, "blocked", "ali", "unclear")
    assert entry["level"] == "mid"
    for _ in range(2):
        team.move(entry, "doing", "ali", "")
        team.move(entry, "review", "ali", "ran it")
        team.move(entry, "rework", "vera", "edge case fails")
    assert entry["level"] == "senior"


def test_brief_names_limits_and_earlier_results(run, capsys):
    run("start", plan=[task("a"), task("b", depends=["a"], persona="fpga_digital")])
    run("post", "a", "--status", "doing", "--by", "ali", "--note", "token=abc12345xyz")
    capsys.readouterr()
    assert run("brief", "b") == 0
    out = capsys.readouterr().out
    for expected in (
        "src/b.py",
        "own them (a)",
        "ali → doing",
        "load fpga_digital",
        "Never commit",
    ):
        assert expected in out
    assert "abc12345xyz" not in out


def test_running_team_is_not_overwritten(run):
    assert run("start", plan=[task("a")]) == 0
    assert run("start", plan=[task("b")]) == 1
    assert list(run.board()["tasks"]) == ["a"]


def test_close_reports_files_that_nobody_owned(run, capsys):
    run("start", plan=[task("a")])
    later = team.time.time() + 60
    for name in ("a.py", "other.py"):
        (run.project / "src").mkdir(exist_ok=True)
        path = run.project / "src" / name
        path.write_text("x", encoding="utf-8")
        os.utime(path, (later, later))
    capsys.readouterr()
    run("close", "--abandon")
    out = capsys.readouterr().out
    assert "owned by no task: src/other.py." in out


def test_parallel_posts_are_all_kept(run):
    names = [f"t{i}" for i in range(8)]
    run("start", plan=[task(n) for n in names])
    jobs = [
        subprocess.Popen(
            [sys.executable, team.__file__, "post", n, "--status", "doing", "--by", n]
            + ["--target", str(run.project)],
            stdout=subprocess.DEVNULL,
        )
        for n in names
    ]
    assert [j.wait(timeout=60) for j in jobs] == [0] * 8
    assert {t["by"] for t in run.board()["tasks"].values()} == set(names)
    assert not (run.project / ".archon" / "team.lock").exists()
