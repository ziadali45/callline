import random
import string

from callline.errors import CalllineError
from callline.money import parse_cents
from harness import run_cli


def test_money_parser_never_crashes():
    rng = random.Random(20261227)
    alphabet = string.digits + ".,-+eEabc$ "
    for _ in range(500):
        text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
        try:
            value = parse_cents(text, "amount")
            assert isinstance(value, int)
        except CalllineError:
            pass


def test_cli_garbage_never_tracebacks(db_path, capsys):
    rng = random.Random(7)
    words = [
        "client",
        "list",
        "show",
        "add",
        "report",
        "action",
        "health",
        "--limit",
        "x",
        "-1",
        "999999999999999999",
        "",
        "CLI-1",
        "%_",
    ]
    for _ in range(60):
        argv = [rng.choice(words) for _ in range(rng.randint(1, 4))]
        code, _out, err = run_cli(db_path, capsys, *argv)
        assert code in (0, 1, 2)
        assert "Traceback" not in err
