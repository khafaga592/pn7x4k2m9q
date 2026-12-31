import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 4
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.6, "cubic-bezier(.42,0,.58,1)")
    S = (366, 424); H0 = (546, 512); H1 = (546, 444); AN = (706, 556); L = 106
    TA = norm(ang(S, H1) - ang(S, H0))
    pcts = [0, 10, 26, 40, 50, 60, 76, 90, 100]
    prog = [0, .22, .6, .9, 1, 1, .72, .3, 0]
    A.key("torso", [(p, TA * t) for p, t in zip(pcts, prog)])
    fr = []
    for p, t in zip(pcts, prog):
        hip = rot_about(H0, S, TA * t)
        fr.append((p, hip, ik(hip, AN, L, L, -1), AN))
    add_leg(A, "leg", fr)
    A.key("leg2", [(p, -8 * t) for p, t in zip(pcts, prog)])
    A.fade("glute", [(0, .45), (26, .85), (50, 1), (60, 1), (90, .6), (100, .45)])
    k0 = ik(H0, AN, L, L, -1)
    bench = (f'<path d="M 200 424 L 430 424 L 430 444 L 200 444 Z" fill="#4a5559" stroke="{INK}" stroke-width="1.7"/>'
             f'<path d="M 214 444 L 214 560 L 232 560 L 236 444 Z" fill="#3c474b" stroke="{INK}" stroke-width="1.5"/>'
             f'<path d="M 400 444 L 400 560 L 418 560 L 420 444 Z" fill="#3c474b" stroke="{INK}" stroke-width="1.5"/>')
    leg = leg_chain(P, A, "leg", H0, k0, AN, foot=-4, thigh_r=(36, 25), shin_r=(25, 12))
    leg2 = leg_chain(P, A, "leg2", (H0[0] + 6, H0[1] - 8), (H0[0] + 66, H0[1] - 96), (H0[0] + 60, H0[1] - 190), foot=-70,
                     far=True, thigh_r=(34, 24), shin_r=(24, 11))
    torso = torso_side(P, S, H0, 44, 34)
    glute = muscle(P, f"M {H0[0]-44} {H0[1]-26} C {H0[0]-20} {H0[1]-48} {H0[0]+14} {H0[1]-40} {H0[0]+20} {H0[1]-14} "
                      f"C {H0[0]+6} {H0[1]+10} {H0[0]-24} {H0[1]+10} {H0[0]-38} {H0[1]-2} Z", 1.0, A.cls("glute"))
    shorts = (f'<path d="M {H0[0]-42} {H0[1]-46} C {H0[0]-6} {H0[1]-54} {H0[0]+28} {H0[1]-40} {H0[0]+36} {H0[1]-18} '
              f'L {H0[0]+30} {H0[1]+20} C {H0[0]} {H0[1]+28} {H0[0]-28} {H0[1]+16} {H0[0]-40} {H0[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    arm = (f'<path d="M {S[0]-14} {S[1]+22} C {S[0]+40} {S[1]+30} {S[0]+110} {S[1]+34} {S[0]+160} {S[1]+34} '
           f'L {S[0]+172} {S[1]+40} C {S[0]+176} {S[1]+52} {S[0]+164} {S[1]+56} {S[0]+154} {S[1]+52} '
           f'C {S[0]+104} {S[1]+48} {S[0]+44} {S[1]+46} {S[0]-12} {S[1]+40} Z" '
           f'fill="url(#{P}skinG)" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>')
    neck = neck4(P, stroke="none", pts=[(S[0]-18, S[1]-34), (S[0]-4, S[1]+2), (S[0]-46, S[1]+6), (S[0]-54, S[1]-30)], fill=f"url(#PskinG)")
    body = bench
    body += f'<ellipse cx="{H0[0]-30}" cy="{H0[1]+20}" rx="180" ry="12" fill="url(#{P}shadowG)"/>'
    body += arm
    body += pivot(S[0], S[1], A.cls("torso"), leg2 + torso + glute + shorts + leg)
    body += neck + head_side(P, 268, 420, 1.1, 1)
    body += arrow(H0[0] + 100, 540, H0[0] + 100, 440, P)
    return scene(P, body, "دفع الحوض برجل واحدة مع استقامة الجسم من الكتف إلى الركبة").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex04.svg", "w").write(build()); print("ok")
