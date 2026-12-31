import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 6
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.6, "cubic-bezier(.42,0,.58,1)")
    SH = (348, 470); HIP = (566, 498); KN = (716, 542); EL = (300, 542); WR = (238, 552)
    pcts = [0, 12, 28, 42, 52, 64, 80, 92, 100]
    prog = [0, .25, .65, .95, 1, 1, .7, .3, 0]
    A.key("body", [(p, -9 * t) for p, t in zip(pcts, prog)])
    A.key("armU", [(p, 5 * t) for p, t in zip(pcts, prog)])
    A.fade("oblique", [(0, .45), (28, .85), (52, 1), (64, 1), (92, .6), (100, .45)])
    torso = torso_side(P, SH, HIP, 42, 32)
    oblique = muscle(P, f"M {SH[0]+10} {SH[1]-30} C {SH[0]+60} {SH[1]-24} {HIP[0]-30} {HIP[1]-30} {HIP[0]-6} {HIP[1]-22} "
                         f"C {HIP[0]-16} {HIP[1]-2} {SH[0]+50} {SH[1]+10} {SH[0]+14} {SH[1]+6} Z", 1.0, A.cls("oblique"))
    shorts = (f'<path d="M {HIP[0]-40} {HIP[1]-42} C {HIP[0]-6} {HIP[1]-50} {HIP[0]+26} {HIP[1]-36} {HIP[0]+34} {HIP[1]-14} '
              f'L {HIP[0]+28} {HIP[1]+22} C {HIP[0]-2} {HIP[1]+30} {HIP[0]-28} {HIP[1]+18} {HIP[0]-38} {HIP[1]-2} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    leg_t = leg_chain(P, A, "leg", HIP, KN, (730, 546), foot=-6, far=True, thigh_r=(32, 23), shin_r=(23, 11))
    leg_b = leg_chain(P, A, "legb", HIP, (KN[0] - 6, KN[1] - 18), (KN[0] + 30, KN[1] - 2), foot=-40, thigh_r=(32, 23), shin_r=(23, 11))
    arm_d = (f'<path d="M {SH[0]-6} {SH[1]+10} L {SH[0]-14} {SH[1]+86} C {SH[0]-16} {SH[1]+92} {SH[0]-30} {SH[1]+92} {SH[0]-32} {SH[1]+84} '
             f'L {SH[0]-30} {SH[1]+70} L {WR[0]+14} {WR[1]-6} L {WR[0]+8} {WR[1]+10} Z" '
             f'fill="url(#{P}skinG)" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>')
    arm_u = arm_chain(P, A, "armU", (SH[0] + 8, SH[1] - 6), (SH[0] + 26, SH[1] - 96), (SH[0] + 6, SH[1] - 184), hand="open", far=True)
    neck = neck4(P, stroke="none", pts=[(SH[0]-18, SH[1]-30), (SH[0]-2, SH[1]+4), (SH[0]-44, SH[1]+4), (SH[0]-52, SH[1]-26)], fill=f"url(#PskinG)")
    body = mat(P, 560, 90, 880)
    body += f'<ellipse cx="500" cy="574" rx="230" ry="12" fill="url(#{P}shadowG)"/>'
    body += arm_d + arm_u
    body += pivot(SH[0], SH[1], A.cls("body"), leg_t + leg_b + torso + oblique + shorts + neck + head_side(P, SH[0] - 66, SH[1] - 62, 1.05, 1))
    body += arrow(520, 480, 520, 400, P)
    return scene(P, body, "بلانك جانبي على الركبة مع رفع الحوض واستقامة الجسم").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex06.svg", "w").write(build()); print("ok")
