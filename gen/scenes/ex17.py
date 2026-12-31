import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 17
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.8, "cubic-bezier(.42,0,.58,1)")
    S = (356, 512); H = (556, 520)
    pcts = [0, 10, 22, 34, 46, 54, 66, 78, 90, 100]
    # 0 = tucked (start), 1 = extended
    amt = [0, .15, .45, .8, 1, 1, .8, .45, .15, 0]
    A.key("arm", [(p, -46 * a) for p, a in zip(pcts, amt)])
    A.key("arm-fore", [(p, 6 * a) for p, a in zip(pcts, amt)])
    A.key("leg", [(p, 34 * a) for p, a in zip(pcts, amt)])
    A.key("leg-shin", [(p, 42 * a) for p, a in zip(pcts, amt)])
    A.key("leg-foot", [(p, -20 * a) for p, a in zip(pcts, amt)])
    A.fade("core", [(0, .55), (22, .8), (46, 1), (54, 1), (78, .8), (100, .55)])

    # tucked poses
    sh_m = (372, 508)                      # moving (right) shoulder
    el_m = (368, 412); wr_m = (372, 316)   # arm straight up
    sh_s = (338, 514); el_s = (334, 420); wr_s = (338, 326)   # other arm also vertical
    hip_m = (556, 520); kn_m = (556, 424); an_m = (652, 424)  # 90/90 tabletop
    hip_s = (540, 526); kn_s = (540, 434); an_s = (634, 434)

    torso = torso_side(P, S, H, 46, 38)
    core = muscle(P, f"M {S[0]+58} {S[1]-6} C {S[0]+78} {S[1]-26} {H[0]-18} {H[1]-30} {H[0]+2} {H[1]-14} "
                      f"C {H[0]+4} {H[1]+6} {H[0]-30} {H[1]+14} {S[0]+76} {S[1]+14} "
                      f"C {S[0]+58} {S[1]+12} {S[0]+54} {S[1]+4} {S[0]+58} {S[1]-6} Z", 1.0, A.cls("core"))
    shorts = (f'<path d="M {H[0]-34} {H[1]-44} C {H[0]+2} {H[1]-50} {H[0]+30} {H[1]-36} {H[0]+36} {H[1]-14} '
              f'L {H[0]+30} {H[1]+18} C {H[0]} {H[1]+26} {H[0]-28} {H[1]+14} {H[0]-36} {H[1]-8} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    leg_s = leg_chain(P, A, "leg", hip_m, kn_m, an_m, foot=-30, thigh_r=(36, 25), shin_r=(25, 12))
    leg_still = leg_chain(P, A, "still", hip_s, kn_s, an_s, foot=-8, far=True, thigh_r=(36, 25), shin_r=(25, 12))
    arm_m = arm_chain(P, A, "arm", sh_m, el_m, wr_m, hand="open")
    arm_s = arm_chain(P, A, "armstill", sh_s, el_s, wr_s, hand="open", far=True)
    neck = neck4(P, stroke="none", pts=[(S[0]-14, S[1]-36), (S[0]-2, S[1]+2), (S[0]-40, S[1]+8), (S[0]-50, S[1]-30)], fill=f"url(#PskinG)")
    body = mat(P, 560, 90, 880)
    body += f'<ellipse cx="{H[0]-40}" cy="{H[1]+18}" rx="190" ry="13" fill="url(#{P}shadowG)"/>'
    body += arm_s + leg_still
    body += torso + core + shorts
    body += leg_s + arm_m
    body += neck + head_side(P, 288, 512, 1.2, 1)
    body += line(S[0] + 4, S[1] + 40, H[0] + 40, H[1] + 40, "#2f383a", 1.4, None, "8,7").replace('stroke-width="1.4"', 'stroke-width="1.4" stroke-opacity="0.55"')
    body += arrow(700, 480, 700, 400, P, teal=True)
    body += arrow(300, 300, 300, 220, P, teal=True)
    return scene(P, body, "تثبيت الحوض مع مد الذراع والرجل المتعاكستين مع بقاء أسفل الظهر ملتصقاً").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex17.svg", "w").write(build()); print("ok")
