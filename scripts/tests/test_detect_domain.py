import os
import shutil
import subprocess

import pytest

import detect_domain as dd
from archon_core import load_registry


def make(root, *paths):
    for p in paths:
        target = root / p
        if p.endswith("/"):
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("", encoding="utf-8")


def test_patterns():
    assert dd.patterns("`a.ini`, `*.ino`, HAL headers, `*.hex` / `*.bin`") == [
        "a.ini",
        "*.ino",
        "*.hex",
        "*.bin",
    ]


def test_embedded_project_with_supporting_domains(tmp_path, capsys):
    make(
        tmp_path,
        "platformio.ini",
        "src/main.ino",
        "src/util.ino",
        "hw/board.kicad_pcb",
        "Dockerfile",
        ".github/workflows/ci.yml",
        "firmware.hex",
        "node_modules/package.json",
    )
    assert dd.main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "Tier 1: embedded_iot.md" in out
    assert "devops.md" in out.split("Tier 2:")[1]
    assert "hardware_design.md" in out.split("Tier 2:")[1]
    assert "web_mobile_apps.md" not in out


def test_weak_signals_never_select_tier1(tmp_path, capsys):
    make(tmp_path, "requirements.txt", "docs/", "data.csv")
    assert dd.main([str(tmp_path)]) == 0
    assert "No strong signal matched" in capsys.readouterr().out


def test_tie_asks_user(tmp_path, capsys):
    make(tmp_path, "contract.sol", "main.rs")
    dd.main([str(tmp_path)])
    assert "Tie for Tier 1" in capsys.readouterr().out


def test_tier2_limit_and_case_sensitivity(tmp_path):
    make(
        tmp_path,
        "a.ino",
        "b.ino",
        "c.ino",
        "x.kicad_pcb",
        "Dockerfile",
        "net.frr",
        "main.rs",
        "model.ipynb",
        "assets/",
    )
    registry = load_registry()
    tier1, tier2, rest = dd.assign_tiers(dd.score(str(tmp_path), registry), registry)
    assert tier1 == "embedded_iot.md"
    assert len(tier2) == 3 and len(rest) == 2
    assert "game_dev.md" not in tier2 + rest


def test_not_a_directory(tmp_path, capsys):
    assert dd.main([str(tmp_path / "missing")]) == 2


BUILD_OUTPUT = (
    ".pio/libdeps/nucleo/Lib/examples/Blink/Blink.ino",
    ".pio/build/nucleo/package.xml",
    ".pioenvs/nucleo/package.xml",
    ".piolibdeps/Lib/examples/Demo/Demo.ino",
    "cmake-build-debug/package.xml",
    ".vscode/ipch/abc/package.xml",
    "build/package.xml",
)


def test_build_outputs_produce_no_signals(tmp_path):
    make(tmp_path, *BUILD_OUTPUT)
    results = dd.score(str(tmp_path), load_registry())
    assert all(r["strong"] == 0 and r["weak"] == 0 for r in results.values())


def test_platformio_firmware_ignores_vendored_examples(tmp_path, capsys):
    make(tmp_path, "platformio.ini", "src/main.cpp", "include/board.h", *BUILD_OUTPUT)
    assert dd.main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "Tier 1: embedded_iot.md" in out
    assert "Tier 2: -" in out
    assert "robotics.md" not in out and "*.ino" not in out


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_gitignore_of_target_repo_is_honored(tmp_path, capsys):
    make(tmp_path, "platformio.ini", "gen/package.xml", "keep/package.xml")
    (tmp_path / ".gitignore").write_text("gen/\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    results = dd.score(str(tmp_path), load_registry())
    assert results["embedded_iot.md"]["strong"] == 1
    assert results["robotics.md"]["strong"] == 1  # keep/ is untracked but not ignored


@pytest.mark.parametrize(
    ("persona", "paths"),
    [
        (
            "embedded_iot.md",
            [
                "CMakeLists.txt",
                "Core/Inc/stm32f4xx_hal_conf.h",
                "Core/Inc/FreeRTOSConfig.h",
                "a.ioc",
            ],
        ),
        ("systems_programming.md", ["Cargo.toml", "src/main.rs", "setup.cfg", "CMakeLists.txt"]),
        (
            "web_mobile_apps.md",
            ["pubspec.yaml", "lib/main.dart", "lib/a.dart", "lib/b.dart", "lib/c.dart"]
            + ["android/app/src/main/AndroidManifest.xml", "ios/Runner/AppDelegate.swift"],
        ),
        ("mobile_native.md", ["build.gradle", "app/build.gradle", "app/src/AndroidManifest.xml"]),
        ("mobile_native.md", ["App.xcodeproj/project.pbxproj", "App/main.m"]),
        ("blockchain.md", ["hardhat.config.ts", "contracts/A.sol", "package.json"]),
        ("api_design.md", ["openapi.yml", "main.go"]),
        ("erp_enterprise.md", ["sale/__manifest__.py", "sale/models/a.py"]),
        ("mechanical_cad.md", ["BRACKET.STEP", "PLATE.SLDPRT"]),
        ("technical_writing.md", ["docusaurus.config.ts"]),
        ("application_engineering.md", ["bid/RFP_pump_station.docx", "bid/compliance_matrix.xlsx"]),
    ],
)
def test_common_project_layouts(tmp_path, persona, paths):
    make(tmp_path, *paths)
    registry = load_registry()
    assert dd.assign_tiers(dd.score(str(tmp_path), registry), registry)[0] == persona


@pytest.mark.parametrize(
    "paths",
    [["setup.py", "setup.cfg"], ["CMakeLists.txt", "a.cpp"], ["vendor/x/Dockerfile"], ["start.s"]]
    + [["Pods/A/a.swift"], [".terraform/m/main.tf"], [".gradle/x.ipynb"]],
)
def test_ordinary_files_select_no_domain(tmp_path, paths):
    make(tmp_path, *paths)
    assert all(r["strong"] == 0 for r in dd.score(str(tmp_path), load_registry()).values())


def make_link(link, target):
    if os.name == "nt":
        __import__("_winapi").CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


def test_links_are_not_followed(tmp_path):
    make(tmp_path, "p/platformio.ini", "p/a/x.txt", "outside/b.kicad_pcb")
    make_link(tmp_path / "p" / "a" / "loop", tmp_path / "p")
    make_link(tmp_path / "p" / "other", tmp_path / "outside")
    results = dd.score(str(tmp_path / "p"), load_registry())
    assert results["embedded_iot.md"]["strong"] == 1
    assert results["hardware_design.md"]["strong"] == 0
