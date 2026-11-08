"""The splay (`ff_spr`) recordings re-read in finger angles (README section 3.5).

Every splay recording in data/armhand-mjlab/calib (sysid sweeps, sysstep steps) is
the SDK reading, which the 2026-11-05 vision calibration found to sit on the drive
side of the linkage play, closest to the little finger's splay. This maps it to the
index and little splay: a play (backlash) of half-width h in SDK degrees, then the
centre branch (index: sdk_joint_calibration_left.json; little: linear fits of
splay_points.csv, fingers down 70 deg). h comes from the horizontal gap between the
up and down branches of those fits; `wide` instead takes the hysteresis quoted in
findings.zh-CN.md (index 0.8, little 1.75 finger-deg). DERIVED, not a measurement
of finger motion: the play model and the down70 posture are assumptions.

  python3 data/analysis_20261108/splay_finger.py .        > data/analysis_20261108/splay_finger.txt
  python3 data/analysis_20261108/splay_finger.py . wide   > data/analysis_20261108/splay_finger_wide.txt
(run from dexrobot_021/identification)
"""
import csv, glob, json, sys
import numpy as np
ID = sys.argv[1]
cal = json.load(open(f"{ID}/sdk_joint_calibration_left.json"))["ff_spr"]
sdk = np.array(cal["sdk_deg"]); iu, idn, ic = (np.array(cal[k]) for k in ("index_up_deg", "index_down_deg", "index_centre_deg"))
# index: horizontal gap between branches, SDK 6-28 (above the dead zone)
sel = (sdk >= 6) & (sdk <= 28)
gap_i = np.median([np.interp(v, iu, sdk) - np.interp(v, idn, sdk) for v in ic[sel]])
rows = [r for r in csv.DictReader(open(f"{ID}/data/MimicMap-paper/hardware_vision_20261105/splay_points.csv")) if r["posture"] == "down70"]
s = np.array([float(r["sdk_deg"]) for r in rows]); l = np.array([float(r["little_splay_deg"]) for r in rows]); d = np.array([int(r["direction"]) for r in rows])
fit = {k: np.polyfit(s[(d == k) & (s > 4)], l[(d == k) & (s > 4)], 1) for k in (1, -1)}
slope_l = (fit[1][0] + fit[-1][0]) / 2; gap_l = (fit[-1][1] - fit[1][1]) / slope_l
print(f"index: SDK gap between branches {gap_i:.2f} deg, centre slope {np.polyfit(sdk[sel], ic[sel], 1)[0]:.3f}")
print(f"little: up {fit[1][0]:.3f}s{fit[1][1]:+.2f}, down {fit[-1][0]:.3f}s{fit[-1][1]:+.2f}; slope {slope_l:.3f}, SDK gap {gap_l:.2f}")
h = {"index": gap_i / 2, "little": gap_l / 2}
if len(sys.argv) > 2: h = {"index": 0.8 / 0.506 / 2, "little": 1.75 / 0.943 / 2}
print("half-widths (SDK deg)", {k: round(v, 2) for k, v in h.items()})
lit_c = lambda x: slope_l * x + (fit[1][1] + fit[-1][1]) / 2
centre = {"index": lambda x: np.interp(x, sdk, ic), "little": lit_c}

def play(x, hw):
  y = np.empty_like(x); y[0] = x[0]
  for k in range(1, len(x)):
    y[k] = min(max(y[k - 1], x[k] - hw), x[k] + hw)
  return y

def finger(reading_deg, which):
  return centre[which](play(reading_deg, h[which]))

def demod(t, x, f):
  c, s_ = np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t)
  a = 2 * np.mean((x - x.mean()) * c); b = 2 * np.mean((x - x.mean()) * s_)
  return np.hypot(a, b), np.degrees(np.arctan2(-b, a))

CAL = f"{ID}/data/armhand-mjlab/calib"
print("\n== sweeps: gain/phase vs command (command in SDK deg); finger gain is per finger-deg of the finger's own command")
for path in sorted(glob.glob(f"{CAL}/sysid_l_f_joint2_1_noload_*.json")):
  m = json.load(open(path)); z = np.load(path.replace(".json", ".npz"))
  t = z["t_read"]; cmd = np.degrees(z["q_cmd"]); rd = np.degrees(z["q_read"])
  segs = m["segments"] if isinstance(m["segments"], list) else eval(m["segments"])
  out = []
  for sg in segs:
    a, b = sg["meas_start"], sg["meas_stop"]; f = sg["freq_hz"]
    gc, pc = demod(t[a:b], cmd[a:b], f)
    res = [f"{f:.2f}Hz"]
    for name, sig in (("read", rd), ("index", finger(rd, "index")), ("little", finger(rd, "little"))):
      g, p = demod(t[a:b], sig[a:b], f)
      ref = gc if name == "read" else gc * (np.polyfit(sdk[sel], ic[sel], 1)[0] if name == "index" else slope_l)
      res.append(f"{name} {g/ref:.2f}/{p-pc:+.0f}")
    out.append(" ".join(res))
  print(path.split("/")[-1][:40], f"centre {np.degrees(m['centre_rad']):.1f} amp {m['amp_deg']}")
  for o in out: print("   ", o)

print("\n== steps (sysstep): t50 / t90 (s) of reading vs fingers")
def times(t, x, k, x0, x1):
  dt = t[k:] - t[k]; frac = (x[k:] - x0) / (x1 - x0)
  t50 = dt[np.argmax(frac >= 0.5)] if np.any(frac >= 0.5) else np.nan
  t90 = dt[np.argmax(frac >= 0.9)] if np.any(frac >= 0.9) else np.nan
  return t50, t90
agg = {}
for path in sorted(glob.glob(f"{CAL}/sysstep_l_f_joint2_1_*.npz")):
  z = np.load(path); t = z["t_read"]; cmd = np.degrees(z["q_cmd"]); rd = np.degrees(z["q_read"])
  sig = {"read": rd, "index": finger(rd, "index"), "little": finger(rd, "little")}
  ks = np.nonzero(np.abs(np.diff(cmd)) > 2.0)[0] + 1
  for i, k in enumerate(ks):
    end = ks[i + 1] if i + 1 < len(ks) else len(t)
    step = cmd[k] - cmd[k - 1]
    row = []
    for name, x in sig.items():
      x0 = x[k]; x1 = np.median(x[max(end - 10, k + 1):end])
      t50, t90 = times(t[:end], x[:end], k, x0, x1)
      row.append((t50, t90, x1 - x0))
    agg.setdefault(round(step), []).append(row)
print("step(SDK)  read t50/t90 | index t50/t90 move | little t50/t90 move")
for st in sorted(agg):
  r = np.array(agg[st], float)  # [n, 3 sig, 3]
  m = np.nanmedian(r, axis=0)
  print(f"{st:+4d}  {m[0,0]:.2f}/{m[0,1]:.2f} | {m[1,0]:.2f}/{m[1,1]:.2f} {m[1,2]:+.1f} | {m[2,0]:.2f}/{m[2,1]:.2f} {m[2,2]:+.1f}")
