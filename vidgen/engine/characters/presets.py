from dataclasses import dataclass

from .faces import EXPRESSIONS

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
    "dress",
    "skirt",
    "kurta",
)
# The first seven moods keep their palette codes. EXPRESSIONS lists every face.
_EXPRESSIONS = ("neutral", "smile", "surprised", "squint", "determined", "blink", "sad")
_BUILDS = ("", "woman", "man", "girl", "boy")
_HAIRSTYLES = (
    "",
    "short",
    "bob",
    "long",
    "ponytail",
    "bun",
    "braid",
    "curls",
    "pigtails",
    "balding",
)
_BEARDS = ("", "moustache", "beard")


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

    # Optional human detail. Every default keeps the original bean rig.
    build: str = ""  # woman, man, girl or boy silhouette with neck, hands and legs
    hairstyle: str = ""  # replaces the style's own hair, see _HAIRSTYLES
    lashes: bool = False
    lips: bool = False  # full lips painted in the mouth colour
    earrings: str = ""  # colour
    glasses: str = ""  # frame colour
    beard: str = ""  # moustache or beard, in the hair colour
    age: str = ""  # "elder" adds soft lines and hair-coloured brows
    legs: str = ""  # trouser or tights colour for a build
    height: float = 1.0  # multiplies the pose scale

    def __post_init__(self):
        if self.wardrobe not in _WARDROBES:
            raise ValueError(f"Unknown wardrobe {self.wardrobe}")
        if self.style not in _STYLES or self.expression not in EXPRESSIONS:
            raise ValueError(f"{self.name}: unknown style or expression")
        if (
            self.build not in _BUILDS
            or self.hairstyle not in _HAIRSTYLES
            or self.beard not in _BEARDS
            or self.age not in ("", "elder")
        ):
            raise ValueError(f"{self.name}: unknown build, hairstyle, beard or age")
        if self.build and self.style not in ("curl", "knit", "swept", "plain"):
            raise ValueError(f"{self.name}: a build needs the curl, knit, swept or plain style")
        if not 0 < self.height < 10:
            raise ValueError(f"{self.name}: expected a positive height")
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
    build="man",
)
explainer_narrator_female = CharacterSpec(
    "Female explainer narrator",
    "curl",
    "#884733",
    "#126960",
    "#ffd17e",
    "#211722",
    wardrobe="jacket",
    build="woman",
    hairstyle="curls",
    lashes=True,
    lips=True,
    mouth="#a8324a",
    earrings="#ffd166",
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
    build="woman",
    hairstyle="bun",
    lashes=True,
    lips=True,
    mouth="#b5475a",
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
    build="man",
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
    build="man",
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
    build="man",
)
passenger = CharacterSpec(
    "Passenger",
    "knit",
    "#ffcb97",
    "#88476d",
    "#ffc79f",
    hat="#684786",
    wardrobe="hoodie",
    build="man",
)
shopper = CharacterSpec(
    "Shopper", "curl", "#c07d54", "#d15438", "#ffdf9c", "#462027", wardrobe="cardigan",
    build="woman",
    hairstyle="long",
    lashes=True,
    lips=True,
    mouth="#b23a55",
    earrings="#ffe08a",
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
    build="man",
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
    build="man",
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
    build="boy",
    height=0.9,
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
    build="man",
)
supermarket_shopper = CharacterSpec(
    "Supermarket Shopper",
    "curl",
    skin="#81432f",
    body="#d2692c",
    accessory="",
    wardrobe="jacket",
    build="woman",
    hairstyle="braid",
    lashes=True,
    lips=True,
    mouth="#9c2f48",
    earrings="#ffd166",
)
store_manager = CharacterSpec(
    "Store Manager",
    "swept",
    skin="#d89b65",
    body="#344259",
    accessory="badge",
    wardrobe="uniform",
    build="man",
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
    build="woman",
    hairstyle="ponytail",
    lashes=True,
    lips=True,
    mouth="#a8324a",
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
    build="man",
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
    build="man",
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
    build="woman",
    hairstyle="ponytail",
    lashes=True,
    lips=True,
    mouth="#c2506a",
)
computer_user = CharacterSpec(
    "Computer User",
    "plain",
    skin="#d89b65",
    body="#5368bb",
    accessory="scientist",
    hair="#532c20",
    wardrobe="tech",
    build="man",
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
    build="man",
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
    build="man",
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
    build="woman",
    hairstyle="bob",
    lashes=True,
    lips=True,
    mouth="#a8324a",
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
    build="woman",
    hairstyle="bun",
    lashes=True,
    lips=True,
    mouth="#bf4b62",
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
    build="boy",
)

# People with a build: silhouette, neck, hands, hairstyle and facial detail.
young_woman = CharacterSpec(
    "Young woman",
    "plain",
    skin="#c98a62",
    body="#d94f70",
    clothes="#ffe1a6",
    hair="#2b1a22",
    mouth="#b8405a",
    wardrobe="dress",
    build="woman",
    hairstyle="long",
    lashes=True,
    lips=True,
    earrings="#ffd166",
)
businesswoman = CharacterSpec(
    "Businesswoman",
    "plain",
    skin="#f1c5a0",
    body="#f4f1ea",
    clothes="#2f3f6b",
    hair="#5a3324",
    mouth="#c2506a",
    wardrobe="skirt",
    build="woman",
    hairstyle="bob",
    lashes=True,
    lips=True,
    earrings="#e9eef5",
    legs="#3a3350",
)
mother = CharacterSpec(
    "Mother",
    "plain",
    skin="#a9684a",
    body="#1f8a7a",
    clothes="#ffcf5c",
    hair="#1f1418",
    mouth="#a8324a",
    wardrobe="kurta",
    build="woman",
    hairstyle="braid",
    lashes=True,
    lips=True,
    earrings="#ffc94a",
    legs="#f3ead8",
)
teen_girl = CharacterSpec(
    "Teen girl",
    "plain",
    skin="#7a4532",
    body="#7c5cd6",
    clothes="#ffe36e",
    hair="#1c1218",
    hat="#3d3470",
    mouth="#b03a58",
    wardrobe="hoodie",
    build="woman",
    hairstyle="ponytail",
    lashes=True,
    lips=True,
    height=0.9,
)
girl = CharacterSpec(
    "Girl",
    "plain",
    skin="#e0a077",
    body="#ff8a5c",
    clothes="#fff0c2",
    hair="#3a2118",
    mouth="#c4566a",
    wardrobe="dress",
    build="girl",
    hairstyle="pigtails",
    lashes=True,
    height=0.72,
)
boy = CharacterSpec(
    "Boy",
    "plain",
    skin="#8f5438",
    body="#2f9bd6",
    clothes="#ffd447",
    hair="#1d1418",
    wardrobe="sport",
    build="boy",
    hairstyle="short",
    height=0.72,
)
young_man = CharacterSpec(
    "Young man",
    "plain",
    skin="#d9a273",
    body="#3f7d5c",
    clothes="#f6e7c1",
    hair="#2a1b1a",
    hat="#2c4a3c",
    wardrobe="hoodie",
    build="man",
    hairstyle="short",
)
father = CharacterSpec(
    "Father",
    "plain",
    skin="#9a5b3e",
    body="#3d5a99",
    clothes="#f2c14e",
    hair="#1c1418",
    wardrobe="uniform",
    build="man",
    hairstyle="short",
    beard="moustache",
)
grandmother = CharacterSpec(
    "Grandmother",
    "plain",
    skin="#b87a56",
    body="#8a4f9e",
    clothes="#f5e3b3",
    hair="#d9d6d2",
    mouth="#a04660",
    wardrobe="cardigan",
    build="woman",
    hairstyle="bun",
    lashes=True,
    lips=True,
    earrings="#ffd166",
    glasses="#5b3a4a",
    age="elder",
    legs="#5a4a6a",
    height=0.92,
)
grandfather = CharacterSpec(
    "Grandfather",
    "plain",
    skin="#e3b08a",
    body="#7a5a3c",
    clothes="#efe2c4",
    hair="#e8e5e0",
    wardrobe="cardigan",
    build="man",
    hairstyle="balding",
    beard="beard",
    glasses="#3a3340",
    age="elder",
    height=0.95,
)
