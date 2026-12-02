#!/usr/bin/python3
"""48V_Supply2: isolated 24 V -> 53 V / 4.8 A (240 W) phase-shifted full bridge, design calculations.

Run:  /usr/bin/python3 calc/design_calc.py        (host python with numpy + matplotlib)
Writes calc/CALCULATIONS.md, calc/bode.svg, calc/efficiency.svg, calc/transient.svg, calc/operating.json

Topology: PSFB primary (TI LM5046, integrated drivers, ZVS), transformer Np:Ns = 2:7, full-bridge synchronous
rectifier on the secondary (4 x 150 V FETs, 2 x half-bridge drivers), output LC + second LC stage,
peak-current-mode control via a current-sense transformer, TL431 + opto feedback into COMP.

Every input carries its source: [DS] datasheet, [EST] engineering estimate (verify on the bench), [CHOICE] decision.
"""
import json
import math
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
PI = math.pi
MU0 = 4e-7 * PI

SPEC = dict(vin_min=20.0, vin_nom=24.0, vin_max=32.0, vout=53.0, iout=4.8, ripple_max=0.050,
            dv_tran_max=0.02 * 53.0, eta_target=0.94, iso_vac=1500, t_amb=60.0)
VL, VH = SPEC['vin_min'], SPEC['vin_max']

P = dict(
    # ---------------- controller LM5046 [DS SNVS703H]
    fsw=1 / (24e3 * 1e-10) / 2,       # [CHOICE] RT = 24k (Basic) -> Fosc 417 kHz, 208 kHz per leg
    rt=24e3,                         # RT = 1/(Fosc*1e-10)
    vcs_lim=0.750, vcs_lim_min=0.710, vcs_lim_max=0.785,
    i_slope=100e-6,                  # SLOPE pin ramp 0..100 uA per oscillator cycle
    k_comp=2400.0,                   # dRAMP/dIcomp [ohm]
    i_comp_offset=800e-6,
    vcc_ext=11.7,                    # [CHOICE] VCC = LM5017 12 V buck - Schottky (external 10..14 V allowed)
    t_pa=100e-9, t_ap=60e-9,         # [CHOICE] RD1 = 33 k -> 100 ns (SR turn-off margin vs UCC21222 delay), RD2 = 20 k -> 60 ns
    t_sron=30e-9,                    # internal
    # ---------------- transformer T1 (custom, see magnetics/T1_SPEC.md)
    # Coilcraft PL300-103L used in reverse [DS Doc 1122-1]: primary = 2 of the 4 x 1T plates (pins 7-9),
    # secondary = N1 || N2 (7T each, pins 2+3 / 4+5)
    np_=2, ns_=7,                    # n = 3.5
    core="Coilcraft PL300-103L (planar, reverse)",
    lm_pri=17.6e-6,                  # [DS] 864 uH min on 14T -> x (2/14)^2
    p_core_200k=1.0,                 # [DS graph Doc 1280, est.] ~1.0 W @ 200 kHz, 100 C, this flux
    ae=None, ve=None,
    r_pri_dc=2.1e-3, fr_pri=1.4,     # [DS] 4.2 mOhm / 4 plates x 2; AC factor [EST]
    r_sec_dc=6.15e-3, fr_sec=1.2,    # [DS] 12.3 mOhm max / 2 (parallel); AC factor [EST]
    llk_pri=35e-9,                   # [EST] 0.75 uH max on 14T -> 15 nH on 2T, half-winding use + pins ~35 nH
    c_ww=100e-12,                    # [EST]
    # ---------------- primary FETs (4x) [DS: filled from research/semiconductors.md]
    q_pri="BSC016N06NS", rds_pri=1.5e-3, rds_tc=1.45, qg_pri=62e-9, qgd_pri=13e-9, qoss_pri=81e-9,   # [DS] 1.4/1.6 mOhm; Qg(sync) (ZVS)
    coss_er_pri=2.0e-9, vplat_pri=4.3, rg_pri=1.0,                                                   # Coss_er [EST]
    # ---------------- SR FETs (4x)
    q_sr="BSC074N15NS5", rds_sr=7.0e-3, qg_sr=41e-9, qrr_sr=15e-9, qoss_sr=116e-9, vds_sr_rating=150.0,
    # [DS] Rds 7.4 max; Qg 41 nC; Qrr 23 nC @ 50 A/100 A/us -> ~10 nC at 5 A [EST]
    v_sr_drive=11.5,
    # ---------------- current-sense transformer
    n_ct=100, r_ct_burden=2.7, r_ct_winding=5.5, vf_ct_diode=0.6,     # Pulse PA1005.100NLT, BAV99 bridge
    # ---------------- output filter
    lo=33e-6, lo_dcr=2.86e-3, lo_isat=7.0, lo_core_loss=0.5,          # Coilcraft SER2918H-333KL [DS]; core [EST 0.3-0.9 W]
    co1_cer_n=6, co1_cer_eff=1.0e-6, co1_cer_esr=0.006,                 # 6 x 2.2 uF 100 V 1210 @53 V [EST derate]
    co1_bulk_n=2, co1_bulk=100e-6, co1_bulk_esr=0.12,                   # 2 x Lelon VKME1001K101MV 80 V, 10000 h [EST ESR]
    l2=0.56e-6, l2_dcr=1.95e-3,                                         # Vishay IHLP4040DZERR56M01 [DS]
    co2_cer_n=2, co2_cer_eff=1.0e-6, co2_cer_esr=0.006,
    co2_bulk=100e-6, co2_bulk_esr=0.12,                                 # VKME1001K101MV (damps L4) [EST ESR]
    # ---------------- input
    cin_cer_n=8, cin_cer_eff=4.0e-6, cin_cer_esr=0.004,                 # 8 x 10 uF 50 V 1210 @24 V [EST]
    cin_bulk_n=2, cin_bulk=100e-6, cin_bulk_esr=0.028,                  # 2 x EEHZA1H101V 100 uF 50 V hybrid [DS]
    r_revfet=1.6e-3 * 1.3,                                              # BSC016N06NS ideal-diode FET (LM74700)
    r_fuse=2.5e-3,                                                      # 20 A fuse cold resistance [EST]
    r_pcb_pri=1.0e-3, r_pcb_sec=3.0e-3,                                  # [EST] copper paths
    # ---------------- feedback
    vref431=2.495, ctr_min=0.7, ctr_max=2.6, f_opto=40e3,               # LTV-217-B 130-260 % @5 mA, ~0.7 at 0.3 mA [EST]
    r_fbt=101e3, r_fbb=4.99e3,                                          # 100k + 1k / 4.99k -> 53.0 V (+0.2 V Iref)
    v_bias_sec=12.0,                                                    # secondary bias rail for TL431/opto/drivers
    # ---------------- bias / housekeeping power [EST]
    p_ctrl=24 * 4e-3, p_sec_bias_misc=0.10,
    eta_vcc_buck=0.85, eta_sec_buck=0.85,
)

# ------------------------------------------------------------------------------------------ helpers
OUT = []


def h(t, lvl=2):
    OUT.append('\n' + '#' * lvl + ' ' + t + '\n')


def para(t):
    OUT.append(t + '\n')


def table(head, rows):
    OUT.append('| ' + ' | '.join(head) + ' |')
    OUT.append('|' + '|'.join('---' for _ in head) + '|')
    for r in rows:
        OUT.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    OUT.append('')


def f2(x, d=2):
    return f'{x:.{d}f}'


# ------------------------------------------------------------------------------------------ operating point
def op_point(vin, iout, eta=0.96, p=P):
    """Steady-state PSFB operating point (CCM output inductor)."""
    n = p['ns_'] / p['np_']
    T2 = 0.5 / p['fsw']                              # half period (one power pulse)
    vo = SPEC['vout']
    il = iout
    # secondary-side drops (two SR FETs in series always, see notes), Lo DCR, transformer, copper
    r_sr_hot = p['rds_sr'] * p['rds_tc']
    v_sec_drop = il * (2 * r_sr_hot + p['lo_dcr'] + p['r_sec_dc'] * p['fr_sec'] + p['r_pcb_sec'])
    ip = n * il                                      # primary current plateau (load part)
    r_pri_path = 2 * p['rds_pri'] * p['rds_tc'] + p['r_pri_dc'] * p['fr_pri'] + p['r_pcb_pri']
    iin_est = vo * iout / eta / vin
    vin_eff = vin - iin_est * (p['r_revfet'] + p['r_fuse']) - ip * r_pri_path
    deff = (vo + v_sec_drop) / (n * vin_eff)
    # duty loss: primary current reverses through the leakage inductance with Vin across it
    t_rev = p['llk_pri'] * 2 * ip / vin_eff
    dloss = t_rev / T2
    d_cmd = deff + dloss + (p['t_pa'] + p['t_ap']) / T2 * 0.5
    ton = deff * T2
    dil = (n * vin_eff - vo - v_sec_drop) * ton / p['lo']
    # magnetising current
    lm = p['lm_pri']
    im_pk = vin_eff * ton / (2 * lm)
    ip_pk = n * (il + dil / 2) + im_pk
    vrect_pk = n * vin                               # SR blocking voltage (before ringing)
    return dict(vin=vin, iout=iout, n=n, deff=deff, dloss=dloss, d_cmd=d_cmd, ton=ton, dil=dil, ip=ip,
                ip_pk=ip_pk, im_pk=im_pk, lm=lm, vin_eff=vin_eff, iin=iin_est, vrect_pk=vrect_pk,
                v_sec_drop=v_sec_drop, T2=T2)


def core_loss(op, p=P):
    # Coilcraft gives a core-loss graph per volt-second (Doc 1280): ~1.0 W at 200 kHz for ~38 V.us per pulse.
    # Volt-seconds per pulse are fixed by Vout/n, so the loss barely changes with Vin; scale mildly with the
    # 3-level waveform (shorter pulse -> higher dB/dt): x (0.64/deff)^0.3 [EST].
    vt = op['vin_eff'] * op['ton']
    pc = p['p_core_200k'] * (vt / 38.6e-6) ** 2.6 * (0.64 / max(op['deff'], 0.3)) ** 0.3
    return dict(dB=vt, bpk=vt, pv=0.0, pcore=pc)


def losses(op, p=P):
    io = op['iout']
    n = op['n']
    T2 = op['T2']
    f = p['fsw']
    L = {}
    # --- primary bridge: two FETs always carry the primary current (power transfer + PSFB circulation)
    ip_rms = math.sqrt(op['ip'] ** 2 + (n * op['dil']) ** 2 / 12 + op['im_pk'] ** 2 / 3)
    L['Primary FET conduction (4x)'] = 2 * ip_rms ** 2 * p['rds_pri'] * p['rds_tc']
    # turn-off: leading leg at full current, lagging leg at slightly lower current; Coss slows dv/dt (ZVS
    # turn-off is close to lossless); estimate with a current-fall model: E = I^2 * tf^2 / (24 Coss_total)
    tf = p['qgd_pri'] / ((p['vplat_pri']) / (p['rg_pri'] + 1.2)) * 0.5 + 3e-9
    c_node = 2 * p['coss_er_pri'] + 100e-12
    e_off = (op['ip_pk'] ** 2 * tf ** 2) / (24 * c_node)
    L['Primary FET turn-off (4x)'] = 4 * e_off * f
    # ZVS: leading leg always; lagging leg only if leakage energy > capacitive energy
    e_need = c_node * op['vin'] ** 2 / 2 * 2
    e_lk = 0.5 * p['llk_pri'] * (op['ip'] - op['im_pk']) ** 2
    zvs_lag = e_lk >= e_need
    if not zvs_lag:
        L['Lagging leg partial hard turn-on'] = 2 * (e_need - e_lk) / 2 * f
    op['zvs_lag'] = zvs_lag
    op['e_lk'] = e_lk
    op['e_need'] = e_need
    # body-diode conduction during the dead times (4 transitions per period, ~ 2 x t_pa) at ~ Ip
    L['Primary body diode (dead time)'] = 0.75 * op['ip'] * 2 * 30e-9 * 2 * f
    # --- transformer
    c = core_loss(op)
    op.update({'dB': c['dB'], 'bpk': c['bpk']})
    L['T1 core'] = c['pcore']
    L['T1 primary copper'] = ip_rms ** 2 * p['r_pri_dc'] * p['fr_pri']
    is_rms = ip_rms / n
    L['T1 secondary copper'] = is_rms ** 2 * p['r_sec_dc'] * p['fr_sec']
    # --- current-sense transformer burden (rectified, only during transfer pulses)
    i_ct = op['ip'] / p['n_ct']
    L['CT burden + diodes'] = i_ct ** 2 * (p['r_ct_burden'] + p['r_ct_winding']) * op['deff'] + \
        i_ct * p['vf_ct_diode'] * 2 * op['deff']
    # --- synchronous rectifiers: two in series always carry IL (full-bridge rectifier, PSFB freewheel keeps
    # the previous diagonal conducting); +body diode during t_sron + the switching-node ringing (snubber)
    il_rms = math.sqrt(io ** 2 + op['dil'] ** 2 / 12)
    L['SR conduction (4x)'] = 2 * il_rms ** 2 * p['rds_sr'] * p['rds_tc']
    L['SR body diode (30 ns x 4/T)'] = 0.8 * io * (p['t_sron'] + 20e-9) * 4 * f
    # two FETs of the outgoing diagonal recover at each of the 2 commutations per period (Coss ringing: clamp below)
    L['SR reverse recovery (Qrr)'] = 4 * p['qrr_sr'] * op['vrect_pk'] * f
    # RCD clamp on the rectified node (Vrect -> D -> Cclamp -> R -> VOUT): absorbs the ringing energy of the
    # secondary leakage with the SR Coss (~ Coss_total * (overshoot)^2), bleeds the rest back to VOUT.
    # [EST] 0.35 W at 24 V, scaled with Vrect^2; plus a small 100 pF / 10 ohm HF damper per leg.
    # ringing energy ~ C_node * Vrect^2 * f (undamped LC, review), C_node ~ 1 nF (two blocking SR FETs);
    # the clamp settles where Vc (Vc - Vo) / R = P_in; loss = (Vc - Vo)^2 / R, the rest returns to VO1. Dampers DNP.
    p_in = 1.0e-9 * op['vrect_pk'] ** 2 * f * 0.96
    rcl = 3.0e3                                   # 3 x 1 k 2 W 2512 (R40, R41, R58)
    vo = SPEC['vout']
    vc = (vo + math.sqrt(vo * vo + 4 * p_in * rcl)) / 2
    op['v_clamp'] = vc
    L['SR RCD clamp (loss in R40/R41/R58)'] = (vc - vo) ** 2 / rcl
    # --- drives
    vcc = p['vcc_ext']
    p_gate_pri = 4 * p['qg_pri'] * vcc * f / p['eta_vcc_buck']
    p_gate_sr = 4 * p['qg_sr'] * p['v_sr_drive'] * f
    L['Primary gate drive (12 V buck)'] = p_gate_pri
    L['SR gate drive (from Vout via buck)'] = (p_gate_sr + p['p_sec_bias_misc']) / p['eta_sec_buck']
    L['Controller, REF, opto, isolator'] = p['p_ctrl'] + 0.05
    # --- output filter
    L['Lo DCR'] = il_rms ** 2 * p['lo_dcr']
    L['Lo core (vendor calc)'] = p['lo_core_loss']
    L['L2 DCR'] = io ** 2 * p['l2_dcr']
    L['Output caps ESR'] = (op['dil'] / math.sqrt(12)) ** 2 * p['co1_cer_esr'] / p['co1_cer_n'] * 2
    # --- input path
    iin_dc = op['iin']
    iin_ac2 = (op['ip'] ** 2 * op['deff'] - (op['ip'] * op['deff']) ** 2)   # bridge pulse current ripple
    L['Input caps ESR'] = iin_ac2 * (p['cin_cer_esr'] / p['cin_cer_n'])
    L['Fuse + reverse FET + input copper'] = iin_dc ** 2 * (p['r_fuse'] + p['r_revfet'] + 0.5e-3)
    L['PCB copper (pri + sec)'] = ip_rms ** 2 * p['r_pcb_pri'] + il_rms ** 2 * p['r_pcb_sec']
    # items added after the independent review (PLAN_REVIEW.md P2)
    L['CT primary (0.75 mOhm) + burden in freewheel'] = ip_rms ** 2 * 0.75e-3 + 0.10
    L['Input bulk ESR (hybrid caps)'] = iin_ac2 * 0.2 * p['cin_bulk_esr'] / p['cin_bulk_n']
    L['T1 open plates / AC proximity extra'] = 0.4
    L['Unmodelled margin (+12 % of the above)'] = 0.12 * sum(L.values())
    return L


def solve(vin, iout, p=P):
    eta = 0.96
    for _ in range(20):
        op = op_point(vin, iout, eta, p)
        L = losses(op, p)
        pl = sum(L.values())
        pout = SPEC['vout'] * iout
        eta_new = pout / (pout + pl)
        if abs(eta_new - eta) < 1e-6:
            break
        eta = eta_new
    op['eta'] = eta
    op['ploss'] = pl
    op['pin'] = pout + pl
    op['iin'] = op['pin'] / vin
    return op, L


# ------------------------------------------------------------------------------------------ small signal
def zc(c, esr, w):
    return esr + 1 / (1j * w * c)


def par(*z):
    return 1 / sum(1 / x for x in z)


def out_impedances(w, p=P):
    zc1 = par(zc(p['co1_cer_n'] * p['co1_cer_eff'], p['co1_cer_esr'] / p['co1_cer_n'], w),
              zc(p['co1_bulk_n'] * p['co1_bulk'], p['co1_bulk_esr'] / p['co1_bulk_n'], w))
    zc2 = par(zc(p['co2_cer_n'] * p['co2_cer_eff'], p['co2_cer_esr'] / p['co2_cer_n'], w),
              zc(p['co2_bulk'], p['co2_bulk_esr'], w))
    zl2 = p['l2_dcr'] + 1j * w * p['l2']
    return zc1, zc2, zl2


def plant(w, op, ro, p=P):
    """Peak current mode: control current source into Co1 || (L2 + Co2 || Ro). Ridley-style sampling term.
    Control input = threshold voltage at RAMP; output = Vout (after L2, where the divider senses)."""
    n = op['n']
    ri = n * p['r_ct_burden'] / p['n_ct']          # V at RAMP per A of output inductor current
    # slope compensation: Rslope sets the external ramp
    se = p['vslope_per_s']                          # V/s external ramp at RAMP
    sn = (n * op['vin_eff'] - SPEC['vout']) / p['lo'] * ri     # on-slope (V/s) seen at RAMP (sec current * ri)
    mc = 1 + se / sn
    Ts = 1 / (2 * p['fsw'])                         # one pulse per half period
    D = op['deff']
    wn = PI / Ts
    qp = 1 / (PI * (mc * (1 - D) - 0.5))
    s = 1j * w
    fh = 1 / (1 + s / (wn * qp) + s ** 2 / wn ** 2)
    zc1, zc2, zl2 = out_impedances(w, p)
    zload = par(zc1, zl2 + par(zc2, ro))
    # output current of the "current source" ~ Vc/ri (finite-gain correction for the slope comp is in fh/qp)
    v1 = (1 / ri) * zload * fh
    return v1, ri, mc, qp          # the TL431 divider senses VO1 (before L2): L2/Co2 stays outside the loop


def feedback(w, ctr, p=P):
    """TL431 type-2 + opto + LM5046 COMP: dVramp_threshold/dVout (negative feedback, sign dropped).
    Vout -> divider (upper Rfbt) -> TL431 cathode with Cz/Rz; LED current = (Vbias - Vk)/Rled.
    In the slow lane only (LED fed from the regulated 10 V bias rail): Ik/Vout = Zf/(Rfbt * Rled)."""
    s = 1j * w
    zf = p['r_z'] + 1 / (s * p['c_z'])
    zf = par(zf, 1 / (s * p['c_hf']))
    g_431 = zf / p['r_fbt']                    # V(cathode)/V(out)
    i_led = g_431 / p['r_led']
    i_comp = i_led * ctr / (1 + s / (2 * PI * p['f_opto']))
    return i_comp * p['k_comp']


# ------------------------------------------------------------------------------------------ main
def main():
    p = P
    # ---------- slope compensation (deadbeat-ish: 0.75 x down-slope referred to RAMP)
    n = p['ns_'] / p['np_']
    ri = n * p['r_ct_burden'] / p['n_ct']
    s_down = SPEC['vout'] / p['lo'] * ri               # V/s at RAMP (inductor down-slope)
    se_target = 0.75 * s_down
    # SLOPE pin: 0..100 uA ramp over one oscillator period (2.5 us) -> dI/dt = 100uA * fosc
    fosc = 2 * p['fsw']
    di_dt = p['i_slope'] * fosc
    r_slope = se_target / di_dt
    E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]
    dec = 10 ** math.floor(math.log10(r_slope))
    r_slope_e96 = min((v * dec for v in E24 + [10.0]), key=lambda v: abs(v - r_slope))
    p['r_slope'] = r_slope_e96
    p['vslope_per_s'] = r_slope_e96 * di_dt
    # ---------- feedback component values
    p.update(r_led=680.0, r_z=33e3, c_z=10e-9, c_hf=470e-12)

    ops = {}
    for vin in (SPEC['vin_min'], SPEC['vin_nom'], SPEC['vin_max']):
        ops[vin] = solve(vin, SPEC['iout'])

    OUT.append('# 48V_Supply2: design calculations (generated by calc/design_calc.py, do not edit)\n')
    para('Inputs and sources are in `calc/design_calc.py` (`P`): [DS] datasheet, [EST] estimate, [CHOICE] '
         'decision. All results are calculations; *(verify)* on the bench.')

    h('1. Operating points at 4.8 A (240 W)')
    rows = []
    for vin, (op, L) in ops.items():
        rows.append([f2(vin, 1), f2(op['deff'], 3), f2(op['dloss'], 3), f2(op['d_cmd'], 3), f2(op['ip'], 1),
                     f2(op['ip_pk'], 1), f2(op['dil'], 2), f2(op['im_pk'], 2), f2(op['vrect_pk'], 1),
                     f2(op['iin'], 2), f2(op['eta'] * 100, 2), f2(op['ploss'], 2)])
    table(['Vin V', 'Deff', 'D loss', 'D cmd', 'Ip A', 'Ip pk A', 'ΔIL A pp', 'Im pk A', 'SR Vds V (pre-ring)',
           'Iin A', 'η %', 'Loss W'], rows)
    para(f"n = Ns/Np = {p['ns_']}/{p['np_']} = {n:.2f}; fsw = {p['fsw']/1e3:.0f} kHz per leg (oscillator "
         f"{fosc/1e3:.0f} kHz, RT = {p['rt']/1e3:.0f} kΩ); output ripple frequency {2*p['fsw']/1e3:.0f} kHz.")
    para(f"Max duty available per phase with TPA = {p['t_pa']*1e9:.0f} ns: "
         f"{(1/fosc - p['t_pa'])*fosc:.3f} of a half period; worst need ({VL} V) = {ops[VL][0]['d_cmd']:.3f}.")

    h('2. Loss budget at 24 V / 240 W (and corners)')
    keys = list(ops[24.0][1].keys())
    rows = []
    for k in keys:
        rows.append([k] + [f2(ops[v][1][k], 3) for v in ops])
    rows.append(['**Total**'] + [f'**{f2(ops[v][0]["ploss"], 2)}**' for v in ops])
    rows.append(['**Efficiency %**'] + [f'**{f2(ops[v][0]["eta"]*100, 2)}**' for v in ops])
    table(['Loss item (W)', f'{VL} V', '24 V', f'{VH} V'], rows)
    o24 = ops[24.0][0]
    para(f"ZVS of the lagging leg at full load: leakage energy {o24['e_lk']*1e6:.2f} µJ vs needed "
         f"{o24['e_need']*1e6:.2f} µJ -> {'yes' if o24['zvs_lag'] else 'no'}. At 24 V input the residual "
         f"capacitive loss without ZVS is small (½·C·V² per edge).")

    # efficiency vs load
    loads = np.linspace(0.1, 1.0, 19) * SPEC['iout']
    eff = {v: [] for v in ops}
    for v in ops:
        for io in loads:
            op, L = solve(v, io)
            eff[v].append(op['eta'] * 100)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for v in ops:
        ax.plot(loads / SPEC['iout'] * 100, eff[v], label=f'{v} V')
    ax.axhline(94, color='grey', ls='--', lw=0.8)
    ax.set_xlabel('Load (% of 4.8 A)'); ax.set_ylabel('Efficiency (%)'); ax.grid(alpha=0.3); ax.legend()
    ax.set_ylim(85, 99)
    ax.set_title('Calculated efficiency (model, verify)')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, 'efficiency.svg')); plt.close(fig)
    rows = [[f'{l/SPEC["iout"]*100:.0f} %'] + [f2(eff[v][i], 2) for v in ops] for i, l in enumerate(loads) if i % 3 == 0 or i == len(loads) - 1]
    table(['Load', f'{VL} V', '24 V', f'{VH} V'], rows)
    para('![Efficiency vs load](efficiency.svg)')

    # ---------- transformer
    h('3. Transformer T1')
    rows = []
    for vin, (op, L) in ops.items():
        c = core_loss(op)
        rows.append([f2(vin, 1), f2(c['dB'] * 1e6, 1), f2(op['deff'], 3), f2(c['pcore'], 3), f2(op['im_pk'], 2)])
    table(['Vin V', 'V·µs per pulse', 'Deff', 'P core W', 'Im pk A'], rows)
    vt = max(op['vin_eff'] * op['ton'] for op, _ in ops.values())
    para(f"{p['core']}: Np = {p['np_']} (pins 7-9), Ns = {p['ns_']} (N1 ∥ N2, pins 2+3 / 4+5); volt-seconds per pulse "
         f"{vt*1e6:.1f} µV·s vs 51.6 µV·s rated on 2 turns (361 µV·s / 14 T × 2, typ.) = "
         f"{vt/51.6e-6*100:.0f} %; Lm ≈ {o24['lm']*1e6:.1f} µH on 2 T; core loss from the Coilcraft planar graph "
         f"≈ {p['p_core_200k']:.1f} W at 200 kHz (*verify* by temperature rise). Flux walking is limited by peak "
         f"current mode (each half cycle ends at the same peak current); soft start and the cycle-by-cycle limit "
         f"keep the volt-seconds bounded at start-up.")

    # ---------- output filter, ripple
    h('4. Output filter and ripple')
    op = ops[VH][0]
    dil = op['dil']
    f_r = 2 * p['fsw']
    w = 2 * PI * f_r
    zc1, zc2, zl2 = out_impedances(w)
    i_ripple_1st = dil / PI * 0.9                      # triangle -> fundamental amplitude ~ 8/pi^2 * dil/2
    v1 = abs(i_ripple_1st * zc1)                       # amplitude at node VO1
    v2 = abs(v1 * zc2 / (zl2 + zc2))
    ceff1 = p['co1_cer_n'] * p['co1_cer_eff']
    dv_tri = dil / (8 * f_r * (ceff1 + 0)) if False else None
    table(['Item', 'Value'], [
        ['Lo', f"{p['lo']*1e6:.0f} µH, DCR {p['lo_dcr']*1e3:.1f} mΩ"],
        [f'ΔIL ({VH} V, worst)', f"{dil:.2f} A pp ({dil/SPEC['iout']*100:.0f} % of Io)"],
        ['IL peak at 4.8 A', f"{SPEC['iout'] + dil/2:.2f} A"],
        ['Ripple at VO1 (fundamental, 400 kHz)', f"{2*v1*1e3:.1f} mVpp"],
        ['Ripple at VOUT after L2 / Co2', f"{2*v2*1e3:.2f} mVpp"],
        ['L2 / Co2 resonance', f"{1/(2*PI*math.sqrt(p['l2']*(p['co2_cer_n']*p['co2_cer_eff']+p['co2_bulk'])))/1e3:.1f} kHz"],
    ])
    para('Spec < 50 mVpp. Switching spikes (HF, ringing at the SR edges) come on top; the L2 stage and the '
         'MLCCs at the output connector attenuate them (measure with a 20 MHz limit and a short ground spring).')

    # ---------- loop
    h('5. Control loop (peak current mode, TL431 + opto into COMP)')
    para(f"Current sense: CT 1:{p['n_ct']} in series with the T1 primary, full-wave rectified, burden "
         f"{p['r_ct_burden']:.1f} Ω -> Ri = n·Rb/Nct = {ri*1e3:.0f} mV per A of inductor current.")
    ilim_ip = p['vcs_lim'] / p['r_ct_burden'] * p['n_ct']
    ilim_ip_min = p['vcs_lim_min'] / p['r_ct_burden'] * p['n_ct']
    para(f"Cycle-by-cycle limit at CS = 0.75 V: primary {ilim_ip:.1f} A (min {ilim_ip_min:.1f} A) -> inductor "
         f"peak {ilim_ip/n:.2f} A (min {ilim_ip_min/n:.2f} A) vs normal peak {ops[VH][0]['ip_pk']/n:.2f} A.")
    para(f"Slope compensation: inductor down-slope at RAMP {s_down/1e3:.0f} V/ms; target 0.75× -> "
         f"Rslope = {r_slope:.0f} Ω, chosen {r_slope_e96:.0f} Ω (SLOPE 100 µA ramp per {1/fosc*1e6:.1f} µs).")
    f = np.logspace(1, 5.3, 600)
    w = 2 * PI * f
    res = []
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 5.2), sharex=True)
    worst = None
    for vin in (VL, VH):
        op = ops[vin][0]
        for io in (0.48, 4.8):
            ro = SPEC['vout'] / io
            for ctr in (p['ctr_min'], p['ctr_max']):
                g, _, mc, qp = plant(w, op, ro)
                fb = feedback(w, ctr)
                t = g * fb * (p['r_fbt'] / p['r_fbt'])    # divider: TL431 senses via Rfbt; gain set by Zf/Rfbt
                mag = 20 * np.log10(abs(t)); ph = np.degrees(np.unwrap(np.angle(t)))
                i = np.where(np.diff(np.sign(mag)))[0]
                fc = f[i[0]] if len(i) else float('nan')
                pm = 180 + (ph[i[0]] % 360 - 360 if ph[i[0]] % 360 > 180 else ph[i[0]] % 360) if len(i) else float('nan')
                ph_wrapped = (ph + 180) % 360 - 180
                pm = 180 + ph_wrapped[i[0]] if len(i) else float('nan')
                j = np.where(np.diff(np.sign(ph_wrapped + 179.9)) != 0)[0]
                gm = -mag[j[-1]] if len(j) else float('inf')
                res.append([f2(vin, 1), f2(io, 2), f2(ctr, 1), f2(fc / 1e3, 2), f2(pm, 0), f2(mc, 2)])
                if worst is None or pm < worst[0]:
                    worst = (pm, vin, io, ctr)
                a1.semilogx(f, mag, lw=0.9, label=f'{vin} V {io} A CTR {ctr}')
                a2.semilogx(f, ph_wrapped, lw=0.9)
    a1.axhline(0, color='k', lw=0.6); a1.set_ylabel('|T| dB'); a1.grid(alpha=0.3); a1.legend(fontsize=6)
    a2.axhline(-180, color='k', lw=0.6); a2.set_ylabel('phase °'); a2.set_xlabel('Hz'); a2.grid(alpha=0.3)
    a1.set_title('Loop gain (model)')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, 'bode.svg')); plt.close(fig)
    table(['Vin', 'Io A', 'CTR', 'fc kHz', 'PM °', 'mc'], res)
    para(f"Compensation: Rfbt {p['r_fbt']/1e3:.0f} k / Rfbb {p['r_fbb']/1e3:.2f} k, Rz {p['r_z']/1e3:.1f} k, "
         f"Cz {p['c_z']*1e9:.0f} nF, Chf {p['c_hf']*1e9:.1f} nF, Rled {p['r_led']/1e3:.1f} k (LED from the 12 V "
         f"secondary bias rail VB_S, no fast lane; 1 k across the LED keeps the CJ431 above 1 mA).")
    para('![Loop gain](bode.svg)')

    # ---------- load transient (approximation from crossover and output capacitance)
    h('6. Load transient')
    rows = []
    for vin in (VL, VH):
        for ctr in (p['ctr_min'], p['ctr_max']):
            op = ops[vin][0]
            g, _, _, _ = plant(w, op, SPEC['vout'] / 4.8)
            t = g * feedback(w, ctr)
            zc1, zc2, zl2 = out_impedances(w)
            zout_ol = par(zc1, zl2 + zc2)                 # current-source plant: open-loop Zout = caps
            zout_cl = zout_ol / (1 + t)
            zpk = float(np.max(np.abs(zout_cl)))
            for di in (2.4, 4.8):
                rows.append([f2(vin, 1), f2(ctr, 1), f2(di, 1), f2(zpk * 1e3, 1), f2(zpk * di * 1e3, 0),
                             f2(zpk * di / SPEC['vout'] * 100, 2)])
    table(['Vin', 'CTR', 'ΔI A', '|Zout| peak mΩ', 'ΔV ≈ mV', '% of 53 V'], rows)
    para('ΔV ≈ |Zout|peak·ΔI is a first-order estimate for a fast step (verify with a step test).')

    # ---------- protections
    h('7. Protection thresholds')
    # UVLO: on 19.0 V, off 18.0 V
    # 3-resistor ladder VIN - 47k - UVLO - 1.8k - OVP - 1.8k - PGND (datasheet Fig. 28)
    r1, r2, r3 = 47e3, 1.8e3, 1.8e3
    rt_ = r1 + r2 + r3
    v_off = 1.25 * rt_ / (r2 + r3)
    v_on = v_off + 20e-6 * r1 * 1.0
    # OVP: off at 30.5 V, hysteresis 1 V
    v_ovp = 1.25 * rt_ / r3
    v_ovp_h = 20e-6 * (r1 + r2) * r3 / rt_ * rt_ / r3 * 0 + 20e-6 * r3 * (r1 + r2) / rt_ * rt_ / r3
    para(f"Input UVLO / OVP: one ladder VIN - 47 k - UVLO - 1.8 k - OVP - 1.8 k - PGND (LM5046 Fig. 28). UVLO "
         f"(1.25 V, 20 µA sink below threshold): off ≈ {v_off:.1f} V, on ≈ {v_on:.1f} V (1.18-1.32 V threshold: "
         f"{v_on*1.18/1.25:.1f}-{v_on*1.32/1.25:.1f} V on, below the 20 V minimum). OVP (1.25 V, 20 µA source): "
         f"shutdown at ≈ {v_ovp:.1f} V ({v_ovp*1.18/1.25:.1f}-{v_ovp*1.32/1.25:.1f} V), restart ≈ {v_ovp - v_ovp_h:.1f} V; "
         f"the SMCJ33CA starts conducting at 36.7 V min.")
    v_oovp = 2.495 * (1 + 220e3 / 10e3)
    i_led = (v_oovp - 30 - 1.2 - 2.5) / 4.7e3
    para(f"Output OVP: second CJ431 with 220 k / 10 k from VO1 trips at {v_oovp:.1f} V. Its LED string (4.7 k + LED + "
         f"30 V zener) hangs on VO1 directly (independent of the 12 V bias): {i_led*1e3:.1f} mA LED current at the trip "
         f"point, CJ431 cathode ≤ VO1 − 30 V ≈ 23 V while off (36 V max). The opto (collector at REF) drives the "
         f"LM5046 OVP pin through 1 k: hard stop, SS discharged, restart when VO1 has decayed. Output OCP: "
         f"cycle-by-cycle limit + hiccup (RES pin).")
    c_res = 22e-9
    t_cs = c_res * 1.0 / 30e-6
    t_hic = c_res * 16 / 5e-6 + c_res * 17 / 10e-6
    para(f"RES = {c_res*1e9:.0f} nF: current limit for {t_cs*1e3:.2f} ms before hiccup; hiccup off-time "
         f"{t_hic*1e3:.0f} ms.")

    # ---------- stresses
    h('8. Component stresses')
    o_hi = ops[VH][0]
    L_hi_clamp = ops[VH][1]['SR RCD clamp (loss in R40/R41/R58)']
    table(['Part', 'Stress', 'Rating', 'Note'], [
        ['Primary FETs', f"{SPEC['vin_max']:.1f} V + ringing; {o_hi['ip']:.1f} A plateau, Ip pk {max(o[0]['ip_pk'] for o in ops.values()):.1f} A",
         '60 V', 'ZVS bridge, input TVS clamps surges'],
        ['SR FETs', f"{o_hi['vrect_pk']:.1f} V plateau, clamp level ≈ {o_hi['v_clamp']:.0f} V (RCD, 3 kΩ)", f"{p['vds_sr_rating']:.0f} V",
         f"{o_hi['v_clamp']/p['vds_sr_rating']*100:.0f} % at the clamp level (verify the ring on the bench)"],
        ['Clamp R40/R41/R58', f"{o_hi['v_clamp']-SPEC['vout']:.0f} V, {L_hi_clamp:.2f} W total", '3 × 2 W 2512', 'derated to 23 %'],
        ['Lo', f"Ipk {SPEC['iout'] + o_hi['dil']/2:.2f} A, Irms {SPEC['iout']:.1f} A", f"Isat {p['lo_isat']:.0f} A", ''],
        ['T1 isolation', '1500 VAC 60 s functional', '1500 Vrms 1 min (Coilcraft hipot)', 'same barrier used in reverse'],
    ])

    # ---------- thermal
    h('9. Thermal (60 °C ambient, natural convection)')
    o24, L24 = ops[24.0]
    pl = o24['ploss']
    # board + heatsink: still air h ~ 7 W/m2K convection + ~5 W/m2K radiation (black anodised)
    para(f"Total loss at 24 V/240 W: {pl:.1f} W ({VL} V: {ops[VL][0]['ploss']:.1f} W; {VH} V: {ops[VH][0]['ploss']:.1f} W).")
    # bare board, both faces: convection + radiation ~ 11 W/m2K
    a_b = 2 * 0.114 * 0.080
    rows = [['Bare board 114 × 80 mm, both faces', f2(a_b, 4), '11.0', f2(1 / (11 * a_b), 2), f2(pl / (11 * a_b), 0),
             f2(60 + pl / (11 * a_b), 0)]]
    # mech/heatsink.scad: 114 x 80 base 5 mm, 15 vertical fins 28 x 80 x 2 mm (5.5 mm gaps), black anodised
    n_fin, fh, fl = 15, 0.028, 0.080
    a_fin = n_fin * 2 * fh * fl
    g_conv = 4.5 * (0.9 * a_fin + (0.114 * 0.080 - n_fin * 0.002 * fl))        # h ~4.5 in 5.5 mm channels, eta_fin 0.9
    a_env = 0.114 * 0.080 + 2 * 0.033 * 0.080 + 2 * 0.114 * 0.033             # radiating envelope
    g_rad = 6.5 * a_env                                                         # eps 0.85 at ~90 C
    r_hs = 1 / (g_conv + g_rad)
    r_pad = 0.36                    # 1 mm gap pad (3 W/mK) + FR4 / via arrays, effective over the hot area [EST]
    g_top = 10.0 * 0.114 * 0.080    # parts side to air
    r_tot = 1 / (1 / (r_hs + r_pad) + g_top)
    rows.append(['Board on finned heatsink (mech/heatsink.scad, 15 fins 28 mm), 1 mm gap pad',
                 f2(a_fin + a_env, 4), 'fins 4.5 / rad 6.5', f2(r_tot, 2), f2(r_tot * pl, 0), f2(60 + r_tot * pl, 0)])
    table(['Case', 'Area m²', 'h W/m²K', 'Rth K/W', 'ΔT at ' + f2(pl, 1) + ' W', 'Board at 60 °C'], rows)
    para(f"Heatsink alone ≈ {r_hs:.2f} K/W. Hot spots sit above the average board temperature: T1 (≈ 1.9 W on its own "
         f"plates) and the SR FETs +15–25 K, so expect ≈ {60 + r_tot * pl + 15:.0f}–{60 + r_tot * pl + 25:.0f} °C there at 60 °C ambient "
         f"(T1 rated 130 °C, FETs 150 °C, polymer / hybrid caps 105–125 °C). Mount the fins vertical. Verify with a thermal camera.")

    json.dump({str(k): {kk: (vv if isinstance(vv, (int, float, bool)) else str(vv)) for kk, vv in v[0].items()}
               for k, v in ops.items()}, open(os.path.join(HERE, 'operating.json'), 'w'), indent=1)
    open(os.path.join(HERE, 'CALCULATIONS.md'), 'w').write('\n'.join(OUT) + '\n')
    print('\n'.join(OUT))


if __name__ == '__main__':
    main()
