import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 1
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.6, "cubic-bezier(.42,0,.58,1)")
    HIP0 = (420, 392); SH0 = (420, 232); ANW = (566, 552); ANF = (402, 600)
    L = 108
    pcts = [0, 10, 24, 38, 48, 58, 72, 86, 100]
    prog = [0, .12, .42, .78, 1, 1, .72, .34, 0]
    dx = [126 * t for t in prog]
    dy = [-50 * t for t in prog]
    A.move("body", list(zip(pcts, dy)))
    A.move("bodyx", list(zip(pcts, dx)), "x")
    # working (box) leg: hip moves with the body, ankle fixed
    kt, ks, kf = [], [], []
    h0 = HIP0; k0 = ik(h0, ANW, L, L, 1); ta0 = ang(h0, k0); sa0 = ang(k0, ANW)
    for p, t in zip(pcts, prog):
        hip = (HIP0[0] + 126 * t, HIP0[1] - 50 * t)
        knee = ik(hip, ANW, L, L, 1)
        ta, sa = ang(hip, knee), ang(knee, ANW)
        kt.append((p, norm(ta - ta0))); ks.append((p, norm(sa - sa0) - norm(ta - ta0)))
        kf.append((p, -norm(sa - sa0)))
    A.key("leg", kt); A.key("leg-shin", ks); A.key("leg-foot", kf)
    A.key("legb", [(p, -30 * t) for p, t in zip(pcts, prog)])
    A.key("legb-shin", [(p, 46 * t) for p, t in zip(pcts, prog)])
    A.key("legb-foot", [(p, -14 * t) for p, t in zip(pcts, prog)])
    A.key("arm", [(p, -16 * t) for p, t in zip(pcts, prog)])
    A.fade("glute", [(0, .45), (24, .8), (48, 1), (58, 1), (86, .7), (100, .45)])

    step = (f'<path d="M 500 552 L 780 552 L 780 612 L 500 612 Z" fill="#c9c3ba" stroke="{INK}" stroke-width="1.7"/>'
            f'<path d="M 500 552 L 780 552 L 780 566 L 500 566 Z" fill="#ded8ce" stroke="{INK}" stroke-width="1.5"/>'
            f'<path d="M 520 566 L 520 612 M 600 566 L 600 612 M 680 566 L 680 612" stroke="#a8a196" stroke-width="1.1" stroke-opacity="0.7"/>')
    k0 = ik(HIP0, ANW, L, L, 1)
    k0b = ik(HIP0, ANF, L, L, -1)
    leg_box = leg_chain(P, A, "leg", HIP0, k0, ANW, foot=-4, thigh_r=(32, 23), shin_r=(23, 11))
    leg_floor = leg_chain(P, A, "legb", HIP0, k0b, ANF, foot=-2, far=True, thigh_r=(31, 22), shin_r=(22, 11))
    torso = torso_side(P, SH0, HIP0, 44, 34)
    torso += shade(f"M {SH0[0]+8} {SH0[1]+30} C {SH0[0]+44} {SH0[1]+40} {HIP0[0]-20} {HIP0[1]-10} {HIP0[0]-6} {HIP0[1]-16}", op=.4)
    glute = muscle(P, f"M {HIP0[0]-40} {HIP0[1]-24} C {HIP0[0]-18} {HIP0[1]-44} {HIP0[0]+14} {HIP0[1]-36} {HIP0[0]+20} {HIP0[1]-12} "
                      f"C {HIP0[0]+8} {HIP0[1]+10} {HIP0[0]-20} {HIP0[1]+10} {HIP0[0]-34} {HIP0[1]-2} Z", 1.0, A.cls("glute"))
    shorts = (f'<path d="M {HIP0[0]-40} {HIP0[1]-44} C {HIP0[0]-4} {HIP0[1]-50} {HIP0[0]+30} {HIP0[1]-38} {HIP0[0]+38} {HIP0[1]-16} '
              f'L {HIP0[0]+34} {HIP0[1]+22} C {HIP0[0]+4} {HIP0[1]+30} {HIP0[0]-26} {HIP0[1]+18} {HIP0[0]-38} {HIP0[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    arm = arm_chain(P, A, "arm", SH0, (SH0[0] + 16, SH0[1] + 92), (SH0[0] + 26, SH0[1] + 182), hand="fist")
    neck = neck4(P, stroke="none", pts=[(SH0[0]-16, SH0[1]-28), (SH0[0]-4, SH0[1]+6), (SH0[0]-40, SH0[1]+8), (SH0[0]-48, SH0[1]-26)], fill=f"url(#PskinG)")
    body = step
    body += f'<ellipse cx="470" cy="606" rx="200" ry="10" fill="url(#{P}shadowG)"/>'
    body += pivot(HIP0[0], HIP0[1], A.cls("body"), pivot(0, 0, A.cls("bodyx"),
                 leg_floor + leg_box + torso + glute + shorts + arm + neck + head_side(P, SH0[0] + 6, SH0[1] - 82, 1.15, 1)))
    body += arrow(700, 500, 700, 420, P)
    return scene(P, body, "صعود الدرجة بالرجل اليمين مع الدفع بالكعب وثبات الحوض").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex01.svg", "w").write(build()); print("ok")
