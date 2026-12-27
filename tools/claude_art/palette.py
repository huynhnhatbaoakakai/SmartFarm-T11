"""Claude Sprout palette: warm afternoon light from the upper left.

Ramps run dark -> light. Every asset is built only from these colours
(plus the fixed shadow tint), which keeps pixel density and hue
consistent across buildings, terrain, crops and robots.
"""

RAMPS = {
    "ink":    ["#1c1424", "#2b2133", "#3d3044"],
    "grass":  ["#2d5b33", "#3b7a3a", "#4f9a3f", "#67b447", "#86cc55", "#acdf6c"],
    "path":   ["#8a5a35", "#b07a46", "#cf9a5a", "#e2b673", "#efcd8f", "#f8e2b0"],
    "soil":   ["#3a2219", "#53301f", "#6d4128", "#8a5634", "#a56d43"],
    "wood":   ["#3b2216", "#5c3620", "#7f4c2b", "#a2673a", "#c48a50", "#e2b072"],
    "red":    ["#4c1621", "#76202a", "#a32f30", "#c9443a", "#e46a4c"],
    "roof":   ["#3e1d24", "#64292d", "#8f3a33", "#b8553e", "#d87b55", "#f0a674"],
    "slate":  ["#222838", "#323c56", "#475676", "#607399", "#8497bb", "#b6c6de"],
    "moss":   ["#2a2a22", "#3e4330", "#566142", "#728158", "#96a672", "#c2cf98"],
    "cream":  ["#8c7466", "#bfa98f", "#e8dcc0", "#fff8e6"],
    "stone":  ["#3f3a48", "#5e5868", "#827b8c", "#aaa3b0", "#d2ccd4"],
    "metal":  ["#283039", "#45525f", "#6c7d8b", "#9eb0bc", "#d6e3ea"],
    "water":  ["#173055", "#1f4f86", "#2d74b9", "#3e9ad8", "#6cc2ee", "#b9ecff"],
    "panel":  ["#121a3a", "#1b2c63", "#27449a", "#3a65c6", "#7fb2ea", "#cfeaff"],
    "glass":  ["#2b6670", "#4e98a2", "#80c8cc", "#b6ecea", "#e4fffb"],
    "frame":  ["#2f5a4a", "#4c8a6a", "#7cbf8e", "#c9ecd0", "#f4fff5"],
    "leaf":   ["#1f4a2c", "#2f6b33", "#47913b", "#6cb848", "#9ad85f", "#c9ef86"],
    "cabbage": ["#2a5a3a", "#3f8248", "#5fa957", "#8ccf6e", "#bfe89a", "#e6f8c8"],
    "tomato": ["#5a1420", "#9a2028", "#d23a32", "#f26a4a", "#ffb08a"],
    "corn":   ["#7a4a12", "#b8781c", "#e8ad2c", "#ffd84a", "#fff2a0"],
    "carrot": ["#6a2a14", "#b24a1c", "#e87428", "#ffa048", "#ffd090"],
    "gold":   ["#7a4a10", "#c0801c", "#f2b630", "#ffe066", "#fff7c2"],
    "pink":   ["#8a2f55", "#d45a86", "#ff8fb4", "#ffd0e0"],
    "violet": ["#2a1c4a", "#45307a", "#6a4cb4", "#9378e0", "#c2adff", "#ece4ff"],
    "orange": ["#5a2a12", "#a4501a", "#e0802a", "#ffad3c", "#ffd77a", "#fff1c4"],
    "aqua":   ["#11344e", "#1b5a86", "#2a86c2", "#45b2ea", "#86dcff", "#d4f6ff"],
    "white":  ["#6e7486", "#a7aebe", "#d8deea", "#f6f9ff"],
    "lamp":   ["#c06a1c", "#ffb53c", "#ffe58a", "#fffbe0"],
    "screen": ["#0f2a2a", "#145a52", "#2bb39a", "#7cf2c8", "#d8fff0"],
}

SHADOW = (18, 34, 30, 92)  # one flat tint for every cast shadow


def palette_hex():
    seen = []
    for ramp in RAMPS.values():
        for c in ramp:
            if c not in seen:
                seen.append(c)
    return seen


def R(name, i):
    ramp = RAMPS[name]
    return ramp[max(0, min(len(ramp) - 1, i))]


def _rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


_OWNER = {}
for _name, _ramp in RAMPS.items():
    for _i, _c in enumerate(_ramp):
        _OWNER.setdefault(_rgb(_c), (_name, _i))


def dark_of(c):
    """Outline colour for a pixel: the darkest step of its own ramp,
    or ink when it already is the darkest step."""
    name, i = _OWNER.get(tuple(c), ("ink", 0))
    if name == "ink" or i == 0:
        return RAMPS["ink"][0]
    if name in ("grass", "leaf", "cabbage"):
        return RAMPS[name][0]
    return RAMPS[name][0]
