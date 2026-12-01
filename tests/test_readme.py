# Copyright 2026 Christophe Le Douarec
"""Tests that the README tells the options, the rules and the profiles."""

import re
from pathlib import Path
from typing import Final

import click

from documentation_checker.cli import main
from documentation_checker.extract.html.profiles import PROFILE_NAMES
from documentation_checker.rules import RULES

README: Final = (Path(__file__).parents[1] / "README.md").read_text(
    encoding="utf-8",
)
# The first cell of the header of the table of the options, whose columns
# are the commands, and of the tables of the rules.
OPTIONS_HEADER: Final = "Option"
RULES_HEADER: Final = "Rule"
SEVERITY_HEADER: Final = "Severity"
# The mark of a command that takes the option of a row.
TAKES: Final = "\U00002713"
_FENCE: Final = "```"
_OPTION: Final = re.compile(r"`(--?[a-z][-a-z]*)")
_COMMAND: Final = re.compile(r"`([a-z]+)`")
_CELL_SEPARATOR: Final = re.compile(r"(?<!\\)\|")


def _cells(row: str) -> list[str]:
    """Return the cells of a row of a Markdown table."""
    return [cell.strip() for cell in _CELL_SEPARATOR.split(row.strip())[1:-1]]


def _tables(first: str) -> list[list[list[str]]]:
    """Return the tables of the README whose header starts with a cell.

    The lines of code blocks are never taken for rows, and the delimiter
    row under the header is left out.
    """
    tables: list[list[list[str]]] = []
    rows: list[list[str]] = []
    fenced = False
    for line in [*README.splitlines(), ""]:
        if line.startswith(_FENCE):
            fenced = not fenced
        if not fenced and line.startswith("|"):
            rows.append(_cells(line))
            continue
        if rows and rows[0][0] == first:
            tables.append([rows[0], *rows[2:]])
        rows = []
    return tables


def _options(command: click.Command) -> set[str]:
    """Return the options of a command, short and long."""
    return {
        option
        for parameter in command.params
        for option in (*parameter.opts, *parameter.secondary_opts)
        if option.startswith("-")
    }


def test_options_table_gives_each_command_its_options() -> None:
    """The table of the options marks exactly the options of each command."""
    assert isinstance(main, click.Group)
    [[header, *rows]] = _tables(OPTIONS_HEADER)
    columns = {
        index: match.group(1)
        for index, cell in enumerate(header)
        if (match := _COMMAND.fullmatch(cell))
    }
    assert set(columns.values()) == set(main.commands)
    told: dict[str, set[str]] = {name: set() for name in columns.values()}
    for row in rows:
        options = set(_OPTION.findall(row[0]))
        assert options, row
        for index, name in columns.items():
            if row[index] == TAKES:
                told[name] |= options
    for name, options in told.items():
        assert options == _options(main.commands[name]), name


def test_rule_tables_give_each_rule_once_with_its_severity() -> None:
    """The tables of the rules list each rule once, with its severity."""
    tables = _tables(RULES_HEADER)
    assert tables
    told = []
    for header, *rows in tables:
        column = header.index(SEVERITY_HEADER)
        for row in rows:
            rule = row[0].strip("`")
            assert rule in RULES, rule
            severity = row[column].split(",")[0]
            assert severity == RULES[rule].severity.label, rule
            told.append(rule)
    assert sorted(told) == sorted(RULES)


def test_readme_names_every_profile() -> None:
    """Each HTML profile is named in the README."""
    for name in PROFILE_NAMES:
        assert f"`{name}`" in README, name


def test_readme_tells_the_extra() -> None:
    """The README tells how to install the pdf-tables extra."""
    assert "documentation-checker[pdf-tables]" in README
