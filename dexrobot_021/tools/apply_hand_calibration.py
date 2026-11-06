#!/usr/bin/env python3
"""Write the DexHand 021 couplings and joint limits into the MJCF equalities, URDF mimics and joint limits.

Sources (MimicMap-paper):
  left  (l_): identification/data/MimicMap-paper/hardware_vision_20261105/asset_couplings.json
              (2026-11-05 hardware vision calibration, derive_asset_couplings.py)
  right (r_): identification/data/MimicMap-paper/vendor_nominal_right/asset_couplings.json
              (vendor tables in ../nominal, derive_vendor_couplings.py; the right hand was not measured)
Edits attributes in place with regular expressions so file layout is kept; running it again is a no-op.

  PIP->DIP: joint{2}_4 <- index fit, joint{3}_4 <- middle fit, joint{1,4,5}_4 <- mean of the two
  splay:    joint4_1 = joint2_1; joint5_1 <- little(index) quadratic
  limits:   joint2_1 / 4_1 / 5_1 / 1_1 upper and *_4 upper from the measured reachable range

Usage: apply_hand_calibration.py [--check]   (--check: report differences, write nothing)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'dexrobot_021/identification/data/MimicMap-paper'
CAL = {'l': DATA / 'hardware_vision_20261105/asset_couplings.json', 'r': DATA / 'vendor_nominal_right/asset_couplings.json'}
FILES = [*(ROOT / 'dexrobot_021/mjcf').glob('dexhand021_*_mimic.xml'), *(ROOT / 'dexrobot_021/urdf').glob('dexhand021_*_mimic.urdf'),
         ROOT / 'scene/mjcf/ur10_dexhand_grasp.xml', ROOT / 'scene/mjcf/ur10_dexhand_inhand.xml', ROOT / 'scene/urdf/ur10_dexhand.urdf']


def fmt(v):
    return f'{v:.6f}'.rstrip('0').rstrip('.') if v != 0 else '0'


def tables(side):
    c = json.loads(CAL[side].read_text())
    pd, sp, lim = c['pip_dip'], c['splay'], c['limits_rad']
    finger = {'1': 'mean', '2': 'index', '3': 'middle', '4': 'mean', '5': 'mean'}
    poly, mimic = {}, {}
    for k, src in finger.items():
        poly[f'{k}_4'] = (f'{k}_3', pd[src]['polycoef']); mimic[f'{k}_4'] = (f'{k}_3', pd[src]['urdf_mimic'])
    poly['4_1'] = ('2_1', sp['ring_from_index']['polycoef']); mimic['4_1'] = ('2_1', sp['ring_from_index']['urdf_mimic'])
    poly['5_1'] = ('2_1', sp['little_from_index']['polycoef']); mimic['5_1'] = ('2_1', sp['little_from_index']['urdf_mimic'])
    upper = {'2_1': lim['joint2_1'][1], '4_1': lim['joint4_1'][1], '5_1': lim['joint5_1'][1], '1_1': lim['joint1_1'][1],
             **{f'{k}_4': lim['joint_4_dip'][1] for k in '12345'}}
    return poly, mimic, upper


def edit_mjcf(text, tab, log):
    def eq(m):
        side, fol, lead, old = m.group(2), m.group(3), m.group(4), m.group(5)
        poly = tab[side][0]
        if fol not in poly or poly[fol][0] != lead:
            return m.group(0)
        new = ' '.join(fmt(v) for v in poly[fol][1])
        if new != old:
            log.append(f'  equality {side}_f_joint{fol} <- {lead}: "{old}" -> "{new}"')
        return f'{m.group(1)}polycoef="{new}"'
    text = re.sub(r'(<joint\s+joint1="([lr])_f_joint(\d_\d)"\s+joint2="[lr]_f_joint(\d_\d)"\s+)polycoef="([^"]*)"', eq, text)

    def rng(m):
        side, j, lo, hi = m.group(2), m.group(3), m.group(5), m.group(6)
        upper = tab[side][2]
        if j not in upper:
            return m.group(0)
        new_hi = fmt(upper[j])
        if new_hi != hi:
            log.append(f'  range {side}_f_joint{j}: [{lo}, {hi}] -> [{lo}, {new_hi}]')
        return f'{m.group(1)}{m.group(4)}range="{lo} {new_hi}"'
    return re.sub(r'(<joint\s+name="([lr])_f_joint(\d_\d)")([^>]*?)range="(\S+) (\S+)"', rng, text)


def edit_urdf(text, tab, log):
    def block(m):
        side, j, body = m.group(2), m.group(3), m.group(0)
        _, mimic, upper = tab[side]
        if j in upper:
            def lim(mm):
                old = mm.group(2); new = fmt(upper[j])
                if old != new:
                    log.append(f'  limit {side}_f_joint{j}: upper {old} -> {new}')
                return f'{mm.group(1)}upper="{new}"'
            body = re.sub(r'(<limit\b[^>]*?)upper="([^"]*)"', lim, body, count=1)
        if j in mimic:
            lead, mm = mimic[j]
            def mim(x):
                old = (x.group(2), x.group(3)); new = (fmt(mm['multiplier']), fmt(mm['offset']))
                if old != new:
                    log.append(f'  mimic {side}_f_joint{j} <- {lead}: {old} -> {new}')
                return f'{x.group(1)}multiplier="{new[0]}" offset="{new[1]}"'
            body = re.sub(r'(<mimic\s+joint="[lr]_f_joint' + lead + r'"\s+)multiplier="([^"]*)"\s+offset="([^"]*)"', mim, body)
        return body
    return re.sub(r'(<joint\s+name="([lr])_f_joint(\d_\d)".*?</joint>)', block, text, flags=re.S)


def main():
    check = '--check' in sys.argv
    tab = {s: tables(s) for s in CAL}
    for f in FILES:
        text = f.read_text(); log = []
        new = edit_mjcf(text, tab, log) if f.suffix == '.xml' else edit_urdf(text, tab, log)
        print(f'{f.relative_to(ROOT)}: {len(log)} change(s)' + ('' if not log else '\n' + '\n'.join(log)))
        if new != text and not check:
            f.write_text(new)


if __name__ == '__main__':
    main()
