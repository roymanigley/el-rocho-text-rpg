# 🐙 El Rocho: Neon Abyss (CLI Text RPG)

## 🎯 Overview

A dark fantasy + cyberpunk CLI RPG with absurd humor.

You play **El Rocho**, a lab-created hybrid (jellyfish + ray), surviving in the deep sea through crime, rising through gang ranks, and eventually discovering reality is a simulation.

---

## 🧱 Core Features

* Hybrid gameplay (story + stats + combat)
* 4-slot attack system
* ASCII-based character rendering (state-driven)
* Context-aware dialogue (street / insane)
* “Read El Rocho’s Mind” system (constant inner monologue)
* Sanity system affecting UI, dialogue, and visuals

---

## 📁 Project Structure

```
game/
│── main.py
│── engine.py
│── player.py
│── combat.py
│── scenes.py
│── dialog.py
│── thoughts.py
│── ascii.py
│── attacks.py
│── utils.py

assets/
└── ascii/
    └── el_rocho/
        ├── idle.txt
        ├── angry.txt
        ├── glitch.txt
```

---

## 📊 Player Model

```python
player = {
    "hp": 100,
    "max_hp": 100,
    "cred": 0,
    "toxicity": 1,
    "glow": 1,
    "sanity": 100,
    "wanted": 0,
    "attacks": [],
    "known_attacks": []
}
```

---

## ⚔️ Attack System

### Requirements

* Player can **learn many attacks**
* Player can only **equip 4 attacks at once**

### Attack Definition

```python
ATTACKS = {
    "toxic_spit": {
        "name": "Toxic Spit",
        "damage": (2, 6),
        "effect": "poison",
        "desc": "You spit something questionable."
    }
}
```

### Learn Attack Logic

```python
def learn_attack(player, new_attack):
    if len(player["attacks"]) < 4:
        player["attacks"].append(new_attack)
    else:
        print("Choose attack to replace:")
        for i, atk in enumerate(player["attacks"]):
            print(f"{i+1}. {atk}")
        choice = int(input("> ")) - 1
        player["attacks"][choice] = new_attack
```

---

## 🎨 ASCII System

### Requirements

* ASCII stored in `.txt` files
* State-based rendering (idle, angry, glitch)

### ASCII Loader

```python
import os

def load_ascii(character, state="idle"):
    path = f"assets/ascii/{character}/{state}.txt"

    if not os.path.exists(path):
        return f"[Missing ASCII: {character}/{state}]"

    with open(path, "r", encoding="utf-8") as f:
        return f.read()
```

---

### ASCII State Logic

```python
def get_rocho_state(player):
    if player["sanity"] < 30:
        return "glitch"
    elif player["hp"] < 30:
        return "angry"
    return "idle"
```

---

### Render Function

```python
def render_el_rocho(player):
    state = get_rocho_state(player)
    art = load_ascii("el_rocho", state)

    if player["sanity"] < 20:
        art = glitch_text(art)

    print(art)
```

---

### Optional Glitch Effect

```python
import random

def glitch_text(text):
    chars = list(text)
    for i in range(len(chars)):
        if random.random() < 0.05:
            chars[i] = random.choice(["#", "?", "@", "%"])
    return "".join(chars)
```

---

## 🧠 Thought System (Inner Monologue)

### Requirements

* Display at every step
* Context-aware
* Influenced by sanity

### Example

```python
import random

THOUGHTS = {
    "crime": [
        "Money first. Morals later.",
        "We do a little crime.",
        "Nobody saw anything."
    ]
}

def get_thought(player, context):
    thought = random.choice(THOUGHTS.get(context, ["..."]))

    if player["sanity"] < 30:
        thought += " ...wait... what?"

    return f"🧠 {thought}"
```

---

## 🗣️ Dialogue System

### Modes

* normal
* street (gang scenarios)
* insane (low sanity)

### Implementation

```python
def speak(text, style="normal"):
    if style == "street":
        return f"Yo... {text}, ain't no joke."
    elif style == "insane":
        return f"{text} ...haha... wait..."
    return text
```

---

## ⚔️ Combat System

```python
import random

def attack(attacker, defender, attack_data):
    dmg = random.randint(*attack_data["damage"]) + attacker["toxicity"]
    defender["hp"] -= dmg
    return dmg
```

---

## 🧪 Scene Example

```python
def scene_crime(player):
    render_el_rocho(player)

    print("\nYou approach a shady coral shop.")

    print(get_thought(player, "crime"))

    print("\nChoices:")
    print("1. Rob the place")
    print("2. Threaten the owner")
    print("3. Leave")

    choice = input("> ")

    if choice == "1":
        print(speak("We go in fast.", "street"))
        player["cred"] += 10
        player["wanted"] += 5

    elif choice == "2":
        print(speak("You better cooperate.", "street"))
        player["cred"] += 5
        player["sanity"] -= 2

    elif choice == "3":
        print("You leave.")
        player["sanity"] -= 1
```

---

## 🔁 Game Loop

```python
def game_loop(player):
    while True:
        scene_crime(player)
```

---

## 🧪 MVP Scope

Must include:

* Player system
* ASCII rendering
* Thought system
* 3 scenes
* 1 combat encounter
* 3–5 attacks
* Sanity effects

---

## ⚠️ Rules

* Keep scenes short
* Always show thought text
* Always render ASCII
* Max 4 attacks equipped
* Use flags for branching later

---

## 🚀 Future Extensions

* Gang mission system
* Boss fight (kill gang leader)
* Regime storyline
* Simulation reveal
* New Game+ loop

---

## ✅ Goal

Deliver a **playable CLI prototype** with:

* personality
* humor
* replay potential

Do NOT over-engineer. Finish MVP first.

