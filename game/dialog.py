from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def speak(text: str, style: str = "normal", speaker: str = "El Rocho"):
    if style == "street":
        formatted = f"Yo… {text} Motherfucker!"
        color = "bold yellow"
    elif style == "insane":
        formatted = f"{text} …haha… wait, what was ..."
        color = "bold magenta"
    elif style == "threat":
        formatted = f"Listen very carefully you sick fuck. {text}. Don't make me repeat myself."
        color = "bold red"
    else:
        formatted = text
        color = "white"

    console.print(
        Panel(
            Text(formatted, style=color),
            title=f"[dim]{speaker}[/]",
            border_style="dim cyan",
            expand=False,
        )
    )


def narrate(text: str):
    console.print(f"\n[dim italic]{text}[/]\n")


def think(player: dict, context: str = "idle"):
    from game.thoughts import get_thought
    thought = get_thought(player, context)
    sanity_color = "green" if player["sanity"] > 60 else "yellow" if player["sanity"] > 30 else "magenta"
    console.print(f"[{sanity_color}]🧠  {thought}[/]\n")
