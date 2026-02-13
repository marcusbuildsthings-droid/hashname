"""hashname-cli - Generate deterministic human-readable names from any input."""

import hashlib
import json
import sys

import click

__version__ = "0.1.0"

ADJECTIVES = [
    "ancient", "bold", "calm", "dark", "eager", "fierce", "gentle", "happy",
    "icy", "jolly", "keen", "lively", "mellow", "noble", "odd", "proud",
    "quiet", "rapid", "sharp", "tall", "unique", "vivid", "warm", "young",
    "zesty", "bright", "clever", "daring", "elegant", "fancy", "golden",
    "hollow", "iron", "jade", "kind", "lucky", "mighty", "neat", "orange",
    "pale", "quick", "red", "silver", "tidy", "ultra", "vast", "wild",
    "xenial", "yellow", "zen", "arctic", "blazing", "cosmic", "deep",
    "electric", "frozen", "grand", "hidden", "infinite", "jeweled", "kinetic",
    "lunar", "misty", "neon", "opaque", "phantom", "quartz", "rustic",
    "sonic", "turbo", "umbral", "velvet", "wired", "crystal", "digital",
    "ember", "fading", "glowing", "hazy", "ivory", "jumbo", "krypton",
    "liquid", "marble", "nimble", "obsidian", "pixel", "quantum", "royal",
    "steel", "toxic", "urban", "violet", "woven", "xerox", "yonder", "zero",
    "atomic", "binary", "chrome", "dusty", "epic", "flint", "granite",
    "hyper", "indigo", "jungle", "karma", "lemon", "molten", "nova",
    "onyx", "prism", "quill", "rogue", "scarlet", "terra", "ultra",
    "vortex", "whisper", "xenon", "yew", "zinc",
]

NOUNS = [
    "alpha", "bear", "cloud", "dawn", "echo", "flame", "ghost", "hawk",
    "iris", "jade", "kite", "lion", "moon", "nest", "oak", "pine",
    "quail", "river", "stone", "tiger", "unity", "vine", "wolf", "xenon",
    "yarn", "zephyr", "arrow", "blade", "comet", "dusk", "ember", "frost",
    "grove", "haze", "isle", "jewel", "knot", "leaf", "mist", "north",
    "orbit", "pearl", "quest", "reef", "spark", "trail", "umber", "vale",
    "wave", "pixel", "yak", "zen", "anchor", "brook", "crest", "delta",
    "eagle", "flare", "glyph", "horn", "icon", "jazz", "kelp", "lark",
    "marsh", "nova", "opal", "plume", "quartz", "raven", "sage", "thorn",
    "urchin", "vault", "wren", "axis", "byte", "crane", "drift", "fern",
    "grain", "helm", "igloo", "jinx", "karma", "lotus", "mesa", "nexus",
    "ore", "pulse", "ridge", "shard", "torch", "union", "vigor", "wisp",
    "flux", "yew", "zone", "apex", "blaze", "cliff", "dome", "edge",
    "forge", "gale", "husk", "ink", "jet", "keel", "lance", "maze",
    "null", "oxide", "pike", "quad", "rust", "scope", "tide", "urge",
    "vibe", "warp", "xray", "yoke", "zip",
]

def _hash_bytes(text: str) -> bytes:
    return hashlib.sha256(text.encode("utf-8")).digest()


def generate_name(text: str, words: int = 2, sep: str = "-", capitalize: bool = False) -> str:
    h = _hash_bytes(text)
    parts = []
    for i in range(words - 1):
        idx = int.from_bytes(h[i*2:i*2+2], "big") % len(ADJECTIVES)
        parts.append(ADJECTIVES[idx])
    noun_idx = int.from_bytes(h[(words-1)*2:(words-1)*2+2], "big") % len(NOUNS)
    parts.append(NOUNS[noun_idx])
    if capitalize:
        parts = [p.capitalize() for p in parts]
    return sep.join(parts)


def _output(data: dict, as_json: bool):
    if as_json:
        click.echo(json.dumps(data))
    else:
        click.echo(data.get("name", data.get("output", "")))


@click.group()
@click.version_option(__version__)
def cli():
    """Generate deterministic human-readable names from any input."""
    pass


@cli.command()
@click.argument("text")
@click.option("-w", "--words", default=2, help="Number of words (default: 2)")
@click.option("-s", "--sep", default="-", help="Separator (default: -)")
@click.option("-c", "--capitalize", is_flag=True, help="Capitalize words")
@click.option("-n", "--count", default=1, help="Generate N names (varies suffix)")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def name(text, words, sep, capitalize, count, as_json):
    """Generate a name from input text."""
    if count == 1:
        n = generate_name(text, words, sep, capitalize)
        _output({"input": text, "name": n}, as_json)
    else:
        names = []
        for i in range(count):
            input_val = f"{text}:{i}" if i > 0 else text
            names.append(generate_name(input_val, words, sep, capitalize))
        if as_json:
            click.echo(json.dumps({"input": text, "count": count, "names": names}))
        else:
            for n in names:
                click.echo(n)


@cli.command()
@click.argument("texts", nargs=-1)
@click.option("-w", "--words", default=2, help="Number of words")
@click.option("-s", "--sep", default="-", help="Separator")
@click.option("-c", "--capitalize", is_flag=True, help="Capitalize words")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
def batch(texts, words, sep, capitalize, as_json):
    """Generate names for multiple inputs."""
    if not texts:
        # Read from stdin
        texts = [line.strip() for line in sys.stdin if line.strip()]
    results = []
    for t in texts:
        n = generate_name(t, words, sep, capitalize)
        results.append({"input": t, "name": n})
    if as_json:
        click.echo(json.dumps(results))
    else:
        for r in results:
            click.echo(f"{r['input']}\t{r['name']}")


@cli.command()
@click.argument("text")
@click.option("-w", "--words", default=2, help="Number of words")
@click.option("-s", "--sep", default="-", help="Separator")
def verify(text, words, sep):
    """Verify determinism — run twice, same result."""
    a = generate_name(text, words, sep)
    b = generate_name(text, words, sep)
    if a == b:
        click.echo(f"✓ Deterministic: {a}")
    else:
        click.echo(f"✗ MISMATCH: {a} != {b}", err=True)
        sys.exit(1)


@cli.command()
def stats():
    """Show word list sizes and possible combinations."""
    adj = len(ADJECTIVES)
    noun = len(NOUNS)
    click.echo(f"Adjectives: {adj}")
    click.echo(f"Nouns:      {noun}")
    click.echo(f"2-word combos: {adj * noun:,}")
    click.echo(f"3-word combos: {adj * adj * noun:,}")


def main():
    cli()

if __name__ == "__main__":
    main()
