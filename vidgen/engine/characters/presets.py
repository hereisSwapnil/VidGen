from dataclasses import dataclass

_STYLES = (
    "skier",
    "guest",
    "fur",
    "gunner",
    "mayor",
    "owner",
    "waiter",
    "baker",
    "driver",
    "flat",
    "bowler",
    "brim",
    "scarf",
    "curl",
    "knit",
    "swept",
    "plain",
    "santa",
)
_WARDROBES = (
    "",
    "cardigan",
    "hoodie",
    "tech",
    "uniform",
    "coat",
    "apron",
    "jacket",
    "sport",
)
_EXPRESSIONS = ("neutral", "smile", "surprised", "squint", "determined", "blink", "sad")


@dataclass(frozen=True)
class CharacterSpec:
    name: str
    style: str = "plain"
    skin: str = "#fff5f0"
    body: str = "#287d99"
    clothes: str = "#fff0ca"
    hair: str = "#301c30"
    hat: str = "#246776"
    cheek: str = "#ff8d8b"
    eyes: str = "#251533"
    mouth: str = "#271425"
    ratio: float = 1.05
    band: tuple = (1.01, 1.09)
    expression: str = "smile"

    accessory: str = ""
    wardrobe: str = ""

    def __post_init__(self):
        if self.wardrobe not in _WARDROBES:
            raise ValueError(f"Unknown wardrobe {self.wardrobe}")
        if self.style not in _STYLES or self.expression not in _EXPRESSIONS:
            raise ValueError(f"{self.name}: unknown style or expression")
        if self.ratio <= 0 or not 0 < self.band[0] < self.band[1]:
            raise ValueError(
                "Expected a positive head ratio and a low/high target band"
            )


dew = CharacterSpec(
    "Dew", "curl", "#fffaff", "#207a98", "#ff993f", ratio=1.08, band=(1.04, 1.12)
)
pip = CharacterSpec(
    "Pip",
    "knit",
    "#ffdbad",
    "#b94634",
    "#fff2cf",
    hat="#34898b",
    ratio=1.07,
    band=(1.03, 1.11),
)
ren = CharacterSpec(
    "Ren",
    "swept",
    "#ffd1a4",
    "#344d79",
    "#ffbd4f",
    hair="#301b2a",
    ratio=1.06,
    band=(1.02, 1.10),
)
santa = CharacterSpec(
    "Santa Claus",
    "santa",
    skin="#ffb482",
    body="#ca1536",
    clothes="#fff4dc",
    hair="#fffaf1",
    hat="#db1634",
    cheek="#ef635d",
    ratio=1.07,
    band=(1.03, 1.11),
)

skier, guest, fur, gunner, mayor, owner, waiter, baker, driver, flat, bowler, brim = [
    CharacterSpec(name, name, expression="neutral") for name in _STYLES[:12]
]

# Core explainer cast
explainer_narrator_male = CharacterSpec(
    "Male explainer narrator",
    "swept",
    "#bc7953",
    "#17395c",
    "#f6be47",
    "#281b22",
    wardrobe="uniform",
)
explainer_narrator_female = CharacterSpec(
    "Female explainer narrator",
    "curl",
    "#884733",
    "#126960",
    "#ffd17e",
    "#211722",
    wardrobe="jacket",
)
scientist = CharacterSpec(
    "Scientist",
    "curl",
    "#d29467",
    "#eef8ff",
    "#168889",
    "#594339",
    expression="neutral",
    accessory="scientist",
    wardrobe="coat",
)
engineer = CharacterSpec(
    "Engineer",
    "knit",
    "#925035",
    "#e68123",
    "#ffce48",
    hat="#f8af26",
    expression="determined",
    accessory="engineer",
    wardrobe="sport",
)
doctor = CharacterSpec(
    "Doctor",
    "plain",
    "#ffbc8d",
    "#f4fbff",
    "#158a95",
    "#512d2a",
    accessory="doctor",
    wardrobe="coat",
)
pilot = CharacterSpec(
    "Pilot",
    "swept",
    "#995a40",
    "#172944",
    "#f5bf4f",
    "#211622",
    expression="determined",
    accessory="pilot",
    wardrobe="uniform",
)
passenger = CharacterSpec(
    "Passenger",
    "knit",
    "#ffcb97",
    "#88476d",
    "#ffc79f",
    hat="#684786",
    wardrobe="hoodie",
)
shopper = CharacterSpec(
    "Shopper", "curl", "#c07d54", "#d15438", "#ffdf9c", "#462027", wardrobe="cardigan"
)
store_employee = CharacterSpec(
    "Store employee",
    "plain",
    "#703f32",
    "#197865",
    "#fbd455",
    "#211829",
    accessory="badge",
    wardrobe="apron",
)
office_worker = CharacterSpec(
    "Office worker",
    "swept",
    "#e2a678",
    "#445180",
    "#abcaef",
    "#633a29",
    expression="neutral",
    wardrobe="uniform",
)
student = CharacterSpec(
    "Student",
    "knit",
    "#b26948",
    "#375da0",
    "#75b7e3",
    hat="#da554b",
    accessory="student",
    wardrobe="hoodie",
)
crowd_person = CharacterSpec(
    "Crowd person",
    "plain",
    "#df976b",
    "#647686",
    "#d7e1df",
    "#3b2924",
    expression="neutral",
    wardrobe="jacket",
)
supermarket_shopper = CharacterSpec(
    "Supermarket Shopper",
    "curl",
    skin="#81432f",
    body="#d2692c",
    accessory="",
    wardrobe="jacket",
)
store_manager = CharacterSpec(
    "Store Manager",
    "swept",
    skin="#d89b65",
    body="#344259",
    accessory="badge",
    wardrobe="uniform",
)
cashier = CharacterSpec(
    "Cashier",
    "plain",
    skin="#81432f",
    body="#078468",
    accessory="badge",
    hat="#096453",
    clothes="#ffce64",
    wardrobe="apron",
)
stock_worker = CharacterSpec(
    "Stock Worker",
    "knit",
    skin="#a96243",
    body="#267a91",
    accessory="badge",
    hat="#273a56",
    clothes="#fdab42",
    wardrobe="sport",
)
delivery_worker = CharacterSpec(
    "Delivery Worker",
    "swept",
    skin="#81432f",
    body="#8d4933",
    accessory="badge",
    hat="#753827",
    clothes="#ffac39",
    wardrobe="sport",
)
cybersecurity_engineer = CharacterSpec(
    "Cybersecurity Engineer",
    "curl",
    skin="#f5bb92",
    body="#185277",
    accessory="headset",
    hair="#252039",
    clothes="#4ce2d4",
    wardrobe="tech",
)
computer_user = CharacterSpec(
    "Computer User",
    "plain",
    skin="#d89b65",
    body="#5368bb",
    accessory="scientist",
    hair="#532c20",
    wardrobe="tech",
)
future_self = CharacterSpec(
    "Future Self",
    "swept",
    skin="#81432f",
    body="#5236a8",
    accessory="",
    hair="#c5c4c1",
    clothes="#ffd75c",
    wardrobe="jacket",
)
comfort_self = CharacterSpec(
    "Comfort Self",
    "knit",
    skin="#a96243",
    body="#df8841",
    accessory="",
    hat="#883b34",
    clothes="#fff5d5",
    wardrobe="cardigan",
)
inner_voice = CharacterSpec(
    "Inner Voice",
    "curl",
    skin="#81432f",
    body="#60949e",
    accessory="",
    hair="#4b3364",
    clothes="#ead8ff",
    wardrobe="tech",
)
parent = CharacterSpec(
    "Parent",
    "swept",
    skin="#f5bb92",
    body="#239065",
    accessory="parent",
    hair="#613229",
    clothes="#ffdda2",
    wardrobe="cardigan",
)
child = CharacterSpec(
    "Child",
    "knit",
    skin="#d89b65",
    body="#e25449",
    accessory="child",
    hat="#13657a",
    clothes="#ffd348",
    wardrobe="hoodie",
)
