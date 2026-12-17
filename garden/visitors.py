"""Sprites on the near path. One SVG unit is one logical pixel."""

ROBOT = """
<g id="bot-patrol" class="bot-patrol" fill="#18233e">
  <ellipse cx="189" cy="138" rx="9" ry="1" fill="#213552" opacity=".53"/>
  <g class="bot-facing">
    <path d="M184 135h4v4h-5v-2h1Zm7 0h4v2h1v2h-5Z" class="bot-feet"/>
    <rect x="180" y="128" width="6" height="8" rx="2"/>
    <path fill="#ff8955" d="M181 130h3v5h-3Z"/>
    <path fill="#ffe899" d="M181 130h2v2h-2Z"/>
    <rect x="183" y="128" width="13" height="9" rx="2"/>
    <path fill="#b5cce1" d="M185 131h9v5h-9Z"/>
    <path fill="#fffaec" d="M186 131h8v4h-8Z"/>
    <path fill="#ec6b45" d="M189 132h3v2h-3Z"/>
    <path d="M188 117h2v5h-2Z"/>
    <path fill="#80d358" d="M184 117h3v1h1v2h-3v-1h-1Z"/>
    <path fill="#a8ef7f" d="M190 117h1v-1h3v2h-1v1h-3Z"/>
    <rect x="181" y="120" width="16" height="12" rx="3"/>
    <rect x="182" y="121" width="14" height="10" rx="2" fill="#abc3db"/>
    <rect x="183" y="121" width="13" height="9" rx="2" fill="#fffce7"/>
    <rect x="184" y="123" width="12" height="6" rx="1"/>
    <path fill="#4ce7ef" d="M186 124h2v3h-2Zm6 0h2v3h-2Z"/>
    <path fill="#efffff" d="M186 124h2v1h-2Zm6 0h2v1h-2Z"/>
    <path d="M194 130h5v5h-5Z"/>
    <path fill="#faecd5" d="M195 131h3v2h-3Z"/>
    <g class="watering-can">
      <path d="M196 128v-2h5v2h2v1h1v-3h2v3h-1v2h-2v4h-6v-2h-1Z"/>
      <path fill="#4eb6b6" d="M197 129h5v2h-5Zm5 1h1v-1h1v-1h1v2h-1v1h-2Z"/>
      <path fill="#8ceae3" d="M197 129h5v1h-5Zm6-3h3v1h-3Z"/>
      <path fill="#258090" d="M198 131h4v3h-4Z"/>
    </g>
  </g>"""

DROPS = """
  <g class="bot-water" opacity="0">
    <path class="drop" d="M205 127h2v2h-2Z" fill="#68ecff"/>
    <path class="drop later" d="M205 127h1v2h-1Z" fill="#c7ffff"/>
  </g>"""

# Both watering intervals are inside the stops. Feet plant on arrival,
# then the gardener turns at the far end of the path and heads home.
MOTION = """
.bot-patrol {animation: patrol 30s infinite}
.bot-facing {transform-origin: 189px 135px; animation: turn 30s steps(1) infinite}
.bot-water {animation: pour 30s steps(1) infinite}
.drop {animation: fall .54s steps(4) infinite}
.later {animation-delay: -.27s}
@keyframes patrol {
  0% {transform:translateX(-49px); animation-timing-function:steps(49)}
  11%,23% {transform:translateX(0); animation-timing-function:steps(79)}
  42%,54% {transform:translateX(79px); animation-timing-function:steps(19)}
  59%,61% {transform:translateX(98px); animation-timing-function:steps(147)}
  99%,100% {transform:translateX(-49px)}
}
@keyframes turn {0%,100% {transform:scaleX(1)} 60% {transform:scaleX(-1)}}
@keyframes pour {0%,22%,53%,100% {opacity:0} 12%,43% {opacity:1}}
@keyframes fall {from {transform:translate(0,0)} to {transform:translate(2px,5px)}}
.snake-visitor {animation: crossing 30s steps(1) infinite}
.snake-segment {animation: slither 30s linear infinite}
@keyframes crossing {0% {opacity:1} 37%,100% {opacity:0}}
@keyframes slither {
  0% {transform:translate(0,0)}
  4% {transform:translate(33px,2px)}
  8% {transform:translate(66px,-1px)}
  12% {transform:translate(99px,2px)}
  16% {transform:translate(132px,-1px)}
  20% {transform:translate(165px,2px)}
  24% {transform:translate(198px,-1px)}
  28% {transform:translate(231px,2px)}
  32% {transform:translate(264px,-1px)}
  33.7%,100% {transform:translate(278px,0)}
}
"""


def footsteps():
    walking = [*range(11), *range(23, 42), *range(54, 59), *range(61, 99)]
    left = ",".join(f"{i}%" for i in walking if i % 2)
    right = ",".join(f"{i}%" for i in walking if not i % 2)
    return f"""
.bot-feet {{animation: step 30s steps(1) infinite}}
@keyframes step {{
  {left} {{transform:translateX(-1px)}}
  {right} {{transform:translateX(1px)}}
  11%,42%,59%,99%,100% {{transform:none}}
}}
"""


def snake():
    """Delayed segments trace exactly the same route, tail first in paint order."""
    body = ['<g id="snake-visitor" class="snake-visitor" opacity="0">']
    for i in reversed(range(8)):
        color = ("ffd470", "ffb748", "fa8840", "e56048")[i // 2]
        # The head moves at 27.5 px/s. The tail trails by five pixels per link.
        body.append(
            f'<g class="snake-segment" style="animation-delay:{i * 5 / 27.5:.3f}s">'
        )
        if i:
            body.append(
                f'<rect x="75" y="141" width="6" height="5" rx="1" fill="#362039"/><path d="M76 142h4v3h-4Z" fill="#{color}"/><path d="M76 142h3v1h-3Z" fill="#ffe28a"/>'
            )
        else:
            body.append("""<rect x="74" y="139" width="9" height="7" rx="2" fill="#35203d"/>
<rect x="75" y="140" width="7" height="5" rx="1" fill="#ffc154"/>
<path fill="#35203d" d="M77 141h2v2h-2Zm3 0h2v2h-2Z"/>
<path fill="#ff7279" d="M82 144h3v1h-3Z"/>""")
        body.append("</g>")
    return "\n".join([*body, "</g>"])


def visitors(animated: bool) -> tuple[str, str]:
    if not animated:
        return "", ROBOT + "\n</g>"
    return MOTION + footsteps(), ROBOT + DROPS + "\n</g>\n" + snake()
