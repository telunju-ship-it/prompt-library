"""Check real foreground/background pairs in both current page appearances."""
import pathlib
import re

html = pathlib.Path(__file__).resolve().parent.parent.joinpath("index.html").read_text(encoding="utf-8")
css = re.search(r"<style>(.*?)</style>", html, re.S).group(1)

def variables(block):
    return dict(re.findall(r"(--[a-z0-9-]+):([^;}]+)", block))

roots = re.findall(r"(?<![\w-]):root\{([^{}]+)\}", css)
base = variables(roots[0])
base.update(variables(roots[2]))  # the additional accent-fill token
dark = dict(base)
dark.update(variables(roots[1]))

def rgb(value):
    assert re.fullmatch(r"#[0-9a-fA-F]{6}", value), value
    return tuple(int(value[n:n+2], 16) / 255 for n in (1, 3, 5))

def blend(value, background):
    m = re.fullmatch(r"rgba\((\d+),(\d+),(\d+),([.\d]+)\)", value)
    assert m, value
    red, green, blue, alpha = map(float, m.groups())
    return tuple(alpha * foreground / 255 + (1 - alpha) * back for foreground, back in zip((red, green, blue), background))

def luminance(color):
    linear = [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in color]
    return sum(v * weight for v, weight in zip(linear, (.2126, .7152, .0722)))

def contrast(a, b):
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + .05) / (dark + .05)

for name, tokens in (("light", base), ("dark", dark)):
    surface = rgb(tokens["--surface"])
    hovered_surface = rgb(tokens["--surface-hover"])
    pairs = {
        "title": (rgb(tokens["--text"]), surface),
        "body": (rgb(tokens["--second"]), surface),
        "source": (rgb(tokens["--muted"]), surface),
        "copy": (rgb(tokens["--accent-strong"]), blend(tokens["--accent-bg"], surface)),
        "copy-hover": (rgb(tokens["--accent-strong"]), blend(tokens["--accent-bg-hover"], hovered_surface)),
        "primary-button": (rgb(tokens["--on-accent"]), rgb(tokens["--accent-fill"])),
    }
    # 透明浮层对最极端的黑/白背后内容也必须保持清晰。
    pairs["toast-solid"] = (rgb(tokens["--toast-text"]), rgb(tokens["--toast-bg"]))
    pairs["toast-glass-over-black"] = (rgb(tokens["--toast-text"]), blend(tokens["--toast-glass"], (0, 0, 0)))
    pairs["toast-glass-over-white"] = (rgb(tokens["--toast-text"]), blend(tokens["--toast-glass"], (1, 1, 1)))
    pairs["title-focus"] = (rgb(tokens["--text"]), rgb(tokens["--surface-2"]))
    pairs["title-keyboard-focus"] = (rgb(tokens["--text"]), rgb(tokens["--surface-3"]))
    for label, pair in pairs.items():
        ratio = contrast(*pair)
        print(f"{name} {label}: {ratio:.2f}:1")
        assert ratio >= 4.5, f"{name} {label} is below 4.5:1"

print("ALL PASS")
