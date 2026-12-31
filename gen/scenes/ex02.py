import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 2
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.8, "cubic-bezier(.42,0,.58,1)")
    HIP0 = (486, 424); SH = (492, 262); ANF = (588, 598); ANB = (376, 600); L = 108
    pcts = [0, 10, 24, 38, 48, 58, 72, 86, 100]
    prog = [0, .18, .5, .85, 1, 1, .8, .35, 0]
    A.move("body", [(p, 46 * t) for p, t in zip(pcts, prog)])
    A.move("bodyx", [(p, 10 * t) for p, t in zip(pcts, prog)], "x")
    kf_, kb_ = [], []
    k0f = ik(HIP0, ANF, L, L, -1); t0f = ang(HIP0, k0f); s0f = ang(k0f, ANF)
    k0b = ik(HIP0, ANB, L, L, 1); t0b = ang(HIP0, k0b); s0b = ang(k0b, ANB)
    for p, t in zip(pcts, prog):
        hip = (HIP0[0] + 10 * t, HIP0[1] + 46 * t)
        kf = ik(hip, ANF, L, L, -1); tf, sf = ang(hip, kf), ang(kf, ANF)
        kb = ik(hip, ANB, L, L, 1); tb, sb = ang(hip, kb), ang(kb, ANB)
        kf_.append((p, norm(tf - t0f))); 
        kb_.append((p, norm(tb - t0b)))
        A.groups.append((f"leg-shin", [(p, norm(sf - s0f) - norm(tf - t0f))]))
        A.groups.append((f"leg-foot", [(p, -norm(sf - s0f))]))
        A.groups.append((f"legb-shin", [(p, norm(sb - s0b) - norm(tb - t0b))]))
        A.groups.append((f"legb-foot", [(p, -norm(sb - s0b) + 8 * t)]))
    # merge duplicate-key entries
    merged = {}
    for item in A.groups:
        merged.setdefault(item[0], []).append(item[1][0])
    A.groups = [(k, v) for k, v in merged.items()] + [("leg", kf_), ("legb", kb_)]
    A.fade("glute", [(0, .45), (24, .85), (48, 1), (58, 1), (86, .7), (100, .45)])

    k0f = ik(HIP0, ANF, L, L, -1); k0b = ik(HIP0, ANB, L, L, 1)
    leg_f = leg_chain(P, A, "leg", HIP0, k0f, ANF, foot=-2, thigh_r=(32, 23), shin_r=(23, 11))
    leg_b = leg_chain(P, A, "legb", HIP0, k0b, ANB, foot=-34, far=True, thigh_r=(31, 22), shin_r=(22, 11))
    torso = torso_side(P, SH, HIP0, 46, 36)
    torso += shade(f"M {SH[0]+10} {SH[1]+34} C {SH[0]+46} {SH[1]+44} {HIP0[0]-20} {HIP0[1]-12} {HIP0[0]-4} {HIP0[1]-18}", op=.4)
    glute = muscle(P, f"M {HIP0[0]-46} {HIP0[1]-26} C {HIP0[0]-22} {HIP0[1]-48} {HIP0[0]+14} {HIP0[1]-40} {HIP0[0]+20} {HIP0[1]-14} "
                      f"C {HIP0[0]+6} {HIP0[1]+10} {HIP0[0]-24} {HIP0[1]+10} {HIP0[0]-40} {HIP0[1]-2} Z", 1.0, A.cls("glute"))
    shorts = (f'<path d="M {HIP0[0]-44} {HIP0[1]-46} C {HIP0[0]-6} {HIP0[1]-54} {HIP0[0]+30} {HIP0[1]-40} {HIP0[0]+38} {HIP0[1]-18} '
              f'L {HIP0[0]+34} {HIP0[1]+22} C {HIP0[0]+2} {HIP0[1]+32} {HIP0[0]-28} {HIP0[1]+18} {HIP0[0]-40} {HIP0[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    arm = arm_chain(P, A, "arm", SH, (SH[0] + 26, SH[1] + 86), (SH[0] + 40, SH[1] + 170), hand="fist")
    neck = neck4(P, stroke="none", pts=[(SH[0]-16, SH[1]-30), (SH[0]-2, SH[1]+4), (SH[0]-40, SH[1]+8), (SH[0]-50, SH[1]-28)], fill=f"url(#PskinG)")
    body = f'<ellipse cx="480" cy="606" rx="230" ry="10" fill="url(#{P}shadowG)"/>'
    body += pivot(0, 0, A.cls("body"), pivot(0, 0, A.cls("bodyx"),
                 leg_b + leg_f + torso + glute + shorts + arm + neck + head_side(P, SH[0] + 4, SH[1] - 84, 1.05, 1)))
    body += arrow(660, 470, 660, 386, P)
    return scene(P, body, "السكوات المنفصل بنزول عمودي والركبة الأمامية فوق مشط القدم").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex02.svg", "w").write(build()); print("ok")
