import os
import time
from rich.console import Console

console = Console()


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def pause(seconds=1.2):
    time.sleep(seconds)


def prompt(text="> ") -> str:
    return console.input(f"[bold cyan]{text}[/]").strip()


def wait_enter():
    console.input("[dim]  [ press enter ][/]")
