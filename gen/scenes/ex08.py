import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 8
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 2.8, "cubic-bezier(.4,0,.6,1)")
    pcts = [0, 12, 25, 37, 50, 62, 75, 87, 100]
    A.key("l1", [(0, 0), (25, 22), (50, 0), (75, -22), (100, 0)])
    A.key("l1-shin", [(0, -4), (25, -22), (50, 0), (75, 34), (100, -4)])
    A.key("l2", [(0, 0), (25, -22), (50, 0), (75, 22), (100, 0)])
    A.key("l2-shin", [(0, -4), (25, 34), (50, 0), (75, -22), (100, -4)])
    A.move("body", [(0, 0), (25, -5), (50, 0), (75, -5), (100, 0)])
    A.key("bag", [(0, 2), (50, -2), (100, 2)])
    A.fade("lat", [(0, .7), (50, 1), (100, .7)])

    # one silhouette: neck column, deltoid slopes, chest, waist, hip mass
    torso = (f'<path d="M 466 176 L 466 220 C 448 222 430 232 424 248 '
             f'C 419 262 418 274 420 286 L 428 336 L 434 392 L 526 392 L 532 336 L 540 286 '
             f'C 542 274 541 262 536 248 C 530 232 512 222 494 220 L 494 176 Z" '
             f'fill="url(#{P}tankG)" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
             f'<path d="M 434 250 C 448 240 470 236 480 236 C 490 236 512 240 526 250" fill="none" stroke="#6e777a" stroke-width="1.3" stroke-opacity="0.55"/>'
             f'<path d="M 428 262 C 424 280 424 300 428 320" fill="none" stroke="#6e777a" stroke-width="1.2" stroke-opacity="0.45"/>'
             f'<path d="M 532 262 C 536 280 536 300 532 320" fill="none" stroke="#6e777a" stroke-width="1.2" stroke-opacity="0.45"/>')
    lat = muscle(P, "M 522 262 C 532 266 534 300 528 336 C 520 344 510 340 508 330 C 512 300 512 276 508 262 Z", 0.9, A.cls("lat"))
    shorts = (f'<path d="M 430 386 L 530 386 L 536 448 C 520 456 494 456 484 448 L 480 424 L 476 448 C 466 456 440 456 424 448 Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    hipL = (452, 392); hipR = (508, 392)
    legL = leg_chain(P, A, "l1", hipL, (446, 500), (444, 598), foot=0, thigh_r=(30, 22), shin_r=(22, 11))
    legR = leg_chain(P, A, "l2", hipR, (516, 500), (518, 598), foot=0, thigh_r=(30, 22), shin_r=(22, 11))
    armL = arm_chain(P, A, "a1", (428, 252), (414, 334), (408, 416), hand="open")
    armR = arm_chain(P, A, "a2", (532, 252), (552, 334), (558, 416), hand="fist")
    bag = (f'<g transform="translate(558 412)"><path d="M -26 8 L 26 8 C 30 8 30 14 26 14 L -26 14 C -30 14 -30 8 -26 8 Z" fill="#3c474b" stroke="{INK}" stroke-width="1.4"/>'
           f'<path d="M -14 8 C -14 -6 14 -6 14 8" fill="none" stroke="#2f383a" stroke-width="3"/>'
           f'<path d="M -30 16 L 30 16 L 26 86 L -26 86 Z" fill="#5d686d" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
           f'<path d="M -18 30 L 18 30" stroke="#7d888c" stroke-width="1.6"/></g>')
    neck = neck4(P, stroke="none", pts=[(462, 214), (462, 190), (498, 190), (498, 214)], fill=f"url(#PskinG)")
    body = f'<ellipse cx="480" cy="608" rx="150" ry="9" fill="url(#{P}shadowG)"/>'
    inner = legL + legR + shorts + armL + armR + torso + lat + head_front(P, 480, 148, 1.05)
    inner += pivot(558, 412, A.cls("bag"), bag)
    body += pivot(0, 0, A.cls("body"), inner)
    body += arrow(660, 300, 660, 210, P)
    return scene(P, body, "مشي الحقيبة بحمل أحادي في اليد اليمين مع تفعيل الجانب الشمال").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex08.svg", "w").write(build()); print("ok")
