"""placement.py: placement of the 48V_Supply2 board (pure python, shared by place.py and plan_view.py).

Board coordinates in mm, origin = top-left corner of the board outline; place.py adds OFFSET.
Rotation = KiCad orientation in degrees (counter-clockwise on screen). Local (x, y) -> board:
    (x cos t + y sin t, -x sin t + y cos t)   (screen y points down)
Concept (PLAN.md section 8): primary left, secondary right, isolation strip vertical through the T1 centre.
"""
import math

W, H = 114.0, 80.0
CORNER_R = 2.0
OFFSET = (100.0, 100.0)

T1X, T1Y = 57.0, 40.0
GAP_X0, GAP_X1 = T1X - 1.5, T1X + 1.5          # 3 mm isolation strip (no copper on any layer)
GAPC = T1X


def g(v, step=0.05):
    return round(round(v / step) * step, 3)


def rot_pt(x, y, r):
    t = math.radians(r)
    c, s = round(math.cos(t), 9), round(math.sin(t), 9)
    return x * c + y * s, -x * s + y * c


P = {}


def put(ref, x, y, rot=0):
    P[ref] = (g(x), g(y), rot)


def row(refs, x0, y, dx, rot=0):
    for i, r in enumerate(refs):
        put(r, x0 + i * dx, y, rot)


def col(refs, x, y0, dy, rot=0):
    for i, r in enumerate(refs):
        put(r, x, y0 + i * dy, rot)


def build():
    P.clear()
    # ======================================================================== barrier parts
    put('T1', T1X, T1Y, 180)                     # primary pins (7-11) left at x 44.3, secondary (2-5) right at 69.7
    put('U6', GAPC, 19.0, 0)                     # SR driver leg B (Q7/Q8): inputs left (primary), outputs right
    put('U5', GAPC, 61.0, 0)                     # SR driver leg A (Q5/Q6)
    put('U8', GAPC, 69.4, 180)                   # feedback opto: LED (pins 1/2) right = secondary
    put('U9', GAPC, 73.8, 180)                   # output-OVP opto
    put('C63', GAPC, 3.6, 0)                     # Y caps: pad 1 PGND left, pad 2 SGND right
    put('C64', GAPC, 7.6, 0)

    # ======================================================================== primary: input
    put('J1', 13.0, 13.0, 90)                    # pad 2 (+) at (13, 5.8), pad 1 (-) at (13, 13); plug face left
    put('F1', 20.0, 10.5, 270)                   # pad 1 (20, 5.8) ... pad 2 (20, 15.2)
    put('D1', 26.0, 12.0, 90)                    # pad 2 top (26, 8.6) / pad 1 bottom (26, 15.4)
    put('Q9', 21.0, 21.0, 270)                   # sources top (VIN_F), drain bottom (VIN)
    put('U2', 15.5, 20.5, 0)
    put('C3', 12.6, 20.6, 90)
    put('C12', 26.4, 20.4, 90)
    put('C1', 6.0, 28.0, 270)                    # + top
    put('C2', 6.0, 42.8, 270)
    # ======================================================================== primary: bridge
    put('Q1', 34.0, 27.0, 180)                   # drain left (VIN), sources right (HS1)
    put('Q2', 34.0, 34.0, 0)                     # drain right (HS1), sources left (PGND)
    put('Q3', 28.0, 50.0, 180)                   # drain left (VIN), sources right (HS2)
    put('Q4', 28.0, 57.0, 0)                     # drain right (HS2), sources left (PGND)
    put('T2', 37.2, 46.0, 180)                   # pin 7 (T1P_B) top, pin 8 (HS2) bottom, secondary pins 1-3 left
    for r, x in (('C4', 28.4), ('C5', 25.1), ('C6', 21.8), ('C7', 18.5)):
        put(r, x, 30.5, 270)                     # pad 1 (VIN) top, pad 2 (PGND) bottom
    for r, x in (('C8', 20.9), ('C9', 17.6), ('C10', 14.3), ('C11', 11.0)):
        put(r, x, 54.4, 270)
    # gate drive leg 1 (above / left of Q1, Q2)
    put('R17', 37.4, 23.0, 0); put('R19', 39.6, 26.4, 270)   # HS1 pad down, towards the HS1 pour
    put('D4', 33.4, 21.4, 0); put('C27', 40.6, 21.6, 270)   # HS1 pad down
    put('R18', 27.3, 38.0, 0); put('R20', 27.6, 35.6, 90)
    # CT rectifier and burden (between Q2 and T2)
    put('D6', 30.6, 40.6, 90); put('D7', 30.6, 44.6, 90); put('R25', 27.0, 43.4, 90)
    # ======================================================================== primary: controller
    put('U1', 20.0, 42.0, 0)
    # band above U1 (y 33.5-38.5): ladder, VIN filter, CS filter
    # ladder VIN - R8 - UVLO - R9 - OVP - R10 - PGND as one straight chain (pad 2 of each meets pad 1 of the next)
    # Top band in the order of the LM5046 top pins (left -> right CS 28, RAMP 27, OTP 26, UVLO 25, VIN 24, HS1 23):
    # CS parts + R12 left, ladder mirrored (PGND | OTP | UVLO | VIN) so OTP / UVLO go straight up, VIN filter right.
    for r, x in (('R10', 14.4), ('R9', 17.5), ('R8', 20.6)):
        put(r, x, 34.4, 180)                     # pad 2 left / pad 1 right
    put('R7', 23.4, 35.6, 270); put('C19', 25.3, 35.6, 90); put('R11', 24.2, 37.9, 0)
    put('R12', 17.7, 37.4, 180)                  # RAMP pad right (18.5), CS pad left (16.9)
    put('C20', 15.4, 38.0, 270); put('R13', 13.1, 37.2, 0)
    # left column (x 12.6-15.6): RT, RD1, RD2, REF cap
    put('R14', 14.1, 40.6, 0); put('R15', 14.1, 42.4, 0); put('R16', 14.1, 44.2, 0)
    # band below U1: RES, SS, SSSR, REF
    put('C22', 14.1, 46.4, 0); put('C24', 14.1, 48.2, 0); put('C23', 17.4, 46.8, 90)   # caps in the order of pins 8/9/10
    put('C21', 13.1, 38.9, 180)     # REF5 cap next to the U1 left pins
    # right of U1: VCC caps, D3, D5, gate drive leg 2
    put('C25', 24.4, 40.3, 90); put('C26', 24.4, 43.4, 270); put('D3', 27.0, 39.9, 0)
    put('D5', 20.2, 47.8, 0); put('C28', 32.6, 53.4, 90)
    put('R21', 23.7, 46.3, 0); put('R23', 26.9, 46.3, 0)
    put('R22', 22.4, 58.8, 0); put('R24', 22.4, 60.6, 0)
    # ======================================================================== primary: 12 V bias (bottom left)
    put('U3', 16.0, 69.0, 0)
    put('C13', 9.0, 63.6, 0); col(['R1', 'R2', 'R3'], 9.0, 66.4, 1.9, 0)
    put('C14', 21.4, 65.4, 0); put('L1', 22.3, 68.5, 0); put('R4', 21.4, 72.6, 0)
    put('C15', 21.4, 74.4, 0); put('C16', 25.8, 74.4, 0)
    put('R5', 25.6, 71.6, 90); put('R6', 27.4, 71.6, 270); put('C17', 31.8, 72.4, 90)   # FB divider at U3
    put('C18', 16.0, 74.6, 0)
    # ======================================================================== primary-side driver inputs
    put('R30', 51.4, 14.8, 0); put('R31', 51.4, 16.6, 0); put('C36', 51.4, 18.6, 0); put('C37', 51.4, 20.4, 0)
    put('U12', 47.4, 10.0, 0); put('C65', 43.6, 12.4, 90); put('C66', 47.4, 14.2, 0)   # 5 V LDO for UCC21222 VCCI
    put('R57', 51.4, 65.2, 0)                    # U8 collector resistor
    put('R26', 51.4, 56.8, 0); put('R27', 51.4, 58.6, 0); put('C32', 51.4, 60.6, 0); put('C33', 51.4, 62.4, 0)
    # ======================================================================== secondary: SR legs
    put('Q8', 78.0, 27.0, 180)                   # leg B low: drain left (SEC_B), sources right (SGND)
    put('Q7', 78.0, 34.0, 0)                     # leg B high: sources left (SEC_B), drain right (VRECT)
    put('Q5', 78.0, 46.0, 0)                     # leg A high: sources left (SEC_A), drain right (VRECT)
    put('Q6', 78.0, 53.0, 180)                   # leg A low: drain left (SEC_A), sources right (SGND)
    put('R37', 73.4, 37.6, 90); put('R34', 73.4, 49.4, 90)     # high-side gate pull-downs (G-S)
    put('R38', 83.0, 20.4, 90); put('R35', 83.8, 57.6, 90)     # low-side gate pull-downs
    put('R39', 78.2, 21.2, 0); put('C41', 79.8, 17.7, 180)       # RC damper SEC_B (DNP, 2512 + 1206)
    put('R36', 78.2, 58.7, 0); put('C40', 78.6, 61.9, 180)       # RC damper SEC_A (DNP, 2512 + 1206)
    put('D10', 87.4, 31.2, 90); put('C42', 87.6, 34.65, 0)       # CLMP pad next to D10, SGND pad right
    put('R40', 87.4, 42.2, 270); put('R41', 87.4, 50.0, 270); put('R58', 87.4, 57.8, 270)   # 3 x 1k 2 W clamp, series chain top -> bottom
    # driver output side
    put('D9', 63.0, 12.0, 0); put('C38', 65.4, 15.4, 90); put('R32', 63.0, 18.0, 0); put('C39', 65.4, 21.2, 90)
    put('R33', 63.0, 23.8, 0)
    put('D8', 63.2, 55.8, 0); put('C34', 66.0, 58.6, 90); put('R28', 63.0, 61.0, 0); put('C35', 66.0, 63.8, 90)
    put('R29', 63.0, 66.2, 0)
    # ======================================================================== secondary: output filter
    put('L3', 99.5, 11.0, 0)                     # pads at the bottom: pad 1 VRECT (94.4, 25.4), pad 2 VO1 (104.6, 25.4)
    put('C49', 95.4, 38.6, 270); put('C50', 106.4, 38.0, 270)  # + pads top (y 34.4), - bottom (42.8)
    for i, r in enumerate(['C43', 'C44', 'C45', 'C46', 'C47', 'C48']):
        put(r, 91.9 + (i % 3) * 4.9, 46.6 + (i // 3) * 3.4, 0)   # pad 1 VO1 left, pad 2 SGND right
    put('L4', 95.4, 58.1, 270)                   # pad 1 VO1 top (95.4, 54.5), pad 2 VOUT bottom (95.4, 61.7)
    put('J2', 103.2, 57.0, 270)                  # pads (103, 56) SGND, (103, 61) VOUT; plug face right
    put('C53', 93.0, 73.5, 0)                    # + left (89.0, 73.5) on VOUT, - right (97.0, 73.5)
    put('C51', 101.5, 69.3, 270); put('C52', 104.8, 69.3, 270)  # VOUT MLCCs, pad 1 (VOUT) top
    put('D11', 109.6, 76.0, 0)                   # K (VOUT) left, A (SGND) right
    # ======================================================================== secondary: bias (top, right of U6)
    put('U7', 76.6, 7.8, 0)
    put('C54', 72.8, 2.6, 0); put('R42', 71.2, 5.6, 0); put('R43', 70.6, 7.5, 0); put('R44', 70.6, 9.4, 0)
    put('C55', 82.2, 4.4, 0); put('L5', 82.85, 8.0, 0); put('R45', 75.9, 13.4, 0)
    put('C56', 75.9, 15.2, 0); put('C57', 75.9, 17.0, 0)
    put('R46', 70.4, 12.0, 90); put('R47', 70.4, 15.4, 90); put('C58', 72.4, 13.8, 90)
    put('C59', 81.8, 12.4, 90)
    # ======================================================================== secondary: feedback + OVP (below T1, right)
    put('U10', 69.0, 70.6, 90); col(['R48', 'R49', 'R50'], 72.8, 68.4, 1.9, 0)
    put('R51', 65.0, 69.4, 0); put('C60', 65.0, 71.2, 0); put('C61', 65.0, 73.0, 0)
    put('R52', 65.0, 74.8, 0); put('R53', 69.0, 75.4, 0)
    put('U11', 78.0, 70.6, 90); col(['R54', 'R55'], 81.8, 68.4, 1.9, 0); put('C62', 81.8, 72.2, 0)
    put('R56', 77.0, 75.4, 0); put('D12', 81.8, 75.0, 0)
    # ======================================================================== mounting holes (NPTH, copper keep-out)
    put('H1', 3.8, H - 3.8); put('H2', 110.4, 47.8); put('H3', 42.0, 3.8); put('H4', 66.0, 3.8)
    return P


build()
