import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 18
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.8, "cubic-bezier(.42,0,.58,1)")
    # quadruped facing right: hip at left, shoulder at right
    HIP = (330, 452); SH = (600, 448)
    pcts = [0, 10, 22, 34, 46, 54, 66, 78, 90, 100]
    amt = [0, .15, .45, .8, 1, 1, .8, .45, .15, 0]
    A.key("arm", [(p, 82 * a) for p, a in zip(pcts, amt)])
    A.key("arm-fore", [(p, -6 * a) for p, a in zip(pcts, amt)])
    A.key("leg", [(p, -78 * a) for p, a in zip(pcts, amt)])
    A.key("leg-shin", [(p, 8 * a) for p, a in zip(pcts, amt)])
    A.key("leg-foot", [(p, -14 * a) for p, a in zip(pcts, amt)])
    A.fade("glute", [(0, .45), (22, .8), (46, 1), (54, 1), (78, .8), (100, .45)])

    # extended poses (base drawing)
    sh_m = (600, 448); el_m = (700, 452); wr_m = (800, 456)
    hip_m = (330, 452); kn_m = (240, 452); an_m = (150, 450)
    # supporting arm / leg (static, behind)
    sh_s = (586, 456); el_s = (592, 522); wr_s = (590, 574)
    hip_s = (316, 460); kn_s = (300, 520); an_s = (318, 570)

    torso = torso_side(P, SH, HIP, 44, 38)
    torso += shade(f"M {HIP[0]+20} {HIP[1]-34} C {HIP[0]+90} {HIP[1]-40} {SH[0]-60} {SH[1]-38} {SH[0]-20} {SH[1]-30}", op=.4)
    shorts = (f'<path d="M {HIP[0]-30} {HIP[1]-40} C {HIP[0]+4} {HIP[1]-46} {HIP[0]+30} {HIP[1]-32} {HIP[0]+34} {HIP[1]-10} '
              f'L {HIP[0]+26} {HIP[1]+18} C {HIP[0]-2} {HIP[1]+24} {HIP[0]-28} {HIP[1]+12} {HIP[0]-34} {HIP[1]-8} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    glute = muscle(P, f"M {HIP[0]-40} {HIP[1]-34} C {HIP[0]-14} {HIP[1]-50} {HIP[0]+16} {HIP[1]-40} {HIP[0]+20} {HIP[1]-14} "
                      f"C {HIP[0]+10} {HIP[1]+6} {HIP[0]-16} {HIP[1]+8} {HIP[0]-32} {HIP[1]-2} Z", 1.0, A.cls("glute"))
    side_core = muscle(P, f"M {HIP[0]+34} {HIP[1]-26} C {HIP[0]+80} {HIP[1]-34} {SH[0]-46} {SH[1]-30} {SH[0]-16} {SH[1]-18} "
                          f"C {SH[0]-20} {SH[1]+4} {HIP[0]+90} {SH[1]+8} {HIP[0]+36} {HIP[1]+4} Z", 0.55)

    arm_ext = arm_chain(P, A, "arm", sh_m, el_m, wr_m, hand="open", up_r=(21, 15), fo_r=(15, 10))
    leg_ext = leg_chain(P, A, "leg", hip_m, kn_m, an_m, foot=0, thigh_r=(36, 25), shin_r=(25, 12))
    arm_sup = arm_chain(P, A, "sup", sh_s, el_s, wr_s, hand="open", far=True)
    leg_sup = leg_chain(P, A, "sup2", hip_s, kn_s, an_s, foot=-10, far=True, thigh_r=(36, 25), shin_r=(25, 12))

    neck = neck4(P, stroke="none", pts=[(SH[0]-6, SH[1]-38), (SH[0]+16, SH[1]-8), (SH[0]-6, SH[1]+16), (SH[0]-34, SH[1]-12)], fill=f"url(#PskinG)")
    body = mat(P, 560, 90, 880)
    body += f'<ellipse cx="450" cy="578" rx="230" ry="13" fill="url(#{P}shadowG)"/>'
    body += arm_sup + leg_sup
    body += torso + glute + side_core + shorts
    body += leg_ext + arm_ext
    body += neck + head_side(P, 648, 414, 1.15, 1)
    body += line(150, 452, 800, 456, "#2f383a", 1.4, None, "9,7").replace('stroke-width="1.4"', 'stroke-width="1.4" stroke-opacity="0.5"')
    body += arrow(770, 430, 840, 430, P, teal=True)
    body += arrow(180, 430, 110, 430, P, teal=True)
    return scene(P, body, "التوازن الرباعي المتعاكس بظهر مستقيم كالطاولة مع مد الذراع والرجل المتعاكستين").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex18.svg", "w").write(build()); print("ok")
