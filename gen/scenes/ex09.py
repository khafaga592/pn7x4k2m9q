import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 9
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 4.0, "cubic-bezier(.42,0,.58,1)")
    HIP = (476, 392); SH = (476, 236); ANK = (500, 600); ANK2 = (430, 600); L = 108
    pcts = [0, 14, 32, 48, 58, 74, 90, 100]
    prog = [0, .35, .8, 1, 1, .7, .25, 0]
    A.key("torso", [(p, -15 * t) for p, t in zip(pcts, prog)])
    A.key("armT", [(p, 12 * t) for p, t in zip(pcts, prog)])
    A.fade("ql", [(0, .5), (32, .9), (48, 1), (58, 1), (90, .6), (100, .5)])
    k0 = ik(HIP, ANK, L, L, -1)
    leg = leg_chain(P, A, "leg", HIP, k0, ANK, foot=-2, thigh_r=(34, 24), shin_r=(25, 12))
    leg2 = leg_chain(P, A, "leg2", (HIP[0] - 20, HIP[1]), ik((HIP[0] - 20, HIP[1]), ANK2, L, L, -1), ANK2, foot=-2, far=True,
                     thigh_r=(33, 23), shin_r=(24, 11))
    torso = torso_side(P, SH, HIP, 46, 36)
    ql = muscle(P, f"M {HIP[0]+6} {HIP[1]-40} C {HIP[0]+26} {HIP[1]-52} {SH[0]+26} {SH[1]+40} {SH[0]+22} {SH[1]+70} "
                   f"C {SH[0]+4} {SH[1]+64} {HIP[0]-8} {HIP[1]-6} {HIP[0]-10} {HIP[1]-30} Z", 1.0, A.cls("ql"))
    shorts = (f'<path d="M {HIP[0]-44} {HIP[1]-46} C {HIP[0]-8} {HIP[1]-54} {HIP[0]+26} {HIP[1]-40} {HIP[0]+34} {HIP[1]-18} '
              f'L {HIP[0]+28} {HIP[1]+20} C {HIP[0]-2} {HIP[1]+28} {HIP[0]-30} {HIP[1]+16} {HIP[0]-42} {HIP[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    arm = arm_chain(P, A, "armT", SH, (SH[0] - 6, SH[1] - 92), (SH[0] - 34, SH[1] - 178), hand="open")
    arm2 = arm_chain(P, A, "arm2", (SH[0] - 10, SH[1] + 6), (SH[0] - 24, SH[1] + 96), (SH[0] - 18, SH[1] + 180), hand="open", far=True)
    neck = neck4(P, stroke="none", pts=[(SH[0]-16, SH[1]-30), (SH[0]-2, SH[1]+4), (SH[0]-40, SH[1]+8), (SH[0]-50, SH[1]-28)], fill=f"url(#PskinG)")
    body = f'<ellipse cx="470" cy="612" rx="200" ry="9" fill="url(#{P}shadowG)"/>'
    body += leg2 + leg + shorts
    body += pivot(HIP[0], HIP[1], A.cls("torso"), torso + ql + arm + neck + head_side(P, SH[0] - 2, SH[1] - 84, 1.05, 1))
    body += arm2
    body += line(360, 200, 360, 600, "#2f383a", 1.3, None, "8,7").replace('stroke-width="1.3"', 'stroke-width="1.3" stroke-opacity="0.45"')
    body += arrow(430, 250, 330, 250, P, teal=True)
    return scene(P, body, "إطالة العضلة المربعة القطنية بميل جانبي نقي والذراع ممدودة فوق الرأس").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex09.svg", "w").write(build()); print("ok")
