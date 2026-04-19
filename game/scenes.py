from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from game.ascii import render_el_rocho
from game.player import show_stats
from game.dialog import speak, narrate, think
from game.combat import run_combat
from game.attacks import learn_attack, ATTACKS
from game.utils import clear, pause, wait_enter, prompt

console = Console()


# ── enemies ─────────────────────────────────────────────────────────────────

ENEMIES = {
    "deep_patrol": {
        "name": "Deep Patrol Officer",
        "hp": 60, "max_hp": 60,
        "attacks": [
            {"name": "Taser Lance",    "damage": (6, 11)},
            {"name": "Concussion Net", "damage": (4, 9)},
            {"name": "Regime Protocol","damage": (8, 14)},
        ],
        "cred_reward":   0,
        "wanted_reward": 20,
        "death_line":    "His badge light goes dark. The Regime will notice.",
    },
    "voltfish": {
        "name": "Voltfish — Eel Boss",
        "hp": 90, "max_hp": 90,
        "attacks": [
            {"name": "Chain Lightning", "damage": (8, 15)},
            {"name": "Surge Slam",      "damage": (6, 12)},
            {"name": "Overload",        "damage": (12, 20)},
        ],
        "cred_reward":   60,
        "wanted_reward": 30,
        "death_line":    "He convulses once. The neon in his fins dies like a blown fuse.",
    },
    "regime_commander": {
        "name": "Regime Commander SABLE",
        "hp": 85, "max_hp": 85,
        "attacks": [
            {"name": "Data Spike",     "damage": (9, 16)},
            {"name": "Null Cannon",    "damage": (7, 13)},
            {"name": "Erase Protocol", "damage": (14, 22)},
        ],
        "cred_reward":   0,
        "wanted_reward": 50,
        "death_line":    "SABLE's chassis cracks. Through the gap you can see it — pure code. No flesh. Never was.",
    },
    "debt_collector": {
        "name": "Debt Collector Krab",
        "hp": 40, "max_hp": 40,
        "attacks": [
            {"name": "Claw Swipe",  "damage": (4, 8)},
            {"name": "Shell Slam",  "damage": (6, 11)},
        ],
        "cred_reward":   20,
        "wanted_reward": 8,
        "death_line": "He drops his clipboard. Nobody's coming to collect now.",
    },
    "neon_eel": {
        "name": "Neon Eel Gang Scout",
        "hp": 55, "max_hp": 55,
        "attacks": [
            {"name": "Volt Bite",    "damage": (5, 10)},
            {"name": "Tail Whip",    "damage": (3, 7)},
            {"name": "Static Surge", "damage": (7, 13)},
        ],
        "cred_reward":   35,
        "wanted_reward": 15,
        "death_line": "The neon fades from his scales. Poetic.",
    },
    "rust_fin": {
        "name": "Rust Fin Brawler",
        "hp": 45, "max_hp": 45,
        "attacks": [
            {"name": "Barnacle Bash", "damage": (5, 9)},
            {"name": "Rusty Hook",    "damage": (4, 8)},
        ],
        "cred_reward":   15,
        "wanted_reward": 5,
        "death_line":    "He sinks slowly. His gang colours cloud the water.",
    },
    "rust_fin_enforcer": {
        "name": "Rust Fin Enforcer",
        "hp": 65, "max_hp": 65,
        "attacks": [
            {"name": "Anchor Slam",  "damage": (7, 13)},
            {"name": "Chain Whip",   "damage": (5, 10)},
            {"name": "Iron Tide",    "damage": (9, 15)},
        ],
        "cred_reward":   25,
        "wanted_reward": 10,
        "death_line":    "Built like a shipwreck. Falls like one too.",
    },
    "checkpoint_drone": {
        "name": "Regime Checkpoint Drone",
        "hp": 35, "max_hp": 35,
        "attacks": [
            {"name": "Scan Pulse",   "damage": (3, 7)},
            {"name": "Detain Beam",  "damage": (6, 10)},
        ],
        "cred_reward":   0,
        "wanted_reward": 15,
        "death_line":    "It beeps three times in a descending tone and stops moving.",
    },
    "eel_rat": {
        "name": "Slippery Pete (the Rat)",
        "hp": 30, "max_hp": 30,
        "attacks": [
            {"name": "Desperate Flail", "damage": (3, 6)},
            {"name": "Bite",            "damage": (2, 5)},
        ],
        "cred_reward":   10,
        "wanted_reward": 0,
        "death_line":    "He had it coming. He knew he had it coming.",
    },
}


# ── scene helpers ────────────────────────────────────────────────────────────

def _header(title: str):
    console.print(Rule(f"[bold cyan]{title}[/]", style="cyan"))
    console.print()


def _choices(*options: str):
    for i, opt in enumerate(options, 1):
        console.print(f"  [bold cyan]{i}.[/] {opt}")
    console.print()


def _pick(n: int) -> str:
    while True:
        c = prompt()
        if c.isdigit() and 1 <= int(c) <= n:
            return c
        console.print(f"[red]Pick 1–{n}.[/]")


# ── scenes ───────────────────────────────────────────────────────────────────

def scene_intro(player: dict):
    clear()
    render_el_rocho(player)
    pause(0.5)
    narrate(
        "Depth: 4,200 metres. The Neon Abyss — a sprawling undersea slum "
        "lit by illegal bioluminescent signage and the dreams of those who "
        "couldn't make it topside."
    )
    pause(0.8)
    narrate(
        "You are El Rocho. Lab experiment #447-R. Jellyfish nervous system. "
        "Manta ray body. Questionable moral compass. "
        "You woke up three months ago in a dumpster behind a coral chop shop "
        "and you've been improvising ever since."
    )
    pause(0.8)
    think(player, "idle")
    wait_enter()


def scene_coral_shop(player: dict):
    clear()
    _header("SCENE 1 — THE CORAL SHOP")
    render_el_rocho(player)
    show_stats(player)
    narrate("You drift past Mollusc Mike's Coral Emporium. The window is dark. The back door is not locked.")
    think(player, "crime")
    console.print()

    _choices(
        "Rob the place",
        "Threaten the owner",
        "Leave (lose nothing, gain nothing)",
    )
    choice = _pick(3)

    if choice == "1":
        speak("We go in fast. We go in quiet. We go in now.", "street")
        pause(0.6)
        narrate("You're in and out in forty seconds. Clean.")
        player["cred"]   += 15
        player["wanted"] += 8
        player["sanity"] -= 2
        console.print("[green]+15 cred  [red]+8 wanted[/]")

    elif choice == "2":
        speak("You really want to find out what I'm capable of?", "threat")
        pause(0.6)
        narrate("Mike hands over the till without making eye contact. Smart.")
        player["cred"]   += 8
        player["wanted"] += 4
        player["sanity"] -= 4
        console.print("[green]+8 cred  [red]+4 wanted[/]")

    else:
        narrate("You stare at the door for ten seconds and leave. A rare act of restraint.")
        player["sanity"] -= 1

    pause(0.5)
    wait_enter()


def scene_debt_collector(player: dict):
    clear()
    _header("SCENE 2 — THE DEBT")
    render_el_rocho(player)
    show_stats(player)
    narrate(
        "A large crab in a pinstriped shell-suit is blocking your route home. "
        "He's holding a laminated invoice. Your name is on it."
    )
    think(player, "gang")
    console.print()

    _choices(
        "Fight him",
        "Negotiate (costs 10 cred)",
        "Run",
    )
    choice = _pick(3)

    if choice == "1":
        pause(0.3)
        won = run_combat(player, dict(ENEMIES["debt_collector"]))
        if won:
            narrate("Nobody sends a collector twice. Message received.")
            player["flags"]["beat_collector"] = True
    elif choice == "2":
        if player["cred"] >= 10:
            player["cred"] -= 10
            console.print("[yellow]-10 cred[/]")
            speak("Fine. You tell your boss the debt is settled.", "normal")
            narrate("He nods, pockets the cred, and leaves without a word.")
            player["flags"]["paid_collector"] = True
        else:
            console.print("[red]You don't have 10 cred. He laughs.[/]")
            pause(0.5)
            won = run_combat(player, dict(ENEMIES["debt_collector"]))
            if won:
                player["flags"]["beat_collector"] = True
    else:
        narrate("You accelerate backwards into a crevice. He can't fit. You win on a technicality.")
        player["sanity"] -= 2

    pause(0.5)
    wait_enter()


def scene_gang_recruitment(player: dict):
    clear()
    _header("SCENE 3 — THE NEON EELS")
    render_el_rocho(player)
    show_stats(player)
    narrate(
        "Word has spread. A recruiter from the Neon Eels — the most wired gang "
        "in the Abyss — finds you at a kelp bar. She slides a glowing card across "
        "the counter."
    )
    think(player, "gang")

    console.print()
    speak("We know what you did at the coral shop. We know about the collector. "
          "We want someone like you.", "street", speaker="Recruiter")
    console.print()

    _choices(
        "Join the Neon Eels",
        "Ask what's in it for you",
        "Decline — you work alone",
    )
    choice = _pick(3)

    if choice == "1":
        narrate("She smiles with too many teeth. You're in.")
        player["cred"]   += 20
        player["flags"]["joined_eels"] = True
        learn_attack(player, "neon_sting")
        console.print("[green]+20 cred  Learned: Neon Sting[/]")

    elif choice == "2":
        speak("Territory. Protection. Information. And you get to find out "
              "what's really running this city.", "street", speaker="Recruiter")
        pause(0.6)
        speak("That last part sounds like a trap.", "normal")
        speak("It is. You'll love it.", "street", speaker="Recruiter")
        narrate("You join anyway.")
        player["cred"]   += 20
        player["flags"]["joined_eels"] = True
        learn_attack(player, "neon_sting")
        console.print("[green]+20 cred  Learned: Neon Sting[/]")

    else:
        speak("Nobody works alone down here.", "threat", speaker="Recruiter")
        narrate("She leaves. The card dissolves in the water. Ominous.")
        player["sanity"] -= 5
        player["flags"]["refused_eels"] = True

    pause(0.5)
    wait_enter()


def scene_simulation_glitch(player: dict):
    clear()
    _header("SCENE 4 — THE GLITCH")
    render_el_rocho(player)
    show_stats(player)

    if player["sanity"] > 60:
        player["sanity"] -= 15

    narrate(
        "Walking home through the Trench Quarter, a section of the wall "
        "flickers. Not the neon — the WALL. Like a texture loading late. "
        "You see numbers behind it. Coordinates. Code."
    )
    pause(0.8)
    think(player, "low_sanity" if player["sanity"] < 40 else "exploration")

    console.print()
    _choices(
        "Look closer",
        "Back away slowly",
        "Write it off as sanity issues and go home",
    )
    choice = _pick(3)

    if choice == "1":
        narrate("You press your fin against the wall. It passes through.")
        pause(0.6)
        speak("Oh. Oh no.", "insane")
        player["sanity"] -= 20
        player["flags"]["saw_glitch"] = True
        console.print("[magenta]-20 sanity[/]")
        narrate(
            "You pull your fin back. The wall resolidifies. "
            "A crab nearby is frozen mid-step. Then it resumes. "
            "It didn't notice. You noticed."
        )

    elif choice == "2":
        narrate("You back away. The wall normalises. You tell nobody.")
        player["sanity"] -= 8
        console.print("[magenta]-8 sanity[/]")

    else:
        narrate("Probably just the sanity thing. Yeah.")
        player["sanity"] -= 5
        console.print("[magenta]-5 sanity[/]")

    pause(0.5)
    wait_enter()


def scene_boss_fight(player: dict):
    clear()
    _header("SCENE 5 — THE SCOUT")
    render_el_rocho(player)
    show_stats(player)

    if player["flags"].get("joined_eels"):
        narrate(
            "Your first real assignment: eliminate a rival gang scout "
            "who's been poaching Neon Eel territory. "
            "He finds you before you find him."
        )
    else:
        narrate(
            "Someone's been following you. You noticed three blocks ago. "
            "He's a Neon Eel scout — maybe sent because you refused. "
            "He drops the pretence."
        )

    think(player, "combat")
    pause(0.5)

    won = run_combat(player, dict(ENEMIES["neon_eel"]))

    if won:
        pause(0.4)
        if player["flags"].get("joined_eels"):
            speak("Clean work. Boss will hear about this.", "street")
        else:
            narrate(
                "No one comes. No one checks on him. "
                "Down here that's just Tuesday."
            )
        learn_attack(player, "death_roll")
        console.print("[green]Learned: Death Roll[/]")

    wait_enter()


# ── arc 2: gang missions ─────────────────────────────────────────────────────

def scene_gang_shakedown(player: dict):
    clear()
    _header("GANG MISSION 1 — PROTECTION ROUNDS")
    render_el_rocho(player)
    show_stats(player)

    if player["flags"].get("joined_eels"):
        narrate(
            "Voltfish's lieutenant — a twitchy moray named Flick — hands you a list "
            "of three businesses that owe the Eels their monthly protection fee. "
            "None of them have paid. Your job: make sure they understand the arrangement."
        )
        speak("Don't kill anybody. Voltfish hates paperwork.", "street", speaker="Flick")
    else:
        narrate(
            "Word of your skills has travelled. A nameless Eel middleman "
            "slides a list across the table: three delinquent payers. "
            "Freelance rate. Cash up front, half."
        )

    think(player, "crime")
    console.print()

    businesses = [
        ("Murk's Kelp Noodle Bar",       "a tired-looking anglerfish who sighs before you say a word"),
        ("The Sunken Pawn Exchange",      "a sea cucumber who tries to pay you in store credit"),
        ("Dr. Brine's Pressure Medicine", "a pufferfish who inflates threateningly, then deflates"),
    ]

    total_cred   = 0
    sanity_cost  = 0
    wanted_gain  = 0

    for name, desc in businesses:
        console.print(f"\n[bold cyan]Next stop:[/] {name}")
        narrate(f"The owner is {desc}.")
        console.print()

        _choices(
            "Polite reminder — explain the value of the arrangement",
            "Veiled threat — describe what happens to people who don't pay",
            "Wreck something small to make the point",
        )
        c = _pick(3)
        pause(0.4)

        if c == "1":
            speak("I'm here about the monthly. Everybody pays. It's not personal.", "normal")
            narrate("They pay. Slowly. While maintaining eye contact.")
            total_cred  += 8
            wanted_gain += 1
        elif c == "2":
            speak("You know what happened to the last guy who didn't pay? "
                  "Nobody does. That's kind of the point.", "threat")
            narrate("They pay faster.")
            total_cred  += 12
            sanity_cost += 2
            wanted_gain += 3
        else:
            narrate("You overturn exactly one shelf. It takes two seconds. It works immediately.")
            total_cred  += 15
            sanity_cost += 4
            wanted_gain += 6

    player["cred"]   += total_cred
    player["wanted"] += wanted_gain
    player["sanity"] -= sanity_cost
    console.print(f"\n[green]+{total_cred} cred[/]  [red]+{wanted_gain} wanted[/]  [magenta]-{sanity_cost} sanity[/]")

    pause(0.5)
    narrate("Flick counts the take and nods once. That's the closest he gets to a compliment.")
    player["flags"]["done_shakedown"] = True
    learn_attack(player, "ink_bomb")
    console.print("[green]Learned: Ink Bomb — Flick's parting gift.[/]")
    wait_enter()


def scene_gang_territory(player: dict):
    clear()
    _header("GANG MISSION 2 — BORDER DISPUTE")
    render_el_rocho(player)
    show_stats(player)

    if player["flags"].get("joined_eels"):
        narrate(
            "The Rust Fins have been tagging the east wall of the Eel Quarter. "
            "Not just tags — coordinates. They're mapping Eel territory "
            "and they're not being subtle about it."
        )
        speak("Go find their crew and explain the concept of boundaries.", "street", speaker="Flick")
    else:
        narrate(
            "The Eels are offering a bounty: clear a Rust Fin scouting crew "
            "from their eastern border. They don't care how. They never do."
        )

    think(player, "gang")
    console.print()

    narrate(
        "You find three Rust Fins at the wall. Two are tagging. "
        "One is drawing what looks like a very detailed map."
    )
    console.print()
    _choices(
        "Attack immediately — no speeches",
        "Give them a chance to walk away first",
        "Grab the map before doing anything else",
    )
    c = _pick(3)

    if c == "1":
        speak("End of tour.", "street")
        pause(0.3)
    elif c == "2":
        speak("You're on the wrong side of a line you can't see. "
              "I'd move before it becomes visible.", "threat")
        narrate("Two of them run. One stays to fight. Brave or stupid — outcomes converge.")
        pause(0.3)
        player["flags"]["rust_fin_warned"] = True
    else:
        narrate("You snatch the map mid-draw. It's extremely detailed. "
                "Suspiciously detailed. You pocket it.")
        player["flags"]["has_rust_map"] = True
        pause(0.3)

    won = run_combat(player, dict(ENEMIES["rust_fin"]))

    if won:
        pause(0.4)
        narrate("The wall stays tagged. But the taggers are gone.")
        if player["flags"].get("has_rust_map"):
            speak("This isn't a territory map. This is a blueprint.", "insane")
            narrate("You don't know what it's a blueprint of yet. You keep it.")
            player["flags"]["has_blueprint"] = True

        if player["flags"].get("joined_eels"):
            speak("Area clear.", "street")
        player["cred"]   += 20
        player["wanted"] += 8
        console.print("[green]+20 cred  [red]+8 wanted[/]")

        pause(0.6)
        narrate(
            "On the way back, a second Rust Fin shows up. "
            "Bigger. Angrier. Wearing an actual anchor as a hat."
        )
        pause(0.4)
        think(player, "combat")
        won2 = run_combat(player, dict(ENEMIES["rust_fin_enforcer"]))
        if won2:
            player["cred"]   += 25
            player["wanted"] += 10
            console.print("[green]+25 cred  [red]+10 wanted[/]")
            narrate("The anchor hat rolls away into the dark. You leave it.")

    player["flags"]["done_territory"] = True
    wait_enter()


def scene_gang_rat(player: dict):
    clear()
    _header("GANG MISSION 3 — FIND THE RAT")
    render_el_rocho(player)
    show_stats(player)

    narrate(
        "Someone has been feeding Regime patrols the Eels' route schedules. "
        "Three couriers intercepted in two weeks. Voltfish is not calm about this."
    )
    if player["flags"].get("joined_eels"):
        speak("Find who's talking. Bring me proof. Handle it.", "street", speaker="Voltfish")
    else:
        narrate("The Eels are paying triple rate for this one. Anonymous tip led here.")

    think(player, "exploration")
    console.print()

    _choices(
        "Ask around the kelp bar — someone always knows something",
        "Tail Flick — he acts nervous and you've noticed",
        "Check the intercepted routes for a pattern",
    )
    c = _pick(3)

    pause(0.6)

    if c == "1":
        narrate(
            "Three drinks in, an old hagfish leans over. "
            "'You're looking for Pete. Everyone knows it's Pete. "
            "Pete doesn't know everyone knows.'"
        )
        player["sanity"] -= 2
    elif c == "2":
        narrate(
            "Flick leads you on a forty-minute tour of the Abyss "
            "before ducking into a building. You follow. "
            "Flick is buying kelp noodles. He's just anxious by nature."
        )
        narrate("On the way out you bump into Pete, who drops a Regime-issued encrypted pebble.")
        player["sanity"] -= 3
    else:
        narrate(
            "All three intercepted routes pass through Grid 7 at the same time slot. "
            "Only one Eel member runs Grid 7 on Tuesdays."
        )
        speak("Slippery Pete. It's always the one with 'slippery' in the name.", "normal")
        player["cred"] += 5
        console.print("[green]+5 cred  (deduction bonus)[/]")

    pause(0.6)
    narrate(
        "You find Pete at his usual corner. He sees your expression and "
        "immediately tries to explain himself."
    )
    pause(0.4)
    speak(
        "Look, they had my nephew. A sea monkey, very small, "
        "completely harmless, they said they'd — okay yeah I was paid. "
        "I was paid very well actually.",
        "normal", speaker="Slippery Pete",
    )
    console.print()

    _choices(
        "Handle it — Pete started this, Pete ends this",
        "Give him a chance to make it right (lose 20 cred to cover his debts)",
        "Let him go — he's not worth it — and report back as 'unresolved'",
    )
    c2 = _pick(3)

    if c2 == "1":
        pause(0.3)
        think(player, "combat")
        won = run_combat(player, dict(ENEMIES["eel_rat"]))
        if won:
            player["cred"]   += 30
            player["sanity"] -= 8
            player["flags"]["silenced_rat"] = True
            console.print("[green]+30 cred[/]  [magenta]-8 sanity[/]")
            narrate("Voltfish pays the bounty without a word. You don't feel great about it.")
    elif c2 == "2":
        if player["cred"] >= 20:
            player["cred"] -= 20
            console.print("[yellow]-20 cred[/]")
            speak("You owe me. You owe me forever. Disappear.", "threat")
            narrate("Pete disappears. You report: 'resolved'. It is, technically.")
            player["flags"]["spared_rat"] = True
        else:
            console.print("[red]You don't have 20 cred. Pete laughs, which is a mistake.[/]")
            pause(0.3)
            won = run_combat(player, dict(ENEMIES["eel_rat"]))
            if won:
                player["flags"]["silenced_rat"] = True
    else:
        narrate("You tell Voltfish the trail went cold. He doesn't believe you. "
                "He notes it. You feel that.")
        player["sanity"] -= 5
        player["flags"]["protected_rat"] = True
        console.print("[magenta]-5 sanity[/]")

    player["flags"]["done_rat"] = True
    wait_enter()


def scene_gang_smuggling(player: dict):
    clear()
    _header("GANG MISSION 4 — CHECKPOINT RUN")
    render_el_rocho(player)
    show_stats(player)

    narrate(
        "The Regime installed a new checkpoint at the Trench Quarter's north gate "
        "three days ago. The Eels have a shipment that needs to be on the other side "
        "of it by midnight. That shipment is now your problem."
    )
    if player["flags"].get("joined_eels"):
        speak("Don't open the crate. Don't ask what's in the crate. "
              "Get the crate through the checkpoint.", "street", speaker="Flick")
        speak("Is it the null—", "normal")
        speak("DON'T. Ask.", "street", speaker="Flick")
    else:
        narrate("You weren't told what's in the crate. You didn't ask. Deniability.")

    think(player, "crime")
    console.print()

    narrate(
        "You reach the checkpoint. One drone hovering. One officer on foot. "
        "A sign reads: ALL CARGO SUBJECT TO SCAN."
    )
    console.print()
    _choices(
        "Bribe the officer (costs 25 cred)",
        "Create a distraction — knock over a nearby market stall",
        "Disguise the crate as a medical delivery and bluff through",
        "Fight your way through",
    )
    c = _pick(4)
    pause(0.5)

    if c == "1":
        if player["cred"] >= 25:
            player["cred"] -= 25
            console.print("[yellow]-25 cred[/]")
            speak("Routine inspection. Nothing to declare.", "normal")
            narrate("The officer pockets the cred without looking at it. "
                    "The drone scans you, beeps neutrally, and rotates away.")
            narrate("Clean passage. Almost boring.")
            player["flags"]["smuggle_clean"] = True
        else:
            console.print("[red]You're 25 cred short. The officer stares at you.[/]")
            pause(0.4)
            think(player, "combat")
            won = run_combat(player, dict(ENEMIES["checkpoint_drone"]))
            if won:
                player["wanted"] += 15
                player["flags"]["smuggle_fought"] = True

    elif c == "2":
        narrate(
            "You 'accidentally' back into the noodle cart behind you. "
            "Kelp everywhere. The officer turns. The drone turns. "
            "You walk through the checkpoint with the crate under one fin."
        )
        player["sanity"] -= 2
        player["flags"]["smuggle_clean"] = True
        narrate("The noodle vendor yells at you for two blocks. Worth it.")

    elif c == "3":
        speak(
            "Priority medical transfer — pressurised specimen, "
            "Doctor Brine's Pressure Medicine, authorisation code… "
            "niner-niner-blue-coral.",
            "normal",
        )
        pause(0.6)
        narrate("You made up that code right now. You delivered it with absolute confidence.")
        pause(0.4)

        import random
        if random.random() < 0.55:
            narrate("The officer checks something on a clipboard. Nods. Waves you through.")
            player["flags"]["smuggle_clean"] = True
            player["cred"] += 5
            console.print("[green]+5 cred  (audacity bonus)[/]")
        else:
            narrate("The officer squints. 'There is no niner-niner-blue-coral.' The drone powers up.")
            pause(0.4)
            think(player, "combat")
            won = run_combat(player, dict(ENEMIES["checkpoint_drone"]))
            if won:
                player["wanted"] += 15
                player["flags"]["smuggle_fought"] = True

    else:
        think(player, "combat")
        won1 = run_combat(player, dict(ENEMIES["checkpoint_drone"]))
        if won1:
            won2 = run_combat(player, dict(ENEMIES["deep_patrol"]))
            if won2:
                player["wanted"] += 25
                player["flags"]["smuggle_fought"] = True
                console.print("[red]+25 wanted — the Regime really noticed this one[/]")

    if player["flags"].get("smuggle_clean") or player["flags"].get("smuggle_fought"):
        pause(0.5)
        narrate("The crate reaches its destination. Flick is waiting.")
        speak("You're not as useless as you look.", "street", speaker="Flick")
        player["cred"] += 35
        console.print("[green]+35 cred[/]")
        if player["flags"].get("has_blueprint"):
            narrate(
                "On the way back you unfold the Rust Fin blueprint again. "
                "Now you recognise the layout. It's the checkpoint you just walked through. "
                "Someone gave the Rust Fins the Regime's own floor plans."
            )
            player["flags"]["blueprint_revealed"] = True

    player["flags"]["done_smuggling"] = True
    wait_enter()


# ── arc 3: the package ───────────────────────────────────────────────────────

def scene_courier_job(player: dict):
    clear()
    _header("SCENE 6 — THE PACKAGE")
    render_el_rocho(player)
    show_stats(player)

    if player["flags"].get("joined_eels"):
        narrate(
            "Voltfish — Eel Boss, never seen in person, always described in fear — "
            "sends a message through three intermediaries: deliver a sealed container "
            "to a drop point in the Trench Quarter. No questions. Don't open it."
        )
        speak("Simple job. Don't overcomplicate it.", "street", speaker="Voltfish (via proxy)")
    else:
        narrate(
            "A broker you've never met slides a job offer under your door. "
            "Sealed container. Drop point in Trench Quarter. Generous pay. "
            "No questions. Don't open it."
        )

    think(player, "crime")
    console.print()

    _choices(
        "Take the job, don't open the container",
        "Take the job and open the container anyway",
        "Refuse — this feels wrong",
    )
    choice = _pick(3)

    if choice == "1":
        narrate(
            "You carry the container three blocks before a Deep Patrol officer "
            "steps out of a shadow and levels a lance at your face."
        )
        pause(0.7)
        speak("Hand over the null nodes. Last warning.", "threat", speaker="Deep Patrol Officer")
        pause(0.5)
        speak("The what?", "normal")
        think(player, "combat")
        pause(0.3)
        won = run_combat(player, dict(ENEMIES["deep_patrol"]))
        if won:
            narrate(
                "You stand over the unconscious officer. The container hums in your hands. "
                "Null nodes. You don't know what that means yet. But the Regime does."
            )
            player["flags"]["has_nodes"] = True
            player["flags"]["container_closed"] = True

    elif choice == "2":
        narrate("The seal breaks with a sound like a system error.")
        pause(0.6)
        speak("Oh.", "insane")
        pause(0.4)
        narrate(
            "Inside: seven crystalline shards, each one showing a different version "
            "of this exact corridor. In one of them you aren't here. "
            "In another, nothing is."
        )
        player["sanity"] -= 15
        player["flags"]["has_nodes"] = True
        player["flags"]["opened_container"] = True
        console.print("[magenta]-15 sanity[/]")
        pause(0.8)
        narrate("A Deep Patrol officer rounds the corner, sees the open container, and panics.")
        think(player, "combat")
        won = run_combat(player, dict(ENEMIES["deep_patrol"]))
        if won:
            learn_attack(player, "null_spike")
            console.print("[bold magenta]Learned: Null Spike — the nodes have changed you.[/]")

    else:
        narrate("You slide the job offer back under the door. Five minutes later it dissolves.")
        player["sanity"] -= 3
        player["flags"]["refused_package"] = True
        console.print("[dim]You have nothing. But you also don't have whatever that was.[/]")

    pause(0.5)
    wait_enter()


def scene_regime_encounter(player: dict):
    clear()
    _header("SCENE 7 — THE REGIME")
    render_el_rocho(player)
    show_stats(player)

    if player["flags"].get("refused_package"):
        narrate(
            "Even though you refused the job, word travels. "
            "Two Deep Patrol officers find you at the kelp bar. "
            "They slide in beside you without being invited."
        )
    else:
        narrate(
            "They were waiting at your address. Two officers flanking "
            "a speaker fish — a pale, dead-eyed thing with a transmitter "
            "grafted into its jaw. A voice crackles through it."
        )

    pause(0.6)
    speak(
        "You've been involved with property belonging to the Regime Surface Authority. "
        "This doesn't have to be an incident. We are prepared to make it worth your while.",
        "threat", speaker="Commander SABLE (via speaker fish)",
    )
    console.print()
    think(player, "exploration")
    console.print()

    if player["flags"].get("has_nodes"):
        _choices(
            "Hand over the null nodes — clear your wanted level (+30 cred bonus)",
            "Negotiate — you want information about what the nodes actually are",
            "Tell the Regime exactly where they can go",
        )
        choice = _pick(3)

        if choice == "1":
            narrate("You place the container on the table. The speaker fish swallows it whole.")
            player["wanted"] = max(0, player["wanted"] - 30)
            player["cred"] += 30
            player["flags"]["gave_nodes_to_regime"] = True
            player["flags"]["has_nodes"] = False
            console.print("[green]+30 cred  [cyan]wanted cleared[/]")
            speak("Pleasure doing business.", "normal", speaker="Commander SABLE")
            narrate("The officers leave. The speaker fish blinks once. Then it too leaves.")

        elif choice == "2":
            speak(
                "The nodes are corrupted simulation anchors. They destabilise local render. "
                "In the wrong hands they could — it doesn't matter. "
                "Give them to us.",
                "threat", speaker="Commander SABLE",
            )
            pause(0.6)
            speak("Simulation anchors.", "insane")
            player["sanity"] -= 10
            player["flags"]["knows_truth"] = True
            console.print("[magenta]-10 sanity  [cyan]flag: knows_truth[/]")
            pause(0.6)
            narrate("You keep the nodes. The speaker fish leaves without another word. That's worse.")

        else:
            speak("Noted.", "threat", speaker="Commander SABLE")
            narrate("The speaker fish explodes. You fight your way out.")
            pause(0.3)
            won = run_combat(player, dict(ENEMIES["deep_patrol"]))
            if won:
                player["flags"]["hostile_to_regime"] = True
                console.print("[red]The Regime will remember this.[/]")
    else:
        narrate(
            "You have nothing to give them. They don't believe you. "
            "The speaker fish bites you."
        )
        pause(0.3)
        won = run_combat(player, dict(ENEMIES["deep_patrol"]))
        if won:
            player["flags"]["hostile_to_regime"] = True

    pause(0.5)
    wait_enter()


def scene_the_choice(player: dict):
    clear()
    _header("SCENE 8 — THE CHOICE")
    render_el_rocho(player)
    show_stats(player)

    narrate(
        "It all converges here. Voltfish wants a meeting. "
        "The Regime is circling. You're standing in the Trench Quarter "
        "at the exact coordinates you saw through the wall."
    )
    pause(0.8)
    think(player, "low_sanity" if player["sanity"] < 40 else "gang")

    if player["flags"].get("knows_truth"):
        narrate(
            "You know what the null nodes are now. Simulation anchors. "
            "This place — the Abyss, the ocean, everything — "
            "is held together by them. Remove enough and reality stops rendering."
        )
        pause(0.6)
        speak("So the question is: whose reality?", "insane")
        pause(0.5)

    console.print()

    if player["flags"].get("has_nodes"):
        _choices(
            "Bring the nodes to Voltfish — honour the original job",
            "Bring the nodes to Commander SABLE — take the Regime's deal",
            "Use the nodes yourself — right here, right now",
        )
        choice = _pick(3)

        if choice == "1":
            narrate("You head to Voltfish's territory. He's been expecting you.")
            player["flags"]["give_nodes_to_voltfish"] = True
        elif choice == "2":
            narrate("You contact SABLE's frequency. She sounds unsurprised.")
            player["flags"]["give_nodes_to_regime"] = True
        else:
            narrate(
                "You hold all seven shards at once. "
                "The Trench Quarter goes quiet. "
                "Then it goes wrong."
            )
            pause(0.8)
            player["sanity"] -= 25
            player["flags"]["used_nodes"] = True
            if "null_spike" not in player["known_attacks"]:
                learn_attack(player, "null_spike")
                console.print("[bold magenta]Null Spike unlocked.[/]")
            console.print("[magenta]-25 sanity[/]")
            narrate(
                "The walls tear. You see the stitching behind everything. "
                "You see your own source code. Lab #447-R. "
                "Created with a purpose. You don't like the purpose."
            )
    else:
        narrate(
            "You have no nodes to play. You just have yourself, "
            "your attacks, and a growing sense that the final confrontation "
            "is about twenty metres away."
        )
        _choices(
            "Go find Voltfish",
            "Go find Commander SABLE",
        )
        choice = _pick(2)
        if choice == "1":
            player["flags"]["give_nodes_to_voltfish"] = True
        else:
            player["flags"]["give_nodes_to_regime"] = True

    pause(0.5)
    wait_enter()


def scene_final_boss(player: dict):
    clear()
    _header("SCENE 9 — ENDGAME")
    render_el_rocho(player)
    show_stats(player)

    fight_regime = player["flags"].get("give_nodes_to_regime") or player["flags"].get("gave_nodes_to_regime")
    used_nodes   = player["flags"].get("used_nodes")

    if fight_regime:
        narrate(
            "SABLE accepts the nodes — then orders your elimination anyway. "
            "Of course. You were a loose end the moment you touched them."
        )
        pause(0.6)
        speak("You didn't actually think this would end cleanly.", "threat", speaker="Commander SABLE")
        pause(0.4)
        speak("I thought maybe.", "insane")
        think(player, "combat")
        pause(0.3)
        won = run_combat(player, dict(ENEMIES["regime_commander"]))
        enemy_name = "SABLE"
    elif used_nodes:
        narrate(
            "Voltfish finds you in the middle of the reality tear. "
            "He's furious. He's also glitching — you can see his polygon count "
            "fluctuating."
        )
        pause(0.6)
        speak("You used MY nodes. You broke MY city.", "threat", speaker="Voltfish")
        pause(0.4)
        speak("Your city was already broken. I just made it honest.", "insane")
        think(player, "combat")
        pause(0.3)
        won = run_combat(player, dict(ENEMIES["voltfish"]))
        enemy_name = "Voltfish"
    else:
        narrate(
            "Voltfish takes the container. Opens it. Counts the shards. "
            "Then he looks at you with something worse than anger."
        )
        pause(0.6)
        speak(
            "You've seen too much. You know what these are. "
            "I can't have that floating around.",
            "street", speaker="Voltfish",
        )
        pause(0.4)
        speak("You could just trust me.", "street")
        speak("Nobody trusts anyone down here. You know that.", "street", speaker="Voltfish")
        think(player, "combat")
        pause(0.3)
        won = run_combat(player, dict(ENEMIES["voltfish"]))
        enemy_name = "Voltfish"

    if won:
        player["flags"]["beat_final_boss"] = True
        player["flags"]["final_boss_name"] = enemy_name
        pause(0.5)
        narrate(f"{enemy_name} goes down. The Abyss holds its breath.")

    wait_enter()


def scene_simulation_reveal(player: dict):
    clear()
    _header("SCENE 10 — THE SEAM")
    render_el_rocho(player)
    show_stats(player)

    beat = player["flags"].get("beat_final_boss")
    used = player["flags"].get("used_nodes")
    knows = player["flags"].get("knows_truth") or used

    pause(0.5)

    if beat:
        narrate(
            "In the silence after the fight, all the neon in the Trench Quarter "
            "cuts out simultaneously. Not a power failure. They just… stop "
            "being rendered."
        )
    else:
        narrate(
            "You're still standing. That's more than most. "
            "The Trench Quarter flickers around you."
        )

    pause(0.8)

    if used or player["sanity"] < 25:
        narrate(
            "The seam you saw weeks ago is here again. Wider. "
            "You can read the numbers now. Not coordinates — timestamps. "
            "This entire ocean has been running for 11,247 simulation cycles. "
            "You are cycle 447. The R is for Reboot."
        )
        pause(0.9)
        speak("I'm not experiment four-four-seven.", "insane")
        speak("I'm the four-hundred-and-forty-seventh attempt.", "insane")
        pause(0.8)
        narrate(
            "A message surfaces in the water itself, rendered in plain white text "
            "against the dark:"
        )
        console.print()
        console.print(
            Panel(
                "[bold white]EXPERIMENT LOG 447-R\n\n"
                "Subject demonstrates anomalous pattern recognition.\n"
                "Subject has identified simulation boundary.\n"
                "Subject is asking the correct questions.\n\n"
                "[cyan]INITIALISING: NEW CYCLE[/]\n"
                "[dim]— Lab Systems, Surface Authority[/][/]",
                border_style="white",
                expand=False,
                padding=(1, 4),
            )
        )
    elif knows:
        narrate(
            "You know the word now. Simulation. But knowing it and believing it "
            "are different animals. You stand in the dark and try to decide "
            "which one you are."
        )
        pause(0.7)
        speak("If it's a simulation… who's watching?", "normal")
        pause(0.5)
        narrate("Nobody answers. Something pings in the distance. It sounds like a loading bar.")
    else:
        narrate(
            "You don't know what any of this means. That's probably fine. "
            "The Abyss has always felt like something just out of focus. "
            "Maybe that's just the Abyss."
        )
        pause(0.6)
        think(player, "idle")

    pause(0.8)
    wait_enter()
