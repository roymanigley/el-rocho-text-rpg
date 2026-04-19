import os
import random
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

STATE_COLORS = {
    "idle":   "cyan",
    "angry":  "red",
    "glitch": "magenta",
}


def load_ascii(character: str, state: str = "idle") -> str:
    path = os.path.join("assets", "ascii", character, f"{state}.txt")
    if not os.path.exists(path):
        return f"[Missing ASCII: {character}/{state}]"
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def glitch_text(text: str) -> str:
    glitch_chars = ["#", "?", "@", "%", "!", "~", "&"]
    chars = list(text)
    for i in range(len(chars)):
        if chars[i] not in (" ", "\n") and random.random() < 0.08:
            chars[i] = random.choice(glitch_chars)
    return "".join(chars)


def get_rocho_state(player: dict) -> str:
    if player["sanity"] < 30:
        return "glitch"
    elif player["hp"] < 30:
        return "angry"
    return "idle"


def render_el_rocho(player: dict):
    state = get_rocho_state(player)
    art = load_ascii("el_rocho", state)

    if player["sanity"] < 20:
        art = glitch_text(art)

    color = STATE_COLORS[state]
    subtitle = {
        "idle":   "[dim]~ just vibing in the abyss ~[/]",
        "angry":  "[bold red]~ do NOT test me right now ~[/]",
        "glitch": "[magenta]~ r3@l1ty.exe has stopped working ~[/]",
    }[state]

    console.print(
        Panel(
            Text(art, style=f"bold {color}"),
            title="[bold white]EL ROCHO[/]",
            subtitle=subtitle,
            border_style=color,
            expand=False,
        )
    )
