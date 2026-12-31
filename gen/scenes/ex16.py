import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 16
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.6, "cubic-bezier(.42,0,.58,1)")
    pcts = [0, 12, 28, 44, 54, 68, 84, 100]
    prog = [0, .3, .72, 1, 1, .68, .28, 0]
    A.key("leg", [(p, -30 * t) for p, t in zip(pcts, prog)])
    A.key("leg-shin", [(p, 30 * t) for p, t in zip(pcts, prog)])
    A.key("leg-foot", [(p, -6 * t) for p, t in zip(pcts, prog)])
    A.fade("gmed", [(0, .4), (28, .85), (44, 1), (54, 1), (84, .65), (100, .4)])
    HIP = (566, 500); KN = (692, 476); AN = (778, 512)
    torso = torso_side(P, (330, 486), HIP, 44, 34)
    gmed = muscle(P, f"M {HIP[0]-40} {HIP[1]-38} C {HIP[0]-14} {HIP[1]-56} {HIP[0]+20} {HIP[1]-46} {HIP[0]+24} {HIP[1]-20} "
                      f"C {HIP[0]+10} {HIP[1]+2} {HIP[0]-18} {HIP[1]+2} {HIP[0]-34} {HIP[1]-10} Z", 1.0, A.cls("gmed"))
    shorts = (f'<path d="M {HIP[0]-44} {HIP[1]-46} C {HIP[0]-8} {HIP[1]-54} {HIP[0]+26} {HIP[1]-40} {HIP[0]+34} {HIP[1]-18} '
              f'L {HIP[0]+28} {HIP[1]+20} C {HIP[0]-2} {HIP[1]+28} {HIP[0]-30} {HIP[1]+16} {HIP[0]-42} {HIP[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    leg_low = leg_chain(P, A, "low", (HIP[0], HIP[1]+16), (KN[0], KN[1]+22), (AN[0], AN[1]+14), foot=-6, far=True,
                        thigh_r=(32, 23), shin_r=(23, 11))
    leg_up = leg_chain(P, A, "leg", HIP, KN, AN, foot=-6, thigh_r=(34, 24), shin_r=(24, 11))
    arm = arm_chain(P, A, "arm", (300, 496), (390, 470), (500, 486), hand="open")
    neck = neck4(P, stroke="none", pts=[(322, 476), (336, 452), (372, 470), (356, 494)], fill=f"url(#{P}skinG)", r=7)
    body = mat(P, 560, 90, 880)
    body += f'<ellipse cx="520" cy="576" rx="320" ry="12" fill="url(#{P}shadowG)"/>'
    body += leg_low
    body += torso + gmed + shorts
    body += leg_up + arm
    body += neck + head_front(P, 268, 462, 1.05)
    body += arrow(700, 420, 700, 340, P, teal=True)
    return scene(P, body, "فتح الركبة الجانبي مع ثبات الحوض عمودياً دون التفاف").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex16.svg", "w").write(build()); print("ok")
