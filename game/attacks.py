from rich.console import Console
from rich.table import Table
from rich import box

console = Console()

ATTACKS = {
    "toxic_spit": {
        "name":   "Toxic Spit",
        "damage": (3, 7),
        "effect": "poison",
        "desc":   "You spit something deeply questionable.",
    },
    "shock_pulse": {
        "name":   "Shock Pulse",
        "damage": (4, 9),
        "effect": "stun",
        "desc":   "Bio-electric discharge. Very rude.",
    },
    "ink_bomb": {
        "name":   "Ink Bomb",
        "damage": (2, 5),
        "effect": "blind",
        "desc":   "A cloud of black ink. Classic.",
    },
    "death_roll": {
        "name":   "Death Roll",
        "damage": (6, 14),
        "effect": "bleed",
        "desc":   "You spin at high RPM into your enemy.",
    },
    "neon_sting": {
        "name":   "Neon Sting",
        "damage": (5, 10),
        "effect": "burn",
        "desc":   "Glowing barb to the face. Stylish.",
    },
    "null_spike": {
        "name":   "Null Spike",
        "damage": (10, 18),
        "effect": "reality_tear",
        "desc":   "You punch a hole in the simulation. It hurts them more than it should.",
    },
}


def learn_attack(player: dict, new_attack: str):
    if new_attack in player["known_attacks"]:
        console.print("[dim]You already know that move.[/]")
        return

    player["known_attacks"].append(new_attack)

    if len(player["attacks"]) < 4:
        player["attacks"].append(new_attack)
        console.print(f"[bold green]Learned: {ATTACKS[new_attack]['name']}![/]")
        return

    console.print(f"\n[bold yellow]Learned: {ATTACKS[new_attack]['name']}[/] — but your slots are full.")
    console.print("[dim]Choose an attack to replace:[/]\n")

    t = Table(box=box.SIMPLE_HEAVY, show_header=True)
    t.add_column("#", style="dim", width=3)
    t.add_column("Attack", style="bold cyan")
    t.add_column("Damage")
    t.add_column("Effect", style="yellow")

    for i, atk_key in enumerate(player["attacks"]):
        a = ATTACKS[atk_key]
        t.add_row(str(i + 1), a["name"], f"{a['damage'][0]}–{a['damage'][1]}", a["effect"])

    console.print(t)

    while True:
        choice = console.input("[cyan]Replace slot #[/] ").strip()
        if choice.isdigit() and 1 <= int(choice) <= 4:
            player["attacks"][int(choice) - 1] = new_attack
            console.print(f"[green]Replaced with {ATTACKS[new_attack]['name']}.[/]")
            return
        console.print("[red]Pick 1–4.[/]")
