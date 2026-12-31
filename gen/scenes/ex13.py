import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 13
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.6, "cubic-bezier(.42,0,.58,1)")
    pcts = [0, 14, 30, 46, 56, 70, 86, 100]
    prog = [0, .4, .85, 1, 1, .7, .3, 0]
    A.move("s1", [(p, 9 * t) for p, t in zip(pcts, prog)], "x")
    A.move("s2", [(p, -9 * t) for p, t in zip(pcts, prog)], "x")
    A.move("sh", [(p, 7 * t) for p, t in zip(pcts, prog)])
    A.key("a1", [(p, -7 * t) for p, t in zip(pcts, prog)])
    A.key("a2", [(p, 7 * t) for p, t in zip(pcts, prog)])
    A.fade("rh", [(0, .4), (30, .85), (46, 1), (56, 1), (86, .65), (100, .4)])
    torso = (f'<path d="M 418 236 C 442 224 460 222 480 222 C 500 222 518 224 542 236 '
             f'L 534 336 L 526 396 L 434 396 L 426 336 Z" fill="url(#{P}tankG)" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>')
    shorts = (f'<path d="M 432 390 L 528 390 L 534 450 C 518 458 494 458 484 450 L 480 426 L 476 450 C 466 458 442 458 426 450 Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    legL = leg_chain(P, A, "l1", (452, 396), (448, 502), (446, 598), foot=0, thigh_r=(30, 22), shin_r=(22, 11))
    legR = leg_chain(P, A, "l2", (508, 396), (512, 502), (514, 598), foot=0, thigh_r=(30, 22), shin_r=(22, 11))
    armL = arm_chain(P, A, "a1", (422, 242), (410, 330), (406, 412), hand="open")
    armR = arm_chain(P, A, "a2", (538, 242), (550, 330), (554, 412), hand="open")
    neck = neck4(P, stroke="none", pts=[(462, 216), (462, 190), (498, 190), (498, 216)], fill=f"url(#PskinBack)")
    rh = pivot(0, 0, A.cls("s1"), muscle(P, "M 452 250 C 464 240 474 244 476 258 C 472 292 468 312 464 326 C 456 312 448 292 446 258 Z", 0.95, A.cls("rh")))
    rh += pivot(0, 0, A.cls("s2"), muscle(P, "M 508 250 C 496 240 486 244 484 258 C 488 292 492 312 496 326 C 504 312 512 292 514 258 Z", 0.95, A.cls("rh")))
    body = f'<ellipse cx="480" cy="608" rx="150" ry="9" fill="url(#{P}shadowG)"/>'
    inner = legL + legR + shorts + torso + pivot(480, 300, A.cls("sh"), rh)
    inner += armL + armR + neck + head_back(P, 480, 150, 1.05)
    body += inner
    body += arrow(560, 300, 610, 300, P, teal=True)
    body += arrow(400, 300, 350, 300, P, teal=True)
    body += arrow(480, 250, 480, 200, P, teal=True)
    return scene(P, body, "ضم لوحي الكتف للخلف وللأسفل وإبعادهما عن الأذنين").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex13.svg", "w").write(build()); print("ok")
