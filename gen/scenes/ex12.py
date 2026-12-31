import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 12
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.4, "cubic-bezier(.42,0,.58,1)")
    pcts = [0, 14, 30, 46, 58, 72, 88, 100]
    prog = [0, .35, .8, 1, 1, .7, .28, 0]
    A.move("head", [(p, -10 * t) for p, t in zip(pcts, prog)])
    A.key("headr", [(p, -8 * t) for p, t in zip(pcts, prog)])
    A.fade("neckm", [(0, .45), (30, .9), (46, 1), (58, 1), (88, .6), (100, .45)])
    body = mat(P, 560, 90, 880)
    body += f'<ellipse cx="520" cy="576" rx="330" ry="12" fill="url(#{P}shadowG)"/>'
    body += (f'<path d="M 528 538 C 570 516 650 508 820 516 L 826 560 C 720 558 640 566 534 562 Z" '
             f'fill="url(#{P}tankG)" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>')
    body += neck4(P, stroke="none", pts=[(446, 500), (536, 512), (546, 560), (446, 562)], fill=f"url(#{P}skinG)", r=12)
    body += (f'<path d="M 534 540 C 552 528 570 522 590 520" fill="none" stroke="{INK}" stroke-width="1.5" stroke-opacity="0.45"/>')
    body += muscle(P, "M 500 534 C 524 522 556 520 582 528 C 564 546 528 552 504 550 Z", 0.85, A.cls("neckm"))
    # arm lying along the side of the body, giving the torso a readable shoulder
    body += (f'<path d="M 552 536 C 600 528 680 528 742 534 L 744 552 C 682 548 602 550 554 556 Z" '
             f'fill="url(#{P}skinG)" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>')
    body += (f'<path d="M 738 534 C 752 532 762 540 760 550 C 758 558 748 558 742 554 Z" '
             f'fill="url(#{P}skinG)" stroke="{INK}" stroke-width="1.4"/>')
    body += pivot(500, 552, A.cls("headr"), pivot(0, 0, A.cls("head"),
                  f'<g transform="rotate(-64 432 508)">{head_side(P, 432, 508, 1.55, 1)}</g>'))
    body += f'<path d="M 400 566 L 440 566" stroke="#4c5c61" stroke-width="1.6" stroke-dasharray="4,4"/>'
    body += arrow(350, 520, 350, 452, P, teal=True)
    return scene(P, body, "تثبيت العضلات العميقة للرقبة برفع الرأس سنتيمتراً واحداً فقط").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex12.svg", "w").write(build()); print("ok")
