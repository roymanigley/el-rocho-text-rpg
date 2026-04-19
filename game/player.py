from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich import box

console = Console()


def new_player() -> dict:
    return {
        "hp":         100,
        "max_hp":     100,
        "cred":       0,
        "toxicity":   1,
        "glow":       1,
        "sanity":     100,
        "wanted":     0,
        "attacks":    ["toxic_spit", "shock_pulse"],
        "known_attacks": ["toxic_spit", "shock_pulse"],
        "flags":      {},
    }


def _bar(value: int, maximum: int, fill: str, color: str, width: int = 12) -> Text:
    filled = round((value / maximum) * width)
    bar = fill * filled + "░" * (width - filled)
    return Text(f"[{bar}] {value}/{maximum}", style=color)


def show_stats(player: dict):
    sanity_color = "green" if player["sanity"] > 60 else "yellow" if player["sanity"] > 30 else "magenta"
    hp_color     = "green" if player["hp"] > 60 else "yellow" if player["hp"] > 30 else "red"
    wanted_color = "green" if player["wanted"] == 0 else "yellow" if player["wanted"] < 30 else "red"

    t = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    t.add_column(style="dim cyan", width=10)
    t.add_column(width=26)
    t.add_column(style="dim cyan", width=10)
    t.add_column(width=26)

    t.add_row(
        "HP",      _bar(player["hp"],     player["max_hp"], "█", hp_color),
        "SANITY",  _bar(player["sanity"], 100,              "█", sanity_color),
    )
    t.add_row(
        "CRED",    Text(f"${player['cred']}", style="bold yellow"),
        "WANTED",  Text(f"{'★' * min(player['wanted'] // 10, 5)}  lv.{player['wanted']}", style=wanted_color),
    )
    t.add_row(
        "TOXICITY", Text(str(player["toxicity"]), style="green"),
        "GLOW",     Text(str(player["glow"]), style="cyan"),
    )
    console.print(t)
