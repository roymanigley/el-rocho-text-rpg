from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from game.player import new_player, show_stats
from game.ascii import render_el_rocho
from game.dialog import narrate
from game.scenes import (
    scene_intro,
    scene_coral_shop,
    scene_debt_collector,
    scene_gang_recruitment,
    scene_simulation_glitch,
    scene_boss_fight,
    scene_gang_shakedown,
    scene_gang_territory,
    scene_gang_rat,
    scene_gang_smuggling,
    scene_courier_job,
    scene_regime_encounter,
    scene_the_choice,
    scene_final_boss,
    scene_simulation_reveal,
)
from game.shop import visit_shop
from game.utils import clear, wait_enter, prompt

console = Console()

SCENE_ORDER = [
    scene_coral_shop,
    scene_debt_collector,
    scene_gang_recruitment,
    scene_simulation_glitch,
    scene_boss_fight,
    scene_gang_shakedown,
    scene_gang_territory,
    scene_gang_rat,
    scene_gang_smuggling,
    scene_courier_job,
    scene_regime_encounter,
    scene_the_choice,
    scene_final_boss,
    scene_simulation_reveal,
]


def _offer_shop(player: dict):
    if player['hp'] <= 60 or player['sanity'] <= 60:
        console.print()
        console.print(
            "  [bold cyan]Visit Dr. Brine's — buy medicine (y/N)[/]")
        console.print()
        while True:
            c = prompt().lower()
            if c == "y":
                visit_shop(player)
                break
            else:
                break
            console.print("[red]S to shop, C to continue.[/]")


def show_title(cycle: int = 1):
    clear()
    cycle_line = f"[dim]Cycle {cycle} of ∞[/]\n\n" if cycle > 1 else "\n"
    console.print(Panel(
        "[bold cyan]EL ROCHO[/]\n"
        "[dim]Neon Abyss[/]\n"
        + cycle_line +
        "[dim italic]a text RPG about crime, jellyfish, and the nature of reality[/]",
        border_style="cyan",
        expand=False,
        padding=(1, 6),
    ))
    console.print()


def _new_game_plus(player: dict) -> bool:
    """Returns True if the player wants to loop."""
    console.print()
    console.print(Panel(
        "[bold magenta]NEW CYCLE DETECTED[/]\n\n"
        "[dim]The simulation is resetting. El Rocho persists.\n"
        "Stats reset. Knowledge doesn't.[/]",
        border_style="magenta",
        expand=False,
        padding=(1, 4),
    ))
    console.print()
    console.print("  [bold cyan]1.[/] Begin new cycle")
    console.print("  [bold cyan]2.[/] Exit the simulation")
    console.print()
    c = prompt()
    return c == "1"


def show_game_over(player: dict, cycle: int):
    clear()
    render_el_rocho(player)
    console.print(Rule("[bold magenta]END OF CYCLE[/]", style="magenta"))
    console.print()
    show_stats(player)
    console.print()

    if player["flags"].get("beat_final_boss"):
        boss = player["flags"].get("final_boss_name", "them")
        narrate(
            f"You beat {boss}. You saw the code. You know what you are.\n\n"
            "The Abyss is still running. The lab is still watching. "
            "Somewhere above the surface, a timer resets."
        )
    else:
        narrate(
            "The Abyss keeps humming. Whatever you saw in that wall — "
            "you can't unsee it. The Neon Eels are watching. "
            "Something is watching the Neon Eels.\n\n"
            "El Rocho continues. Somehow."
        )
    console.print()


def _ng_plus_player(old: dict, cycle: int) -> dict:
    """Carry knowledge flags into a fresh player for New Game+."""
    fresh = new_player()
    fresh["flags"]["ng_plus"] = True
    fresh["flags"]["cycle"] = cycle
    # carry discovered lore flags so the writing can branch
    for key in ("knows_truth", "saw_glitch", "opened_container"):
        if old["flags"].get(key):
            fresh["flags"][key] = True
    # small stat bonus per cycle
    bonus = (cycle - 1) * 5
    fresh["max_hp"] += bonus
    fresh["hp"] += bonus
    return fresh


def run():
    cycle = 1
    while True:
        show_title(cycle)
        wait_enter()

        player = new_player() if cycle == 1 else _ng_plus_player(player, cycle)  # noqa: F821
        if cycle == 1:
            scene_intro(player)

        for scene_fn in SCENE_ORDER:
            if player["hp"] <= 0:
                break
            scene_fn(player)
            if player["hp"] > 0:
                _offer_shop(player)

        show_game_over(player, cycle)

        if not _new_game_plus(player):
            console.print(
                "\n[dim]El Rocho drifts into the dark. The simulation continues without him.[/]\n")
            break

        cycle += 1
