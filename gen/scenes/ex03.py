import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 3
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.6, "cubic-bezier(.42,0,.58,1)")
    HIP = (452, 462); SH = (356, 356); L = 108
    pcts = [0, 10, 26, 40, 50, 62, 78, 92, 100]
    prog = [0, .2, .55, .88, 1, 1, .7, .28, 0]
    A.move("plate", [(p, 66 * t) for p, t in zip(pcts, prog)], "x")
    A.move("body", [(p, -3 * t) for p, t in zip(pcts, prog)])
    fr = []
    for p, t in zip(pcts, prog):
        an = (588 + 66 * t, 430 + 2 * t)
        kn = ik(HIP, an, L, L, -1)
        fr.append((p, HIP, kn, an))
    add_leg(A, "leg", fr, foot_extra=-2)
    A.key("arm", [(p, 4 * t) for p, t in zip(pcts, prog)])
    A.fade("quad", [(0, .5), (26, .85), (50, 1), (62, 1), (92, .6), (100, .5)])

    bench = (f'<path d="M 300 470 L 470 470 L 470 486 L 300 486 Z" fill="#4a5559" stroke="{INK}" stroke-width="1.7"/>'
             f'<path d="M 306 486 L 322 560 L 340 560 L 326 486 Z" fill="#3c474b" stroke="{INK}" stroke-width="1.5"/>'
             f'<path d="M 300 470 L 268 348 L 300 336 L 332 462 Z" fill="#4a5559" stroke="{INK}" stroke-width="1.7"/>'
             f'<path d="M 254 552 L 380 552 L 380 566 L 254 566 Z" fill="#3c474b" stroke="{INK}" stroke-width="1.5"/>')
    kn0 = ik(HIP, (588, 430), L, L, -1)
    leg = leg_chain(P, A, "leg", HIP, kn0, (588, 430), foot=-96, thigh_r=(34, 24), shin_r=(24, 12))
    torso = torso_side(P, SH, HIP, 46, 36)
    quad = muscle(P, f"M {HIP[0]-30} {HIP[1]-30} C {HIP[0]+10} {HIP[1]-40} {kn0[0]-40} {kn0[1]-26} {kn0[0]-16} {kn0[1]-10} "
                      f"C {kn0[0]-40} {kn0[1]+2} {HIP[0]+6} {HIP[1]-8} {HIP[0]-24} {HIP[1]-6} Z", 1.0, A.cls("quad"))
    shorts = (f'<path d="M {HIP[0]-40} {HIP[1]-44} C {HIP[0]-4} {HIP[1]-52} {HIP[0]+28} {HIP[1]-38} {HIP[0]+36} {HIP[1]-16} '
              f'L {HIP[0]+30} {HIP[1]+20} C {HIP[0]} {HIP[1]+28} {HIP[0]-28} {HIP[1]+16} {HIP[0]-38} {HIP[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    arm = arm_chain(P, A, "arm", SH, (SH[0] + 10, SH[1] + 84), (SH[0] - 6, SH[1] + 156), hand="fist")
    neck = neck4(P, stroke="none", pts=[(SH[0]-14, SH[1]-28), (SH[0]+2, SH[1]+4), (SH[0]-34, SH[1]+12), (SH[0]-46, SH[1]-22)], fill=f"url(#PskinG)")
    plate = (f'<path d="M 640 340 L 672 340 L 672 520 L 640 520 Z" fill="#6b767a" stroke="{INK}" stroke-width="1.7"/>'
             f'<path d="M 648 352 L 664 352 L 664 508 L 648 508 Z" fill="#8b979b" stroke="{INK}" stroke-width="1.3"/>'
             f'<path d="M 672 360 L 712 372 L 712 400 L 672 392 Z" fill="#4a5559" stroke="{INK}" stroke-width="1.5"/>')
    body = f'<ellipse cx="470" cy="566" rx="200" ry="10" fill="url(#{P}shadowG)"/>'
    body += bench
    body += pivot(0, 0, A.cls("plate"), plate)
    body += pivot(0, 0, A.cls("body"), leg + torso + quad + shorts + arm + neck + head_side(P, SH[0] - 26, SH[1] - 46, 1.0, 1))
    body += arrow(730, 300, 800, 300, P, teal=True)
    return scene(P, body, "دفع الساق الفردي مع التصاق الحوض بالمقعد ودفع القدم للأمام").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex03.svg", "w").write(build()); print("ok")
