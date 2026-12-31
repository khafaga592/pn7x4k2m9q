import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 10
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.6, "cubic-bezier(.42,0,.58,1)")
    pcts = [0, 12, 28, 44, 54, 68, 84, 100]
    prog = [0, .3, .72, 1, 1, .68, .28, 0]
    A.key("a1", [(p, -44 * t) for p, t in zip(pcts, prog)])
    A.key("a1-fore", [(p, -16 * t) for p, t in zip(pcts, prog)])
    A.key("a2", [(p, 44 * t) for p, t in zip(pcts, prog)])
    A.key("a2-fore", [(p, 16 * t) for p, t in zip(pcts, prog)])
    A.fade("scap", [(0, .45), (28, .85), (44, 1), (54, 1), (84, .7), (100, .45)])
    torso = (f'<path d="M 420 236 C 442 226 458 224 480 224 C 502 224 518 226 540 236 '
             f'L 534 332 L 526 394 L 434 394 L 426 332 Z" fill="url(#{P}tankG)" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>')
    scap = muscle(P, "M 448 262 C 462 250 470 254 472 268 C 466 300 460 318 456 330 C 448 316 442 296 440 268 Z", 0.55, A.cls("scap"))
    scap += muscle(P, "M 512 256 C 498 250 490 254 488 268 C 494 300 500 318 504 330 C 512 316 518 296 520 268 Z", 0.55, A.cls("scap"))
    shorts = (f'<path d="M 432 388 L 528 388 L 534 448 C 518 456 494 456 484 448 L 480 424 L 476 448 C 466 456 442 456 426 448 Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    legL = leg_chain(P, A, "l1", (452, 394), (448, 500), (446, 598), foot=0, thigh_r=(30, 22), shin_r=(22, 11))
    legR = leg_chain(P, A, "l2", (508, 394), (512, 500), (514, 598), foot=0, thigh_r=(30, 22), shin_r=(22, 11))
    armL = arm_chain(P, A, "a1", (424, 240), (378, 318), (372, 236), hand="open")
    armR = arm_chain(P, A, "a2", (536, 240), (582, 318), (588, 236), hand="open")
    neck = neck4(P, stroke="none", pts=[(464, 218), (464, 194), (496, 194), (496, 218)], fill=f"url(#PskinG)")
    wall = (f'<path d="M 300 70 L 660 70 L 660 600 L 300 600 Z" fill="url(#{P}wallG)" stroke="#d2d6d2" stroke-width="1.8"/>')
    body = wall
    body += f'<ellipse cx="480" cy="604" rx="150" ry="9" fill="url(#{P}shadowG)"/>'
    body += legL + legR + shorts + torso + scap + armL + armR + neck + head_front(P, 480, 156, 1.05)
    body += line(340, 300, 340, 170, "#4c5c61", 2.1, f"{P}arr")
    body += line(620, 300, 620, 170, "#4c5c61", 2.1, f"{P}arr")
    body += line(430, 200, 430, 236, TEAL_D, 1.8, f"{P}arrT")
    body += line(530, 200, 530, 236, TEAL_D, 1.8, f"{P}arrT")
    return scene(P, body, "انزلاق الذراعين على الحائط مع التصاق الظهر والمرفقين").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex10.svg", "w").write(build()); print("ok")
