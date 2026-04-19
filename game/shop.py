from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box
from game.utils import clear, prompt

console = Console()

STOCK = [
    {
        "key":   "brine_patch",
        "name":  "Brine Patch",
        "cost":  12,
        "desc":  "A damp compress soaked in healing brine. Smells awful.",
        "hp":    20,
        "sanity": 0,
    },
    {
        "key":   "kelp_compress",
        "name":  "Kelp Compress",
        "cost":  20,
        "desc":  "Standard deep-sea first aid. Gets the job done.",
        "hp":    40,
        "sanity": 0,
    },
    {
        "key":   "deep_tonic",
        "name":  "Deep Tonic",
        "cost":  30,
        "desc":  "Bitter. Effective. Don't ask what's in it.",
        "hp":    65,
        "sanity": 0,
    },
    {
        "key":   "full_vial",
        "name":  "Full Vial",
        "cost":  100,
        "desc":  "Complete restoration. Lab-grade. Suspiciously lab-grade.",
        "hp":    999,
        "sanity": 0,
    },
    {
        "key":   "clarity_shard",
        "name":  "Clarity Shard",
        "cost":  15,
        "desc":  "A crystalline chip that quiets the noise. Temporarily.",
        "hp":    0,
        "sanity": 20,
    },
]


def _show_stock(player: dict):
    t = Table(
        box=box.SIMPLE_HEAVY,
        title="[bold cyan]── DR. BRINE'S PRESSURE MEDICINE ──[/]",
        show_header=True,
        padding=(0, 1),
    )
    t.add_column("#",     style="dim",        width=3)
    t.add_column("Item",  style="bold white",  width=20)
    t.add_column("Cost",  style="yellow",      width=6)
    t.add_column("HP",    style="green",       width=6)
    t.add_column("SAN",   style="magenta",     width=6)
    t.add_column("Description", style="dim italic")

    for i, item in enumerate(STOCK, 1):
        hp_val = f"+{min(item['hp'],  player['max_hp']  )}" if item["hp"] else "—"
        san_val = f"+{item['sanity']}" if item["sanity"] else "—"
        affordable = "" if player["cred"] >= item["cost"] else " [dim](can't afford)[/]"
        t.add_row(
            str(i),
            item["name"] + affordable,
            f"${item['cost']}",
            hp_val,
            san_val,
            item["desc"],
        )

    t.add_row("0", "[dim]Leave[/]", "—", "—", "—",
              "[dim]Nothing personal, Doc.[/]")
    console.print(t)
    console.print(f"  [yellow]Your cred: ${player['cred']}[/]  "
                  f"[green]HP: {player['hp']}/{player['max_hp']}[/]  "
                  f"[magenta]Sanity: {player['sanity']}/100[/]\n")


def visit_shop(player: dict):
    clear()
    console.print(Panel(
        "[bold white]DR. BRINE'S PRESSURE MEDICINE[/]\n"
        "[dim]\"If it hurts, you're alive. Come back soon.\"[/]",
        border_style="cyan",
        expand=False,
        padding=(0, 2),
    ))
    console.print()

    while True:
        _show_stock(player)

        raw = prompt("Buy #  (0 to leave) > ")
        if raw == "0":
            console.print("[dim]You drift back out into the Abyss.[/]\n")
            break

        if not raw.isdigit() or not (1 <= int(raw) <= len(STOCK)):
            console.print("[red]Pick a number from the menu.[/]\n")
            continue

        item = STOCK[int(raw) - 1]

        if player["cred"] < item["cost"]:
            console.print(
                f"[red]You need ${item['cost']}. You have ${player['cred']}.[/]\n")
            continue

        player["cred"] -= item["cost"]

        if item["hp"]:
            healed = min(item["hp"], player["max_hp"] - player["hp"])
            player["hp"] = min(player["max_hp"], player["hp"] + item["hp"])
            console.print(f"[green]+{healed} HP[/]  ", end="")

        if item["sanity"]:
            gained = min(item["sanity"], 100 - player["sanity"])
            player["sanity"] = min(100, player["sanity"] + item["sanity"])
            console.print(f"[magenta]+{gained} sanity[/]  ", end="")

        console.print(f"[yellow]-${item['cost']} cred[/]")
        console.print(f"[dim]{item['desc']}[/]\n")
