import pytest

from src.orbitalops.cli import parse_arguments


def test_default_arguments():
    args = parse_arguments([])

    assert args.steps == 20
    assert args.delay == pytest.approx(1.0)


def test_custom_arguments():
    args = parse_arguments(
        ["--steps", "60", "--delay", "0.25"]
    )

    assert args.steps == 60
    assert args.delay == pytest.approx(0.25)


def test_zero_steps_and_delay_are_allowed():
    args = parse_arguments(
        ["--steps", "0", "--delay", "0"]
    )

    assert args.steps == 0
    assert args.delay == pytest.approx(0.0)


@pytest.mark.parametrize(
    "arguments",
    [
        ["--steps", "-1"],
        ["--steps", "1.5"],
        ["--steps", "hello"],
        ["--delay", "-0.1"],
        ["--delay", "nan"],
        ["--delay", "inf"],
        ["--delay", "hello"],
    ],
)
def test_invalid_arguments_exit_with_error(arguments):
    with pytest.raises(SystemExit) as error:
        parse_arguments(arguments)

    assert error.value.code == 2