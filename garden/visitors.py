"""Small, self-contained pixel visitors for the contribution garden SVG.

The returned SVG is deliberately only a fragment.  The garden renderer owns
the outer SVG and decides whether the CSS is emitted for an animated version.
"""

from __future__ import annotations


def visitors(animated: bool) -> tuple[str, str]:
    """Return ``(css, svg_fragment)`` for the garden's robot and snake.

    Coordinates assume the contribution garden's 896 by 244 logical-pixel
    canvas.  The quiet version keeps only the robot at its starting position.
    """
    robot = """
<g id="bot-patrol" class="bot-patrol" aria-label="A small garden robot patrols the path">
  <g class="bot-facing">
    <!-- orange field pack and antenna -->
    <rect x="144" y="218" width="7" height="13" rx="1" fill="#172541"/>
    <rect x="145" y="219" width="5" height="10" fill="#f28b52"/>
    <rect x="146" y="220" width="3" height="3" fill="#ffd08a"/>
    <rect x="163" y="209" width="3" height="3" fill="#172541"/>
    <rect x="166" y="208" width="3" height="3" fill="#7edbb8"/>

    <!-- square helmet, visor and tiny face lights -->
    <rect x="151" y="211" width="27" height="14" rx="4" fill="#172541"/>
    <rect x="153" y="212" width="23" height="12" rx="3" fill="#f5f1d9"/>
    <rect x="154" y="214" width="21" height="7" rx="2" fill="#172541"/>
    <rect x="156" y="216" width="5" height="2" fill="#53d7e8"/>
    <rect x="169" y="216" width="5" height="2" fill="#53d7e8"/>
    <rect x="163" y="220" width="4" height="2" fill="#98a9d6"/>
    <rect x="153" y="213" width="4" height="2" fill="#ffffff"/>

    <!-- compact suit -->
    <rect x="154" y="224" width="21" height="10" rx="2" fill="#172541"/>
    <rect x="156" y="225" width="17" height="7" fill="#e8edf0"/>
    <rect x="159" y="226" width="11" height="2" fill="#b7c6df"/>
    <rect x="163" y="230" width="4" height="2" fill="#53d7e8"/>
    <rect x="152" y="227" width="4" height="5" fill="#172541"/>
    <rect x="150" y="228" width="4" height="3" fill="#f5f1d9"/>
    <rect x="173" y="227" width="4" height="5" fill="#172541"/>
    <rect x="176" y="228" width="4" height="3" fill="#f5f1d9"/>

    <!-- deliberately separated legs, resting on y=239 -->
    <g class="bot-leg-left"><rect x="157" y="232" width="6" height="4" fill="#172541"/><rect x="158" y="232" width="4" height="3" fill="#d9e4ec"/><rect x="155" y="236" width="9" height="3" rx="1" fill="#172541"/></g>
    <g class="bot-leg-right"><rect x="168" y="232" width="6" height="4" fill="#172541"/><rect x="169" y="232" width="4" height="3" fill="#d9e4ec"/><rect x="167" y="236" width="9" height="3" rx="1" fill="#172541"/></g>
  </g>
</g>"""

    if not animated:
        return "", robot

    # Equal time per pixel keeps the tail together at every right-angle turn.
    # Start beyond the left edge and finish beyond the right before resetting.
    path = [
        (-18, 159),
        (178, 159),
        (178, 129),
        (373, 129),
        (373, 189),
        (523, 189),
        (523, 144),
        (703, 144),
        (703, 174),
        (914, 174),
    ]
    elapsed = 3.0
    track = []
    for index, (x, y) in enumerate(path):
        prev_x, prev_y = path[max(0, index - 1)]
        elapsed += (abs(x - prev_x) + abs(y - prev_y)) / 100
        track.append(f"{elapsed / 30:.4%} {{ transform: translate({x}px,{y}px) }}")
    track.insert(0, "0% {transform:translate(-18px,159px)}")
    track.append("100% {transform:translate(914px,174px)}")
    colors = ["ffe678", "ffc453", "ffa440", "f97c3b", "e4513b"]
    segments = []
    for i in reversed(range(10)):
        r = 7 if i == 0 else (5 if i >= 8 else 6)
        side = 2 * r
        face = ""
        if i == 0:
            face = (
                '<path fill="#362238" d="M-2 -4h3v5h-3zM4 -4h2v5H4z"/>'
                '<path fill="#fff" d="M-2 -4h2v2h-2zM4 -4h1v2H4z"/>'
                '<path fill="#ff5674" d="M7 2h5v2H7z"/>'
            )
        segments.append(
            f'<g class="snake-segment" style="animation-delay:{i * 0.105:.3f}s">'
            f'<rect x="{-r}" y="{-r}" width="{side}" height="{side}" rx="3" fill="#242039"/>'
            f'<rect x="{1 - r}" y="{1 - r}" width="{side - 2}" height="{side - 2}" rx="2" fill="#{colors[i // 2]}"/>'
            f'<path d="M{3 - r} {2 - r}h4v2h-4z" fill="#ffed98"/>{face}</g>'
        )
    snake = '<g class="snake-visitor" opacity="0">' + "".join(segments) + "</g>"
    css = (
        """
.bot-patrol {animation:bot-patrol 28s linear infinite}
.bot-facing {transform-origin:164px 224px;animation:bot-facing 28s steps(1) infinite}
.bot-leg-left,.bot-leg-right {animation:bot-step .64s steps(1) infinite}
.bot-leg-right {animation-delay:-.32s}
@keyframes bot-patrol {
  0%,100% {transform:translateX(0)}
  50% {transform:translateX(328px)}
}
@keyframes bot-facing {
  0%,100% {transform:scaleX(1)}
  50% {transform:scaleX(-1)}
}
@keyframes bot-step {
  0%,100% {transform:translate(-1px,0)}
  50% {transform:translate(1px,-2px)}
}
.snake-visitor {opacity:1}
.snake-segment {animation:snake-track 30s linear infinite backwards}
@keyframes snake-track {
"""
        + "\n".join(track)
        + "\n}"
    )
    return css, robot + "\n" + snake
