import random
import time
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.progress import BarColumn, Progress, TextColumn
from rich import box
from game.attacks import ATTACKS
from game.dialog import narrate, think

console = Console()


def _hp_bar(hp: int, max_hp: int, width: int = 20) -> str:
    filled = max(0, round((hp / max_hp) * width))
    color = "green" if hp > max_hp * 0.6 else "yellow" if hp > max_hp * 0.3 else "red"
    bar = "█" * filled + "░" * (width - filled)
    return f"[{color}]{bar}[/] [{color}]{hp}/{max_hp}[/]"


def show_combat_hud(player: dict, enemy: dict):
    t = Table(box=box.DOUBLE_EDGE, expand=True)
    t.add_column("El Rocho", style="bold cyan", justify="center")
    t.add_column("VS", style="dim", justify="center", width=4)
    t.add_column(enemy["name"], style="bold red", justify="center")

    t.add_row(
        Text.from_markup(_hp_bar(player["hp"], player["max_hp"])),
        Text("⚡", justify="center"),
        Text.from_markup(_hp_bar(enemy["hp"], enemy["max_hp"])),
    )
    console.print(t)


def pick_attack(player: dict) -> dict | None:
    t = Table(box=box.SIMPLE_HEAVY, show_header=True, title="[bold cyan]── ATTACKS ──[/]")
    t.add_column("#", style="dim", width=3)
    t.add_column("Move", style="bold cyan")
    t.add_column("DMG", justify="right")
    t.add_column("FX", style="yellow")
    t.add_column("Flavour", style="dim italic")

    for i, key in enumerate(player["attacks"]):
        a = ATTACKS[key]
        t.add_row(
            str(i + 1),
            a["name"],
            f"{a['damage'][0]}–{a['damage'][1]}",
            a["effect"],
            a["desc"],
        )

    t.add_row("0", "[dim]Run[/]", "—", "—", "[dim]self-preservation[/]")
    console.print(t)

    while True:
        raw = console.input("[cyan]>[/] ").strip()
        if raw == "0":
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(player["attacks"]):
            return ATTACKS[player["attacks"][int(raw) - 1]]
        console.print("[red]Pick a valid number.[/]")


def do_attack(attacker: dict, defender: dict, attack_data: dict) -> int:
    base = random.randint(*attack_data["damage"])
    bonus = attacker.get("toxicity", 0)
    dmg = base + bonus
    defender["hp"] = max(0, defender["hp"] - dmg)
    return dmg


def enemy_turn(enemy: dict, player: dict) -> int:
    atk = random.choice(enemy["attacks"])
    dmg = random.randint(*atk["damage"])
    player["hp"] = max(0, player["hp"] - dmg)
    console.print(f"[red]{enemy['name']} uses [bold]{atk['name']}[/] — {dmg} dmg![/]")
    return dmg


def run_combat(player: dict, enemy: dict) -> bool:
    """Returns True if player wins, False if fled/dead."""
    console.rule(f"[bold red]⚔  COMBAT: {enemy['name'].upper()}  ⚔[/]")
    time.sleep(0.4)

    while player["hp"] > 0 and enemy["hp"] > 0:
        console.print()
        show_combat_hud(player, enemy)
        think(player, "combat")

        attack_data = pick_attack(player)

        if attack_data is None:
            narrate("You bolt into the dark water. Tactical retreat. Definitely not cowardice.")
            player["sanity"] -= 3
            return False

        dmg = do_attack(player, enemy, attack_data)
        console.print(f"[cyan]You use [bold]{attack_data['name']}[/] — [bold]{dmg}[/] dmg! {attack_data['desc']}[/]")
        time.sleep(0.5)

        if enemy["hp"] <= 0:
            break

        enemy_turn(enemy, player)
        time.sleep(0.5)

    if player["hp"] <= 0:
        console.print(Panel("[bold red]YOU BLACKED OUT.[/]\n[dim]The abyss took you. Temporarily.[/]", border_style="red"))
        player["hp"] = 10
        player["sanity"] -= 10
        return False

    console.print(Panel(
        f"[bold green]{enemy['name']} is down.[/]\n[dim]{enemy.get('death_line', 'They sink into the dark.')}[/]",
        border_style="green",
    ))
    player["cred"]   += enemy.get("cred_reward", 10)
    player["wanted"] += enemy.get("wanted_reward", 5)
    return True
