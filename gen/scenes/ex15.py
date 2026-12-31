import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 15
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.6, "cubic-bezier(.42,0,.58,1)")
    S = (352, 514); H0 = (566, 512); H1 = (542, 415); AN = (726, 538); L1 = L2 = 131
    pcts = [0, 8, 18, 28, 36, 54, 72, 84, 93, 100]
    TA = norm(ang(S, H1) - ang(S, H0))
    taus = [0, .08, .18, .3, .4, .4, .3, .18, .08, 0]
    taus = [TA * t for t in taus]
    k0 = ik(H0, AN, L1, L2, -1); ta0 = ang(H0, k0); sa0 = ang(k0, AN)
    kt, ks, kf = [], [], []
    for pct, tau in zip(pcts, taus):
        hip = rot_about(H0, S, tau)
        knee = ik(hip, AN, L1, L2, -1)
        ta, sa = ang(hip, knee), ang(knee, AN)
        kt.append((pct, norm(ta - tau - ta0)))
        ks.append((pct, norm(sa - sa0) - norm(ta - ta0)))
        kf.append((pct, -norm(sa - sa0)))
    A.key("torso", list(zip(pcts, taus)))
    for n in ("leg", "far"):
        A.key(n, kt); A.key(n + "-shin", ks); A.key(n + "-foot", kf)
    A.fade("glute", [(0, .4), (28, .85), (36, 1), (54, 1), (72, .8), (93, .45), (100, .4)])

    torso = torso_side(P, S, H0, 46, 38)
    torso += shade(f"M {S[0]+10} {S[1]+34} C {S[0]+60} {S[1]+40} {H0[0]-30} {H0[1]+16} {H0[0]-12} {H0[1]+12}", op=.45)
    glute = muscle(P, f"M {H0[0]-58} {H0[1]-14} C {H0[0]-52} {H0[1]-52} {H0[0]-14} {H0[1]-66} {H0[0]+16} {H0[1]-54} "
                      f"C {H0[0]+26} {H0[1]-30} {H0[0]+14} {H0[1]-6} {H0[0]-10} {H0[1]} "
                      f"C {H0[0]-28} {H0[1]+4} {H0[0]-46} {H0[1]+2} {H0[0]-58} {H0[1]-14} Z", 1.0, A.cls("glute"))
    shorts = (f'<path d="M {H0[0]-40} {H0[1]-52} C {H0[0]-4} {H0[1]-58} {H0[0]+24} {H0[1]-44} {H0[0]+34} {H0[1]-24} '
              f'L {H0[0]+30} {H0[1]+16} C {H0[0]} {H0[1]+24} {H0[0]-30} {H0[1]+12} {H0[0]-42} {H0[1]-8} Z" '
              f'fill="url(#{P}shortsG)" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>')
    leg = leg_chain(P, A, "leg", H0, k0, AN, foot=-6, thigh_r=(38, 26), shin_r=(26, 12))
    far = leg_chain(P, A, "far", (H0[0]-18, H0[1]-10), (k0[0]-18, k0[1]-10), (AN[0]-18, AN[1]-10), foot=-6, far=True,
                    thigh_r=(36, 24), shin_r=(24, 11))
    arm = (f'<path d="M {S[0]-10} {S[1]+26} C {S[0]+56} {S[1]+40} {S[0]+140} {S[1]+46} {S[0]+196} {S[1]+46} '
           f'L {S[0]+206} {S[1]+52} C {S[0]+210} {S[1]+64} {S[0]+198} {S[1]+68} {S[0]+188} {S[1]+64} '
           f'C {S[0]+134} {S[1]+60} {S[0]+60} {S[1]+56} {S[0]-8} {S[1]+46} Z" '
           f'fill="url(#{P}skinG)" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>')
    hand = ell(S[0] + 210, S[1] + 58, 15, 10, f"url(#{P}skinG)")
    neck = neck4(P, stroke="none", pts=[(S[0]-18, S[1]-34), (S[0]-4, S[1]+6), (S[0]-46, S[1]+10), (S[0]-54, S[1]-30)], fill=f"url(#PskinG)")
    body = mat(P, 560, 90, 880)
    body += f'<ellipse cx="{H0[0]-20}" cy="{H0[1]+18}" rx="170" ry="13" fill="url(#{P}shadowG)"/>'
    body += arm + hand
    body += pivot(S[0], S[1], A.cls("torso"), far + torso + glute + shorts + leg)
    body += neck + head_side(P, 258, 512, 1.2, 1)
    body += arrow(H0[0] - 40, 500, H0[0] - 40, 386, P)
    body += line(S[0] + 6, S[1] + 34, AN[0] - 30, AN[1] - 26, "#2f383a", 1.4, None, "8,7").replace('stroke-width="1.4"', 'stroke-width="1.4" stroke-opacity="0.5"')
    return scene(P, body, "جسر المؤخرة مع رفع الحوض حتى استقامة الجسم من الكتف إلى الركبة").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex15.svg", "w").write(build()); print("ok")
