import sys, math
sys.path.insert(0, '/workspace/pelvic/gen')
from lib import *
NUM = 11
P = f"e{NUM}-"

def build():
    A = Anim(NUM, 3.4, "cubic-bezier(.42,0,.58,1)")
    pcts = [0, 14, 30, 46, 56, 70, 86, 100]
    prog = [0, .4, .85, 1, 1, .7, .3, 0]
    A.move("head", [(p, -30 * t) for p, t in zip(pcts, prog)], "x")
    A.key("headr", [(p, -5 * t) for p, t in zip(pcts, prog)])
    A.fade("neckm", [(0, .45), (30, .9), (46, 1), (56, 1), (86, .6), (100, .45)])
    # one silhouette: neck rising out of the trapezius into the shoulders
    torso = (f'<path d="M 200 616 C 222 568 292 540 414 532 C 432 522 442 500 444 468 '
             f'L 444 424 L 516 424 L 516 468 C 518 500 528 522 546 532 '
             f'C 668 540 738 568 760 616 Z" '
             f'fill="url(#{P}tankG)" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
             f'<path d="M 430 528 C 446 512 470 502 480 500 C 490 502 514 512 530 528" fill="none" '
             f'stroke="{INK}" stroke-width="1.5" stroke-opacity="0.55" stroke-linejoin="round"/>'
             f'<path d="M 300 566 C 360 546 420 538 448 534" fill="none" stroke="#6e777a" stroke-width="1.2" stroke-opacity="0.45"/>'
             f'<path d="M 660 566 C 600 546 540 538 512 534" fill="none" stroke="#6e777a" stroke-width="1.2" stroke-opacity="0.45"/>')
    neckSkin = (f'<path d="M 450 430 L 450 498 C 450 514 458 524 480 526 C 502 524 510 514 510 498 L 510 430 Z" '
                f'fill="url(#{P}skinG)" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>'
                f'<path d="M 448 500 C 456 516 468 522 480 524 C 492 522 504 516 512 500" fill="none" '
                f'stroke="{INK}" stroke-width="1.5" stroke-opacity="0.45"/>')
    neckm = muscle(P, "M 448 520 C 456 492 466 470 478 458 C 474 488 468 512 462 534 Z", 0.9, A.cls("neckm"))
    body = f'<ellipse cx="480" cy="610" rx="240" ry="9" fill="url(#{P}shadowG)"/>'
    body += torso + neckSkin + neckm
    body += pivot(480, 460, A.cls("headr"), pivot(0, 0, A.cls("head"), head_side(P, 480, 396, 1.55, 1)))
    body += line(586, 330, 586, 470, "#2f383a", 1.4, None, "9,7").replace('stroke-width="1.4"', 'stroke-width="1.4" stroke-opacity="0.4"')
    body += arrow(620, 400, 556, 400, P)
    return scene(P, body, "سحب الذقن أفقياً للخلف حتى تصطف الأذن فوق الكتف").replace("</svg>", A.css() + "</svg>")

if __name__ == "__main__":
    open("/workspace/pelvic/gen/out/ex11.svg", "w").write(build()); print("ok")
