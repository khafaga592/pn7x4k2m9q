import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 19
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 4.0, "cubic-bezier(.42,0,.58,1)")
    pcts = [0, 12, 26, 38, 46, 58, 74, 88, 100]
    prog = [0, .3, .7, .95, 1, .85, .55, .22, 0]
    A.scale("rib", [(p, 1 + 0.045 * t) for p, t in zip(pcts, prog)])
    A.move("belly", [(p, -4 * t) for p, t in zip(pcts, prog)])
    A.move("h1", [(p, -7 * t) for p, t in zip(pcts, prog)], "x")
    A.move("h2", [(p, 7 * t) for p, t in zip(pcts, prog)], "x")
    A.fade("dia", [(0, .4), (26, .8), (46, 1), (58, 1), (88, .5), (100, .4)])
    body = mat(P, 560, 90, 880)
    body += f'<ellipse cx="500" cy="576" rx="330" ry="12" fill="url(#{P}shadowG)"/>'
    # bent legs on the right
    body += leg_chain(P, A, "leg2", (690, 540), (786, 470), (846, 552), foot=-8, far=True, thigh_r=(33, 23), shin_r=(23, 11))
    body += leg_chain(P, A, "leg1", (676, 536), (766, 462), (830, 546), foot=-8, thigh_r=(34, 24), shin_r=(24, 11))
    torso = (f'<path d="M 356 520 C 430 500 560 500 660 514 L 668 556 C 560 546 440 550 356 556 Z" '
             f'fill="url(#{P}tankG)" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>')
    dia = muscle(P, "M 430 522 C 480 508 560 508 610 520 C 590 546 520 556 460 550 Z", 0.85, A.cls("dia"))
    shorts = (f'<path d="M 640 508 L 700 514 L 706 556 L 646 552 Z" fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.6"/>')
    neck = neck4(P, stroke="none", pts=[(356, 516), (306, 500), (300, 536), (358, 548)], fill=f"url(#{P}skinG)", r=9)
    hand = (f'<path d="M 0 0 C 10 -6 22 -4 26 4 C 30 12 22 18 12 18 C 2 18 -6 10 0 0 Z" fill="url(#{P}skinG)" stroke="{INK}" stroke-width="1.5"/>')
    arm_l = arm_chain(P, A, "a1", (376, 498), (414, 450), (462, 504), hand="open")
    arm_r = arm_chain(P, A, "a2", (388, 514), (430, 468), (486, 520), hand="open")
    body += torso + shorts
    body += pivot(500, 528, A.cls("rib"), dia)
    body += neck
    body += f'<g transform="rotate(-62 300 512)">{head_side(P, 300, 512, 1.15, 1)}</g>'
    body += pivot(0, 0, A.cls("belly"), "")
    body += pivot(0, 0, A.cls("h1"), arm_l) + pivot(0, 0, A.cls("h2"), arm_r)
    body += arrow(560, 470, 560, 400, P, teal=True)
    body += arrow(500, 480, 500, 410, P, teal=True)
    return scene(P, body, "التنفس الحجابي العميق مع وضع اليدين على الضلوع الجانبية").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex19.svg", "w").write(build()); print("ok")
