import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 14
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 4.0, "cubic-bezier(.42,0,.58,1)")
    RC = (466, 506)
    pcts = [0, 14, 32, 48, 58, 74, 90, 100]
    prog = [0, .35, .8, 1, 1, .7, .28, 0]
    A.key("torso", [(p, -10 * t) for p, t in zip(pcts, prog)])
    A.fade("thor", [(0, .45), (32, .9), (48, 1), (58, 1), (90, .6), (100, .45)])
    roller = (f'<ellipse cx="{RC[0]}" cy="{RC[1]+30}" rx="46" ry="46" fill="url(#{P}rollerG)" stroke="{INK}" stroke-width="1.7"/>'
              f'<ellipse cx="{RC[0]-16}" cy="{RC[1]+18}" rx="12" ry="30" fill="#6f7a7e" opacity="0.35"/>')
    HIP = (706, 540); KN = (800, 462); AN = (862, 540)
    leg = leg_chain(P, A, "leg", HIP, KN, AN, foot=-8, thigh_r=(34, 24), shin_r=(24, 11))
    leg2 = leg_chain(P, A, "leg2", (HIP[0]-14, HIP[1]-6), (KN[0]-14, KN[1]-8), (AN[0]-16, AN[1]-4), foot=-8, far=True,
                     thigh_r=(33, 23), shin_r=(23, 11))
    shorts = (f'<path d="M {HIP[0]-46} {HIP[1]-44} C {HIP[0]-10} {HIP[1]-54} {HIP[0]+24} {HIP[1]-40} {HIP[0]+32} {HIP[1]-18} '
              f'L {HIP[0]+26} {HIP[1]+20} C {HIP[0]-4} {HIP[1]+28} {HIP[0]-32} {HIP[1]+16} {HIP[0]-44} {HIP[1]-4} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    torso = torso_side(P, RC, HIP, 46, 36)
    thor = muscle(P, f"M {RC[0]-10} {RC[1]-38} C {RC[0]+40} {RC[1]-46} {HIP[0]-60} {HIP[1]-52} {HIP[0]-20} {HIP[1]-38} "
                      f"C {HIP[0]-30} {HIP[1]-14} {RC[0]+30} {RC[1]-6} {RC[0]-6} {RC[1]-10} Z", 0.95, A.cls("thor"))
    arm = arm_chain(P, A, "arm", (RC[0]-30, RC[1]-18), (RC[0]-10, RC[1]-110), (RC[0]-40, RC[1]-190), hand="open")
    neck = neck4(P, stroke="none", pts=[(RC[0]-46, RC[1]-46), (RC[0]-16, RC[1]-16), (RC[0]-40, RC[1]+14), (RC[0]-72, RC[1]-20)], fill=f"url(#PskinG)")
    body = mat(P, 560, 90, 880)
    body += f'<ellipse cx="560" cy="576" rx="330" ry="12" fill="url(#{P}shadowG)"/>'
    body += roller
    body += leg2 + leg + shorts
    body += pivot(RC[0], RC[1], A.cls("torso"), torso + thor + arm + neck + head_side(P, RC[0] - 108, RC[1] - 96, 1.1, -1))
    body += arrow(RC[0] - 60, RC[1] - 150, RC[0] - 40, RC[1] - 220, P)
    return scene(P, body, "فرد الفقرات الصدرية على أسطوانة الفوم مع ثبات الحوض وأسفل الظهر").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex14.svg", "w").write(build()); print("ok")
