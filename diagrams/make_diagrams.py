#!/usr/bin/python3
"""48V_Supply2 plan drawings (SVG). Run: /usr/bin/python3 diagrams/make_diagrams.py
Writes diagrams/block.svg, power_stage.svg, control.svg, timing.svg (placement/outline are drawn by
pcb/gen/plan_view.py once the footprints exist).
Part names live in PN so that a part change is one edit here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from svglib import Svg, C, res, cap, ind, gnd, mosfet, tag, dim  # noqa: E402

PN = dict(
    ctrl='LM5046', qpri='4x BSC016N06NS 60 V', qsr='4x BSC074N15NS5 150 V', sr_drv='2x UCC21222 (isolated)',
    t1='T1 PL300-103L', lo='Lo 33 uH SER2918H', l2='L4 0.56 uH', ct='CT PA1005 1:100',
    vccbuck='LM5017 -> VCC12', secbuck='LM5017 -> VB12', fuse='F1 25 A', ideal='LM74700',
    jin='J1 XT60', jout='J2 XT30',
)


def block():
    s = Svg(1240, 590, 'Block diagram 48V_Supply2')
    s.text(20, 30, '48V_Supply2: block diagram (20–32 V → 53 V / 4.8 A, isolated PSFB)', 16, weight='bold')
    s.text(20, 50, 'Power path left to right; primary side left of the isolation barrier, secondary right. '
                   'Not to scale.', 11.5, fill='muted')
    y, h = 80, 104
    bx = [(20, 110, PN['jin'], ['20–32 V in', 'hand-fit'], 'ext', True),
          (150, 130, 'Input protection', [PN['fuse'], 'SMCJ33CA TVS', PN['ideal'] + ' + Q9'], 'pwr', False),
          (300, 120, 'Input caps', ['2×220 µF 50 V poly', '8× 10 µF 1210'], 'pwr', False),
          (440, 150, 'Full bridge Q1–Q4', [PN['qpri'], 'ZVS, 208 kHz/leg', PN['ct'] + ' in series'], 'pwr', False),
          (610, 110, PN['t1'], ['reverse: 2 : 7', 'Lm ≈ 17.6 µH'], 'pwr', True),
          (745, 150, 'Sync. rectifier Q5–Q8', ['full bridge', PN['qsr'], 'RC dampers + RCD clamp'], 'pwr', False),
          (915, 130, 'Output filter', [PN['lo'], '2×100 µF 80 V + 6×2.2 µF', PN['l2'] + ' + 100 µF'], 'pwr', False),
          (1065, 150, PN['jout'] + ' 53 V', ['4.8 A, < 50 mVpp', 'SMBJ58A', 'hand-fit'], 'ext', True)]
    for x, w, t, lines, kind, hand in bx:
        s.box(x, y, w, h, t, lines, kind=kind, hand=hand)
    for x1, x2 in ((130, 150), (280, 300), (420, 440), (590, 610), (720, 745), (895, 915), (1045, 1065)):
        s.line([(x1, y + h / 2), (x2, y + h / 2)], 'pwr', 4, arrow=True)
    # isolation barrier
    bxx = 665
    for ya, yb in ((70, 80), (184, 410), (480, 580)):
        s.line([(bxx, ya), (bxx, yb)], 'warn', 2, dash='8 5')
    s.text(bxx - 12, 66, '← primary (PGND)', 11, 'end', 'bold', fill='warn')
    s.text(bxx + 12, 66, 'secondary (SGND) →', 11, 'start', 'bold', fill='warn')
    s.text(bxx, 50, 'isolation barrier ≥ 1.5 kVAC', 11, 'middle', fill='warn')
    # control row
    yc, hc = 290, 118
    s.box(150, yc, 150, 80, PN['vccbuck'], ['12.3 V, from VIN', 'VCC + bridge gates'], kind='ana')
    s.box(360, yc - 10, 220, hc + 20, PN['ctrl'] + ' PSFB controller',
          ['HO1/LO1/HO2/LO2 → bridge', 'CS ← CT, RAMP + slope', 'UVLO 18.5/17.6 V, OVP 35 V',
           'hiccup OCP (RES), SS, SSSR', 'SR1/SR2 → isolator'], kind='dig')
    s.box(590, yc + 120, 150, 70, 'SR1 / SR2', ['5 V logic', 'into UCC21222 inputs'], kind='dig')
    s.box(760, yc - 10, 160, 90, PN['sr_drv'], ['3 kVrms, outputs overlap', 'bootstrap high side']
          , kind='dig')
    s.box(950, yc - 10, 150, 90, PN['secbuck'], ['12.3 V from VO1', '~45 mA, UVLO 21 V'], kind='ana')
    s.box(760, yc + 110, 160, 90, 'Feedback', ['CJ431 type 2', 'LTV-217 → COMP', 'VO1 = 53.0 V'], kind='ana')
    s.box(950, yc + 110, 150, 90, 'Output OVP', ['CJ431 at 57.4 V', 'LTV-217 → OVP pin', 'from VO1'], kind='ana')
    # control wires
    s.line([(225, y + h), (225, yc)], 'ana', 1.8, arrow=True)              # VIN -> vcc buck
    s.line([(300, yc + 40), (360, yc + 40)], 'ana', 1.8, arrow=True)      # VCC -> ctrl
    s.line([(515, yc - 10), (515, y + h)], 'dig', 1.8, dash='6 4', arrow=True)   # gates
    s.text(522, yc - 30, 'gates', 10.5, fill='dig')
    s.line([(470, y + h), (470, yc - 10)], 'ana', 1.8, arrow=True)       # CT -> CS
    s.text(462, yc - 30, 'CS', 10.5, 'end', fill='ana')
    s.line([(560, yc + 128), (560, yc + 155), (590, yc + 155)], 'dig', 1.8, dash='6 4', arrow=True)
    s.line([(740, yc + 155), (748, yc + 155), (748, yc + 35), (760, yc + 35)], 'dig', 1.8, dash='6 4', arrow=True)
    s.line([(840, yc - 10), (840, y + h)], 'dig', 1.8, dash='6 4', arrow=True)   # SR gates
    s.line([(1025, y + h), (1025, yc - 10)], 'ana', 1.8, arrow=True)     # VOUT -> sec buck
    s.line([(950, yc + 35), (920, yc + 35)], 'ana', 1.8, arrow=True)     # bias -> drivers
    s.line([(1000, yc + 80), (1000, yc + 100), (880, yc + 100), (880, yc + 110)], 'ana', 1.8, arrow=True)
    s.line([(840, yc + 200), (840, yc + 215), (520, yc + 215), (520, yc + 128)], 'ana', 1.8, arrow=True)
    s.text(760, yc + 210, 'opto (COMP)', 10.5, 'middle', fill='ana')
    s.line([(1025, yc + 200), (1025, yc + 250), (420, yc + 250), (420, yc + 128)], 'warn', 1.8, arrow=True)
    s.text(860, yc + 245, 'opto (OVP pin): output over-voltage → shut down, restart', 10.5, 'middle', fill='warn')
    s.legend_item(20, 480, ('line', 'pwr', None, 4), 'power')
    s.legend_item(20, 505, ('line', 'dig', '6 4', 1.8), 'gate / timing')
    s.legend_item(20, 530, ('line', 'ana', None, 1.8), 'sense / bias')
    s.legend_item(160, 480, ('box', 'ext_bg', 'hand', '6 3'), 'hand-fit')
    s.save(os.path.join(HERE, 'block.svg'))


def power_stage():
    s = Svg(1240, 520, 'Power stage 48V_Supply2')
    s.text(20, 30, 'Power stage (schematic level): PSFB bridge, CT, PL300 in reverse, full-bridge synchronous rectifier, '
                   'output filter', 15, weight='bold')
    s.text(20, 50, 'Not to scale. Hot loops: (1) input MLCC → Q1/Q2, Q3/Q4 → PGND; (2) SR legs → VRECT/SGND. '
                   'Isolation barrier through T1 (dashed).', 11.5, fill='muted')
    yv, yg = 100, 400
    s.text(30, yv - 8, 'VIN 20–32 V', 12, weight='bold', fill='pwr')
    s.line([(30, yv), (420, yv)], 'pwr', 2.4)
    s.line([(30, yg), (420, yg)], 'gnd', 2.4)
    s.text(30, yg + 20, 'PGND', 12, weight='bold')
    cap(s, 80, yv, 80, yg, 'pwr'); s.text(92, 250, 'C1, C2 220 µF', 11, fill='muted'); s.text(92, 265, 'C4–C11 8×10 µF', 11, fill='muted')
    for x, lab in ((200, 'leg 1'), (330, 'leg 2')):
        mosfet(s, x - 10, 180, 'N', col='pwr'); mosfet(s, x - 10, 320, 'N', col='pwr')
        s.line([(x, yv), (x, 150)], 'pwr', 2.2); s.line([(x, 210), (x, 290)], 'pwr', 2.2)
        s.line([(x, 350), (x, yg)], 'pwr', 2.2)
        s.text(x - 52, 186, 'Q1' if x == 200 else 'Q3', 11, fill='muted'); s.text(x - 52, 326, 'Q2' if x == 200 else 'Q4', 11, fill='muted')
        s.dot(x, 250)
        s.text(x + 8, 245, 'HS1' if x == 200 else 'HS2', 11, weight='bold', fill='pwr')
    # CT in series HS1 -> T1.7, HS2 -> T1.9
    s.line([(200, 250), (250, 250), (250, 230), (450, 230)], 'pwr', 2.2)
    s.rect(380, 218, 30, 24, stroke='ana', fill='ana_bg', sw=1.4, rx=3); s.text(395, 212, 'CT 1:100', 10.5, 'middle', fill='ana')
    s.line([(330, 250), (330, 270), (450, 270)], 'pwr', 2.2)
    # T1
    s.rect(450, 180, 120, 140, stroke='pwr', fill='pwr_bg', sw=1.6, rx=6)
    s.text(510, 172, 'T1 PL300-103L', 12, 'middle', weight='bold')
    s.text(470, 236, '7', 11, fill='muted'); s.text(470, 276, '9', 11, fill='muted')
    s.text(460, 312, '2 T', 10, fill='muted')
    s.text(545, 236, '2+3', 11, 'end', fill='muted'); s.text(545, 276, '4+5', 11, 'end', fill='muted')
    s.text(562, 312, '7 T', 10, 'end', fill='muted')
    s.dot(700, 230); s.dot(820, 270)
    s.text(705, 262, 'no connection (crossing)', 9, fill='faint')
    s.line([(510, 70), (510, 500)], 'warn', 2, dash='8 5')
    s.text(512, 495, 'isolation 1500 Vrms', 10.5, fill='warn')
    # secondary
    s.line([(570, 230), (700, 230)], 'pwr', 2.2); s.line([(570, 270), (820, 270)], 'pwr', 2.2)
    s.text(605, 222, 'SEC_A', 11, weight='bold', fill='pwr'); s.text(605, 292, 'SEC_B', 11, weight='bold', fill='pwr')
    yr, ys = 120, 400
    s.line([(640, yr), (1180, yr)], 'pwr', 2.4); s.text(645, yr - 8, 'VRECT (n·Vin = 70–112 V)', 11.5, weight='bold', fill='pwr')
    s.line([(640, ys), (1180, ys)], 'gnd', 2.4); s.text(645, ys + 20, 'SGND', 12, weight='bold')
    for x, top, bot in ((700, 'Q5', 'Q6'), (820, 'Q7', 'Q8')):
        mosfet(s, x - 10, 175, 'N', col='pwr'); mosfet(s, x - 10, 335, 'N', col='pwr')
        s.line([(x, yr), (x, 145)], 'pwr', 2.2); s.line([(x, 205), (x, 305)], 'pwr', 2.2); s.line([(x, 365), (x, ys)], 'pwr', 2.2)
        s.text(x + 14, 180, top, 11, fill='muted'); s.text(x + 14, 340, bot, 11, fill='muted')
    s.text(700, 470, 'Q5+Q8 with SR1, Q7+Q6 with SR2, all four on while the bridge freewheels', 11, fill='muted')
    # clamp
    s.rect(870, 140, 70, 46, stroke='ana', fill='ana_bg', sw=1.4, rx=4); s.text(905, 160, 'RCD clamp', 10.5, 'middle')
    s.text(905, 176, '→ VO1', 10.5, 'middle', fill='muted'); s.line([(905, yr), (905, 140)], 'ana', 1.6)
    # output filter
    ind(s, 960, yr, 1040, col='pwr'); s.text(1000, yr - 14, 'L3 33 µH', 11, 'middle', fill='muted')
    s.line([(940, yr), (960, yr)], 'pwr', 2.4)
    cap(s, 1060, yr, 1060, ys, 'pwr'); s.text(1068, 250, 'VO1', 11, weight='bold', fill='pwr'); s.text(1068, 266, '2×100 µF 80 V', 10, fill='muted'); s.text(1068, 280, '6×2.2 µF 100 V', 10, fill='muted')
    s.text(1068, 296, 'feedback here', 10, fill='ana')
    ind(s, 1100, yr, 1150, col='pwr'); s.text(1125, yr - 14, 'L4 0.56 µH', 10.5, 'middle', fill='muted')
    s.line([(1040, yr), (1100, yr)], 'pwr', 2.4)
    s.line([(1150, yr), (1180, yr)], 'pwr', 2.4, arrow=True); s.text(1180, yr + 22, '53 V', 12, 'end', weight='bold', fill='pwr')
    s.save(os.path.join(HERE, 'power_stage.svg'))


if __name__ == '__main__':
    block()
    power_stage()
    print('ok')
