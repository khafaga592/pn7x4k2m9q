import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 5
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.0, "cubic-bezier(.42,0,.58,1)")
    ANK = (470, 600); HIP = (470, 392); SH = (470, 232); L = 108
    pcts = [0, 12, 28, 44, 54, 70, 86, 100]
    prog = [0, .3, .75, 1, 1, .7, .3, 0]
    A.move("body", [(p, -24 * t) for p, t in zip(pcts, prog)])
    A.key("foot", [(p, -20 * t) for p, t in zip(pcts, prog)])
    A.fade("calf", [(0, .5), (28, .9), (44, 1), (54, 1), (86, .7), (100, .5)])
    k0 = ik(HIP, ANK, L, L, -1)
    leg = leg_chain(P, A, "leg", HIP, k0, ANK, foot=0, thigh_r=(34, 24), shin_r=(25, 12))
    calf = muscle(P, f"M {k0[0]-24} {k0[1]-4} C {k0[0]+2} {k0[1]-18} {ANK[0]-16} {ANK[1]-30} {ANK[0]-6} {ANK[1]-24} "
                      f"C {ANK[0]-18} {ANK[1]-6} {k0[0]-2} {k0[1]+8} {k0[0]-22} {k0[1]+6} Z", 1.0, A.cls("calf"))
    torso = torso_side(P, SH, HIP, 44, 34)
    shorts = (f'<path d="M {HIP[0]-42} {HIP[1]-46} C {HIP[0]-6} {HIP[1]-54} {HIP[0]+28} {HIP[1]-40} {HIP[0]+36} {HIP[1]-18} '
              f'L {HIP[0]+30} {HIP[1]+20} C {HIP[0]} {HIP[1]+28} {HIP[0]-28} {HIP[1]+16} {HIP[0]-40} {HIP[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    arm = arm_chain(P, A, "arm", SH, (SH[0] + 18, SH[1] + 88), (SH[0] + 26, SH[1] + 176), hand="fist")
    neck = neck4(P, stroke="none", pts=[(SH[0]-16, SH[1]-30), (SH[0]-2, SH[1]+4), (SH[0]-40, SH[1]+8), (SH[0]-50, SH[1]-28)], fill=f"url(#PskinG)")
    body = f'<ellipse cx="480" cy="614" rx="150" ry="8" fill="url(#{P}shadowG)"/>'
    body += pivot(0, 0, A.cls("body"), leg + torso + calf + shorts + arm + neck + head_side(P, SH[0] + 4, SH[1] - 84, 1.05, 1))
    body += line(600, 590, 600, 500, "#4c5c61", 2.0, f"{P}arr")
    body += line(250, 560, 360, 560, "#2f383a", 1.4, None, "8,7").replace('stroke-width="1.4"', 'stroke-width="1.4" stroke-opacity="0.5"')
    return scene(P, body, "رفع السمانة برجل واحدة على مشط القدم مع بقاء الركبة ممتدة").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex05.svg", "w").write(build()); print("ok")
