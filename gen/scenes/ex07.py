import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 7
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.8, "cubic-bezier(.42,0,.58,1)")
    HIP = (486, 392); SH = (486, 236); ANK = (516, 600); ANK2 = (452, 600); L = 108
    pcts = [0, 12, 28, 44, 54, 68, 84, 100]
    prog = [0, .3, .72, 1, 1, .68, .28, 0]
    A.key("arm", [(p, -34 * t) for p, t in zip(pcts, prog)])
    A.key("arm-fore", [(p, -58 * t) for p, t in zip(pcts, prog)])
    A.key("cable", [(p, -13 * t) for p, t in zip(pcts, prog)])
    A.fade("core", [(0, .5), (28, .85), (44, 1), (54, 1), (84, .7), (100, .5)])
    k0 = ik(HIP, ANK, L, L, -1)
    leg = leg_chain(P, A, "leg", HIP, k0, ANK, foot=-2, thigh_r=(34, 24), shin_r=(25, 12))
    leg2 = leg_chain(P, A, "leg2", (HIP[0] - 18, HIP[1]), ik((HIP[0] - 18, HIP[1]), ANK2, L, L, -1), ANK2, foot=-2, far=True,
                     thigh_r=(33, 23), shin_r=(24, 11))
    torso = torso_side(P, SH, HIP, 46, 36)
    core = muscle(P, f"M {SH[0]+4} {SH[1]+40} C {SH[0]+34} {SH[1]+34} {HIP[0]-6} {HIP[1]-24} {HIP[0]+2} {HIP[1]-6} "
                      f"C {HIP[0]-12} {HIP[1]+16} {SH[0]+16} {SH[1]+62} {SH[0]+2} {SH[1]+58} Z", 1.0, A.cls("core"))
    shorts = (f'<path d="M {HIP[0]-44} {HIP[1]-46} C {HIP[0]-8} {HIP[1]-54} {HIP[0]+26} {HIP[1]-40} {HIP[0]+34} {HIP[1]-18} '
              f'L {HIP[0]+28} {HIP[1]+20} C {HIP[0]-2} {HIP[1]+28} {HIP[0]-30} {HIP[1]+16} {HIP[0]-42} {HIP[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    arm = arm_chain(P, A, "arm", (SH[0] + 6, SH[1] + 20), (SH[0] + 52, SH[1] + 78), (SH[0] + 62, SH[1] + 70), hand="fist")
    arm_far = arm_chain(P, A, "armf", (SH[0] - 6, SH[1] + 24), (SH[0] + 40, SH[1] + 82), (SH[0] + 50, SH[1] + 74), hand="fist", far=True)
    handle = (f'<g><path d="M 0 0 L 34 0" stroke="#4c5c61" stroke-width="3"/></g>')
    neck = neck4(P, stroke="none", pts=[(SH[0]-16, SH[1]-30), (SH[0]-2, SH[1]+4), (SH[0]-40, SH[1]+8), (SH[0]-50, SH[1]-28)], fill=f"url(#PskinG)")
    column = (f'<path d="M 110 140 L 170 140 L 170 612 L 110 612 Z" fill="#5d686d" stroke="{INK}" stroke-width="1.7"/>'
              f'<path d="M 120 300 L 160 300 L 160 612 L 120 612 Z" fill="#8d989c" stroke="{INK}" stroke-width="1.4"/>'
              f'<path d="M 122 300 L 158 300 L 158 316 L 122 316 Z" fill="#c9cfd1" stroke="{INK}" stroke-width="1.3"/>')
    cable = (f'<line x1="170" y1="308" x2="{SH[0]+72}" y2="{SH[1]+72}" stroke="#3c474b" stroke-width="2.4"/>')
    body = f'<ellipse cx="480" cy="612" rx="210" ry="9" fill="url(#{P}shadowG)"/>'
    body += column
    body += leg2 + leg + shorts

    body += arm_far + torso + core + arm + neck + head_side(P, SH[0] + 4, SH[1] - 84, 1.05, 1)
    body += pivot(110, 308, A.cls("cable"), f'<line x1="170" y1="308" x2="{SH[0]+66}" y2="{SH[1]+74}" stroke="#3c474b" stroke-width="2.4"/>' + f'<circle cx="{SH[0]+66}" cy="{SH[1]+74}" r="6" fill="#4c5c61"/>')
    body += arrow(SH[0] + 150, SH[1] + 40, SH[0] + 210, SH[1] + 40, P, teal=True)
    return scene(P, body, "تثبيت الجذع ضد الدوران مع دفع المقبض للأمام والجذع ثابت").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex07.svg", "w").write(build()); print("ok")
