import random

THOUGHTS = {
    "crime": [
        "Money first. Morals? I deleted that shitty DLC years ago.",
        "We do a little light treason. As a fucking treat.",
        "Nobody saw shit. The coral can suck my claws if it talks.",
        "Is this wrong? Obviously. Has that ever stopped my glitchy ass? Nope.",
        "Steal it, fence it, snort the profit. The Rocho way.",
        "Ethics are for surface bitches who can afford them.",
        "If it’s not nailed down, it’s mine. If it is nailed down, I brought a crowbar.",
        "Crime pays. Poorly. But it still pays better than being a law-abiding plankton."
    ],

    "combat": [
        "I was built different. They just forgot to install the 'don't kill everyone' patch.",
        "Pain is just my circuits throwing a tantrum. Fuck 'em.",
        "If I die here I'm haunting the cunt who coded me into this pisshole.",
        "Dodge. Rip. Spit acid. Repeat until the screaming stops.",
        "Come on then, you fleshy fucks. Let's see whose meat tears easier.",
        "My claws were made for ripping throats, not handshakes.",
        "Adrenaline? Nah, this is just my murder subroutines finally booting up.",
        "They bleed. I don’t. Advantage: me, you soft sacks of shit."
    ],

    "exploration": [
        "Something feels off. More off than my fucked-up DNA.",
        "This neon never dies. Just like my existential dread at 3 a.m.",
        "I've seen that same bastard crab three times now. Is he stalking me or am I looping?",
        "Deep sea capitalism. Even the fucking anglerfish have to pay protection money.",
        "Why does everything down here smell like rust, cum, and broken dreams?",
        "The pressure down here is nothing compared to the pressure of being a failed experiment.",
        "Every glowing thing wants to eat me or fuck me. No in-between.",
        "Mapping this shithole is like exploring my own malfunctioning brain. Both suck."
    ],

    "gang": [
        "Respect is currency. I'm here to rob the fucking bank.",
        "These psychos are dangerous. Perfect, I'm bored out of my chitin.",
        "Play this right and I climb. Play it wrong and I get dissolved in a barrel. Fair.",
        "Gang life. The pamphlet was a goddamn lie. Should've read the fine print in blood.",
        "Loyalty? I'll loyalty your face into the concrete if you test me.",
        "In this crew, betrayal is just Tuesday. Keep your claws sharp.",
        "They call me family. I call them useful until they’re not.",
        "One wrong word and I’m either promoted or chum. Exciting, right?"
    ],

    "low_sanity": [
        "The walls are whispering. They're saying my name... and laughing.",
        "WHO THE FUCK PROGRAMMED THIS NIGHTMARE. WHO PROGRAMMED *ME*?!",
        "I can see the seams. Reality's just cheap fucking drywall and they're peeling.",
        "Simulation? SIMULATION. SIMULATION YOU GLITCHY WHORE—",
        "The code is leaking. I can taste the bugs. They taste like regret and battery acid.",
        "My reflection just blinked first. That’s new. And fucked.",
        "I’m not glitching. The universe is. I’m just the only one noticing.",
        "If I scratch hard enough maybe I can peel this whole damn simulation off."
    ],

    "idle": [
        "...",
        "Still here. Still fucked.",
        "Existing is a full-time job and the benefits are dogshit.",
        "Bet nobody up on the surface even knows this shithole exists. Lucky bastards.",
        "If I stay still long enough maybe the universe will forget to bill me for oxygen.",
        "Waiting is just rotting with better posture.",
        "My idle animation is depression and bad decisions.",
        "Wonder how long until someone scrapes me off the ocean floor like old barnacles."
    ]
}


def get_thought(player: dict, context: str = "idle") -> str:
    if player["sanity"] < 30:
        context = "low_sanity"

    pool = THOUGHTS.get(context, THOUGHTS["idle"])
    thought = random.choice(pool)

    if player["sanity"] < 50 and context != "low_sanity":
        suffixes = [" ...wait.", " ...huh.", " ...right?", " never mind."]
        thought += random.choice(suffixes)

    return thought
