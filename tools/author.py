"""Author Ridgeline exercise figures. Poses are built from joint targets with 2-link IK,
then exported as joint positions per keyframe. Joint order:
0 head,1 neck,2 elbow1,3 hand1,4 elbow2,5 hand2,6 hip,7 knee1,8 ankle1,9 toe1,10 knee2,11 ankle2,12 toe2
Angles: 0 = straight down, 90 = forward (+x, the way the figure faces), 180 = up, -90 = back."""
import math, json

L = dict(T=50, H=15, U=26, F=27, Th=38, S=37, Ft=13)
SW, HW = 12, 8          # shoulder / hip half-width for front views
FLOOR, ANK, LIE = 180, 176, 173
I = dict(head=0, neck=1, elbow1=2, hand1=3, elbow2=4, hand2=5, hip=6, knee1=7, ankle1=8, toe1=9, knee2=10, ankle2=11, toe2=12)

def vec(a, l): r = math.radians(a); return (l * math.sin(r), l * math.cos(r))
def add(p, v, k=1): return (p[0] + v[0] * k, p[1] + v[1] * k)
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def unit(v): d = math.hypot(*v); return (v[0] / d, v[1] / d)
def ang(v): return math.degrees(math.atan2(v[0], v[1]))

def ik(a, b, l1, l2, bend):
    """Middle joint between root a and target b. bend=+1 puts it to the left of a->b (screen), -1 right."""
    d = dist(a, b); u = unit(sub(b, a))
    d = max(min(d, l1 + l2 - 1e-6), abs(l1 - l2) + 1e-6)
    x = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0, l1 * l1 - x * x))
    p = (u[1], -u[0])          # left of direction in screen coords (y down)
    m = (a[0] + u[0] * x + p[0] * h * bend, a[1] + u[1] * x + p[1] * h * bend)
    end = add(m, unit(sub(b, m)), l2)
    return m, end

def frame(hip, T, hand1, hand2, ank1, ank2, ft1=90, ft2=90, H=None, eb1=-1, eb2=-1, kb1=1, kb2=1,
          pin='hip', c=0, front=False, U=None, F=None, Th=None, S=None, Ft1=None, Ft2=None, sw=SW, hw=HW,
          Th1=None, Th2=None, S1=None, S2=None, Tl=None):
    Tl = Tl or L['T']
    neck = add(hip, vec(T, Tl))
    head = add(neck, vec(H if H is not None else T, L['H']))
    u = unit(sub(neck, hip)); p = (-u[1], u[0])
    sw, hw = (sw, hw) if front else (0, 0)
    s1, s2 = add(neck, p, -sw), add(neck, p, sw)
    h1, h2 = add(hip, p, -hw), add(hip, p, hw)
    Ul, Fl = U or L['U'], F or L['F']
    e1, w1 = ik(s1, hand1, Ul, Fl, eb1)
    e2, w2 = ik(s2, hand2, Ul, Fl, eb2)
    Thl, Sl = Th or L['Th'], S or L['S']
    k1, a1 = ik(h1, ank1, Th1 or Thl, S1 or Sl, kb1)
    k2, a2 = ik(h2, ank2, Th2 or Thl, S2 or Sl, kb2)
    t1 = add(a1, vec(ft1, Ft1 or L['Ft'])); t2 = add(a2, vec(ft2, Ft2 or L['Ft']))
    pts = [head, neck, e1, w1, e2, w2, hip, k1, a1, t1, k2, a2, t2]
    return dict(p=I[pin], c=c, j=[round(v, 1) for pt in pts for v in pt])

def solve(f, lo, hi, n=4000):
    """1-D search: value x in [lo,hi] minimising |f(x)|."""
    best = None
    for i in range(n + 1):
        x = lo + (hi - lo) * i / n; v = abs(f(x))
        if best is None or v < best[1]: best = (x, v)
    return best[0]

FIG = {}

def ease(t): return 2 * t * t if t < .5 else 1 - (-2 * t + 2) ** 2 / 2
def path(fn, n=5, hold=700, d=260):
    """Keyframes along a motion (fn(alpha) for alpha 0..1), eased spacing, there and back; play with lin=1."""
    al = [ease(k / n) for k in range(n + 1)]
    fr = [fn(a) for a in al]
    out = []
    for k, f in enumerate(fr):
        g = dict(f); g['h'] = hold if k in (0, n) else 0; g['d'] = d; out.append(g)
    for k in range(n - 1, 0, -1):
        g = dict(fr[k]); g['h'] = 0; g['d'] = d; out.append(g)
    return out

# ---------- standing helpers (facing right, pinned ankles) ----------
def stand(x=160, arms='down', **kw):
    hip = (x, ANK - L['Th'] - L['S'] + 0.5)
    neck = add(hip, vec(180, L['T']))
    if arms == 'down':
        h1 = add(neck, (5, 52)); h2 = add(neck, (-3, 52))
    elif arms == 'fwd':
        h1 = add(neck, (52, 2)); h2 = add(neck, (52, 2))
    else:
        h1, h2 = arms
    return frame(hip, 180, h1, h2, (x, ANK), (x, ANK), **kw)

# ---------- glute bridge / supine helpers (head left) ----------
NECK_SUP = (95, LIE)
def supine_down(hands='side', ank=(200, ANK)):
    hip = (NECK_SUP[0] + L['T'], LIE)
    hand = (NECK_SUP[0] + 49, ANK) if hands == 'side' else hands
    return hip, hand

def bridge_frames(ank=(200, ANK)):
    hip_dn = (NECK_SUP[0] + L['T'], LIE)
    hand = (NECK_SUP[0] + 49, ANK)
    dn = frame(hip_dn, -90, hand, hand, ank, ank, ft1=90, ft2=90, H=-80, eb1=1, eb2=1, kb1=1, kb2=1, pin='neck')
    # up: hip on circle r=T around neck, knee collinear with neck-hip, shin reaches the ankle
    def err(th):
        hip = add(NECK_SUP, vec(th, L['T'])); kn = add(hip, unit(sub(hip, NECK_SUP)), L['Th'])
        return dist(kn, ank) - L['S']
    th = solve(err, 90, 135)
    hip_up = add(NECK_SUP, vec(th, L['T']))
    T_up = ang(sub(NECK_SUP, hip_up))
    up = frame(hip_up, T_up, hand, hand, ank, ank, H=-80, eb1=1, eb2=1, kb1=1, kb2=1, pin='neck')
    return dn, up

dn, up = bridge_frames()
def hip_of(f): return (f['j'][12], f['j'][13])
def up_arrow(f, dx=6, lo=10, hi=34):
    x, y = hip_of(f); return [round(x + dx, 1), round(y - lo, 1), round(x + dx, 1), round(y - hi, 1)]
FIG['Glute bridge'] = [dict(v='s', f=[dn, up], d=1100, h=500, ar=[up_arrow(up)])]
dnL, upL = bridge_frames((213, ANK))
FIG['Long-lever glute bridge'] = [dict(v='s', f=[dnL, upL], d=1100, h=500, ar=[up_arrow(upL)])]

# ---------- dead bug ----------
hipD = (NECK_SUP[0] + L['T'], LIE)
armUp = add(NECK_SUP, (0, -52))
kneeUp = (hipD[0], hipD[1] - L['Th'])
ankUp = (kneeUp[0] + L['S'], kneeUp[1])
armBack = add(NECK_SUP, vec(-104, 52))
legOut = add(hipD, vec(104, 74))
st = frame(hipD, -90, armUp, armUp, ankUp, ankUp, ft1=170, ft2=170, H=-80, eb1=1, eb2=1, kb1=1, kb2=1, pin='neck')
A = frame(hipD, -90, armBack, armUp, ankUp, legOut, ft1=170, ft2=150, H=-80, eb1=1, eb2=1, kb1=1, kb2=1, pin='neck')
B = frame(hipD, -90, armUp, armBack, legOut, ankUp, ft1=150, ft2=170, H=-80, eb1=1, eb2=1, kb1=1, kb2=1, pin='neck')
FIG['Dead bug'] = [dict(v='s', f=[st, A, st, B], d=1200, h=450)]

# ---------- quadruped (bird dog, cat-cow), facing right ----------
KNEE_Q = (112, LIE)
hipQ = (KNEE_Q[0], KNEE_Q[1] - L['Th'])
HAND_Q = (hipQ[0] + 53, ANK)
def quad_neck():
    # neck on circle r=T around hip, arm (U+F) straight down-ish to the hand
    def err(t):
        n = add(hipQ, vec(t, L['T'])); return dist(n, HAND_Q) - (L['U'] + L['F']) + 0.5
    t = solve(err, 95, 125)
    return t
TQ = quad_neck()
ankQ = add(KNEE_Q, (-L['S'], 2))
def quad(hand1=HAND_Q, hand2=HAND_Q, ank1=ankQ, ank2=ankQ, ft1=-100, ft2=-100, H=None, c=0, pin='hip', T=None):
    return frame(hipQ, T or TQ, hand1, hand2, ank1, ank2, ft1=ft1, ft2=ft2, H=H if H is not None else TQ - 8,
                 eb1=1, eb2=1, kb1=1, kb2=1, pin=pin, c=c)
neckQ = add(hipQ, vec(TQ, L['T']))
armFwd = add(neckQ, vec(97, 52))
legBack = add(hipQ, vec(-93, 74))
q0 = quad()
qA = quad(hand1=armFwd, ank2=legBack, ft2=-20)
qB = quad(hand2=armFwd, ank1=legBack, ft1=-20)
FIG['Bird dog'] = [dict(v='s', f=[q0, qA, q0, qB], d=1100, h=500)]

cow = quad(c=-7, H=TQ + 38)
cat = quad(c=11, H=TQ - 55)

# ---------- side plank (front view, legs straight and stacked, head left) ----------
SP_SW, SP_HW = 8, 6
ELB = (92, ANK)
SHB = (92, ANK - L['U'])
def sp_geom(t):
    u = unit(vec(t, 1)); p = (-u[1], u[0]); low = 1 if p[1] > 0 else -1
    return u, p, low
def sp_frame(hip, t, legs_from):
    u, p, low = sp_geom(t)
    neck = add(hip, u, L['T'])
    bot_is_1 = add(neck, p, -SP_SW)[1] > add(neck, p, SP_SW)[1]
    hb, ht = add(hip, p, SP_HW * low), add(hip, p, -SP_HW * low)
    ankB, ankT = legs_from
    handB = add(ELB, (9, 0)); handT = add(ht, (3, -3))
    if bot_is_1:
        h1, h2, a1, a2, e1, e2 = handB, handT, ankB, ankT, 1, -1
    else:
        h1, h2, a1, a2, e1, e2 = handT, handB, ankT, ankB, -1, 1
    return frame(hip, ang(u), h1, h2, a1, a2, ft1=150, ft2=150, H=ang(u), eb1=e1, eb2=e2, kb1=1, kb2=1,
                 pin='elbow1' if bot_is_1 else 'elbow2', front=True, Ft1=6, Ft2=6, sw=SP_SW, hw=SP_HW)
def sp_up():
    def err(t):
        u, p, low = sp_geom(t)
        neck = add(SHB, p, -SP_SW * low); hip = add(neck, u, -L['T'])
        ankB = add(add(hip, p, SP_HW * low), u, -(L['Th'] + L['S']))
        return ankB[1] - (ANK - 1)
    t = solve(err, -150, -95)
    u, p, low = sp_geom(t)
    neck = add(SHB, p, -SP_SW * low); hip = add(neck, u, -L['T'])
    ankB = add(add(hip, p, SP_HW * low), u, -(L['Th'] + L['S'] - 0.5))
    ankT = add(add(hip, p, -SP_HW * low), u, -(L['Th'] + L['S'] - 0.5))
    return sp_frame(hip, t, (ankB, ankT)), hip, (ankB, ankT)
spUp, spHipUp, spAnks = sp_up()
def sp_down():
    ankB = spAnks[0]
    hb = (ankB[0] - math.sqrt((L['Th'] + L['S'] - 0.5) ** 2 - (ankB[1] - (ANK - 1)) ** 2), ANK - 1)
    hip = (hb[0], hb[1] - SP_HW)
    def err(t):
        u, p, low = sp_geom(t)
        neck = add(hip, u, L['T']); sb = add(neck, p, SP_SW * low)
        return dist(sb, ELB) - L['U']
    t = solve(err, -150, -95)
    u, p, low = sp_geom(t)
    hbot, htop = add(hip, p, SP_HW * low), add(hip, p, -SP_HW * low)
    toward = unit(sub(spAnks[0], hbot))
    legs = (add(hbot, toward, L['Th'] + L['S'] - 0.5), add(htop, toward, L['Th'] + L['S'] - 0.5))
    return sp_frame(hip, t, legs)
spDn = sp_down()
def sp_hip(f): return (f['j'][12], f['j'][13])
SP_HIP_DN = sp_hip(spDn)
def sp_at(a):
    hip = (SP_HIP_DN[0] + (spHipUp[0] - SP_HIP_DN[0]) * a, SP_HIP_DN[1] + (spHipUp[1] - SP_HIP_DN[1]) * a)
    def err(t):
        u, p, low = sp_geom(t)
        neck = add(hip, u, L['T']); sb = add(neck, p, SP_SW * low)
        return dist(sb, ELB) - L['U']
    t = solve(err, -150, -95)
    return sp_frame(hip, t, spAnks)
FIG['Side plank'] = [dict(v='f', lin=1, sw=SP_SW, hw=SP_HW, f=path(sp_at, hold=900, d=230),
                          ar=[[round(spHipUp[0] + 2, 1), round(spHipUp[1] - 18, 1), round(spHipUp[0] + 2, 1), round(spHipUp[1] - 42, 1)]])]

# ---------- side-lying leg raise (front view, lying on side, head left) ----------
SL_SW, SL_HW = 9, 7
def side_lying(raise_deg):
    hip = (150, 169); neck = (100, 167)
    T = ang(sub(neck, hip)); u = unit(sub(neck, hip)); p = (-u[1], u[0])
    s1, s2 = add(neck, p, -SL_SW), add(neck, p, SL_SW)
    h1, h2 = add(hip, p, -SL_HW), add(hip, p, SL_HW)
    top_is_1 = s1[1] < s2[1]
    topHip = h1 if top_is_1 else h2; botHip = h2 if top_is_1 else h1
    topSh = s1 if top_is_1 else s2; botSh = s2 if top_is_1 else s1
    ankTop = add(topHip, (math.cos(math.radians(raise_deg)) * 74, -math.sin(math.radians(raise_deg)) * 74))
    ankBot = add(botHip, (72, 2))
    handTop = (topSh[0] + 22, ANK)
    handBot = add(botSh, (-50, 4))
    if top_is_1:
        args = dict(hand1=handTop, hand2=handBot, ank1=ankTop, ank2=ankBot, eb1=-1, eb2=1, kb1=1, kb2=-1)
    else:
        args = dict(hand1=handBot, hand2=handTop, ank1=ankBot, ank2=ankTop, eb1=1, eb2=-1, kb1=-1, kb2=1)
    return frame(hip, T, H=T - 6, ft1=150, ft2=150, front=True, pin='hip', Ft1=7, Ft2=7, sw=SL_SW, hw=SL_HW, **args)
FIG['Side-lying leg raise'] = [dict(v='f', sw=SL_SW, hw=SL_HW, f=[side_lying(0), side_lying(28)], d=1000, h=450)]

# ---------- push-up (facing right, pinned toes) ----------
HAND_P = (212, ANK)
TOE_P = (96, 178.5)
def pushup(sh_y, sh_dx=0):
    sh = (HAND_P[0] - sh_dx, sh_y)
    def err(a):
        ank = add(TOE_P, vec(a, L['Ft']))
        return dist(ank, sh) - (L['T'] + L['Th'] + L['S'])
    a = solve(err, 160, 240)            # direction toe->ankle
    ank = add(TOE_P, vec(a, L['Ft']))
    u = unit(sub(sh, ank))
    hip = add(ank, u, L['Th'] + L['S'])
    T = ang(sub(sh, hip))
    ft = ang(sub(TOE_P, ank))
    return frame(hip, T, HAND_P, HAND_P, ank, ank, ft1=ft, ft2=ft, H=T - 10, eb1=-1, eb2=-1, pin='toe1')
FIG['Push-up'] = [dict(v='s', lin=1, f=path(lambda a: pushup((ANK - 53) + (158 - (ANK - 53)) * a, 10 * a), hold=450, d=200))]

# ---------- floor press (supine, knees bent, head left) ----------
hipF = (NECK_SUP[0] + L['T'], LIE)
ankF = (200, ANK)
pressUp = add(NECK_SUP, (2, -52))
elbDn = add(NECK_SUP, (13, 5))
pressDn = add(elbDn, (0, -26))
fpU = frame(hipF, -90, pressUp, pressUp, ankF, ankF, H=-80, eb1=1, eb2=1, kb1=1, kb2=1, pin='neck')
fpD = frame(hipF, -90, pressDn, pressDn, ankF, ankF, H=-80, eb1=-1, eb2=-1, kb1=1, kb2=1, pin='neck', U=14)
FIG['Dumbbell floor press'] = [dict(v='s', db=1, f=[fpU, fpD], d=1000, h=350)]

# ---------- front plank (forearms, facing right) ----------
ELB_P = (196, ANK)
SH_P = (196, ANK - L['U'])
TOE_PL = (72, 178.5)
def plank():
    def err(a):
        ank = add(TOE_PL, vec(a, L['Ft']))
        return dist(ank, SH_P) - (L['T'] + L['Th'] + L['S'])
    a = solve(err, 150, 240)
    ank = add(TOE_PL, vec(a, L['Ft']))
    u = unit(sub(SH_P, ank)); hip = add(ank, u, L['Th'] + L['S'])
    T = ang(sub(SH_P, hip)); ft = ang(sub(TOE_PL, ank))
    hand = add(ELB_P, (26, 0))
    return frame(hip, T, hand, hand, ank, ank, ft1=ft, ft2=ft, H=T - 15, eb1=-1, eb2=-1, pin='toe1')
pl = plank()
FIG['Front plank'] = [dict(v='s', f=[pl, pl], d=600, h=1500)]

# ---------- box squat (box behind, facing right) ----------
BOX_TOP = 142
sqx = 165
sqS = stand(sqx, arms='fwd', pin='ankle1')
hipSq = (sqx - 37, BOX_TOP - 6)
neckSq = add(hipSq, vec(140, L['T']))
handSq = add(neckSq, (52, 4))
sqD = frame(hipSq, 140, handSq, handSq, (sqx, ANK), (sqx, ANK), pin='ankle1', H=118)
FIG['Box squat'] = [dict(v='s', box=[92, BOX_TOP, 52, FLOOR - BOX_TOP], f=[sqS, sqD], d=1200, h=400)]

# ---------- box step-up (box in front) ----------
def stepup_frames():
    x0 = 140; bx = 176
    f1 = stand(x0, pin='ankle2')
    top = (bx + 18, BOX_TOP - 5)
    hip2 = (x0 + 8, ANK - 74)
    f2 = frame(hip2, 172, add(hip2, (10, 0)), add(hip2, (-4, 2)), top, (x0, ANK), pin='ankle2', H=160,
               U=None)
    f2['j'][6] = f2['j'][6]
    hip3 = (top[0], top[1] - L['Th'] - L['S'] + 0.5)
    f3 = frame(hip3, 180, add(hip3, (5, 2)), add(hip3, (-3, 2)), top, (top[0] + 1, top[1]), pin='ankle1')
    hip4 = (x0 + 22, ANK - 73)
    f4 = frame(hip4, 176, add(hip4, (6, 2)), add(hip4, (-2, 2)), top, (x0, ANK), pin='ankle1', H=170)
    f4b = dict(f4); f4b = frame(hip4, 176, add(hip4, (6, 2)), add(hip4, (-2, 2)), top, (x0, ANK), pin='ankle2', H=170)
    f1b = stand(x0, pin='ankle2')
    return [f1, f2, f3, f4, f1b], [bx, BOX_TOP, 60, FLOOR - BOX_TOP]
su, subox = stepup_frames()
FIG['Box step-up'] = [dict(v='s', box=subox, f=su, d=900, h=250)]
FIG['Step-up intervals'] = [dict(v='s', box=subox, f=su, d=420, h=60)]

# ---------- one-arm row / kickback (far knee and far hand on box, facing right) ----------
RBX = 116; RBW = 56
kneeR = (RBX + 10, BOX_TOP - 5)
handR = (RBX + RBW - 8, BOX_TOP - 3)
hipR = (kneeR[0], kneeR[1] - L['Th'])
def row_neck():
    def err(t):
        n = add(hipR, vec(t, L['T'])); return dist(n, handR) - (L['U'] + L['F'] - 1)
    return solve(err, 95, 150)
TR = row_neck()
neckR = add(hipR, vec(TR, L['T']))
ankR1 = (hipR[0] - 6, ANK)
shinBack = add(kneeR, (-L['S'], 1))
def bench(hand1, eb1=1, pin='hip'):
    return frame(hipR, TR, hand1, handR, ankR1, shinBack, ft1=90, ft2=-100, H=TR - 12, eb1=eb1, eb2=1, kb1=1, kb2=1,
                 pin=pin)
rowDn = bench(add(neckR, (2, 52)))
elbUp = add(neckR, vec(-112, 26))
rowUp = bench(add(elbUp, (2, 27)), eb1=-1)
FIG['One-arm dumbbell row'] = [dict(v='s', db=1, box=[RBX, BOX_TOP, RBW, FLOOR - BOX_TOP], f=[rowDn, rowUp], d=900, h=350)]
elbK = add(neckR, vec(-TR + 180 - 180 - 88, 26)) if False else add(neckR, (-26 * math.sin(math.radians(TR)), 26 * math.cos(math.radians(TR)) * -1))
elbK = add(neckR, unit(sub(hipR, neckR)), 26)
kbBent = add(elbK, (2, 27))
kbStraight = add(elbK, unit(sub(hipR, neckR)), 27)
kb1 = bench(kbBent, eb1=-1)
kb2 = bench(kbStraight, eb1=-1)
FIG['Tricep kickback'] = [dict(v='s', db=1, box=[RBX, BOX_TOP, RBW, FLOOR - BOX_TOP], f=[kb1, kb2], d=800, h=400)]

# ---------- hip flexor hold ----------
hx = 160
hf0 = stand(hx, pin='ankle2')
hipH = (hx, ANK - L['Th'] - L['S'] + 0.5)
kneeH = add(hipH, (L['Th'], -2))
ankH = add(kneeH, (2, L['S']))
hf1 = frame(hipH, 180, add(hipH, (6, 2)), add(hipH, (-4, 2)), ankH, (hx, ANK), ft1=110, pin='ankle2')
FIG['Standing hip flexor hold'] = [dict(v='s', f=[hf0, hf1], d=900, h=1200)]

# ---------- farmer walk ----------
def walk(fwd):
    hip = (160, ANK - 72)
    a1 = (184, ANK) if fwd else (138, ANK); a2 = (138, ANK) if fwd else (184, ANK)
    hands = add(hip, (2, 6))
    return frame(hip, 180, hands, hands, a1, a2, ft1=90 if fwd else 115, ft2=115 if fwd else 90, pin='hip')
FIG['Farmer hold, walking'] = [dict(v='s', db=1, f=[walk(True), walk(False)], d=650, h=40)]

# ---------- wall sit (wall behind) ----------
WALL = 108
wsA = (172, ANK)
def wallsit(hip_y):
    hip = (WALL + 12, hip_y)
    hands = add(hip, (14, -6))
    return frame(hip, 180, hands, hands, wsA, wsA, pin='ankle1')
def wall_hip_top():
    dx = wsA[0] - (WALL + 12); return ANK - math.sqrt((L['Th'] + L['S'] - 1) ** 2 - dx ** 2)
FIG['Wall sit, halfway down'] = [dict(v='s', lin=1, wall=WALL, f=path(lambda a: wallsit(wall_hip_top() + (144 - wall_hip_top()) * a), hold=900, d=230))]

# ---------- calf raise (pinned toes) ----------
cx = 160
cr0 = stand(cx, pin='toe1')
hipC = (cx + 5, ANK - L['Th'] - L['S'] + 0.5 - 10)
toeC = (cx + L['Ft'], ANK)
ankC = add(toeC, vec(-118, L['Ft']))
ftC = ang(sub(toeC, ankC))
cr1 = frame(hipC, 180, add(hipC, (5, 1)), add(hipC, (-3, 1)), ankC, ankC, ft1=ftC, ft2=ftC, pin='toe1')
FIG['Standing calf raise'] = [dict(v='s', f=[cr0, cr1], d=800, h=350)]

# ---------- tibialis raise (leaning on the wall behind) ----------
TW = 104
ankT = (150, ANK)
def tib(ft):
    neckx = TW + 13
    dx = ankT[0] - neckx; dy = math.sqrt((L['T'] + L['Th'] + L['S']) ** 2 - dx ** 2)
    neck = (neckx, ANK - dy)
    hip = add(ankT, unit(sub(neck, ankT)), L['Th'] + L['S'])
    T = ang(sub(neck, hip))
    hands = add(hip, (4, 0))
    return frame(hip, T, hands, hands, ankT, ankT, ft1=ft, ft2=ft, pin='ankle1')
FIG['Tibialis raise'] = [dict(v='s', wall=TW, f=[tib(90), tib(140)], d=700, h=300)]

# ---------- curls ----------
ux = 160
hipU = (ux, ANK - L['Th'] - L['S'] + 0.5)
neckU = add(hipU, vec(180, L['T']))
elbU = add(neckU, (3, L['U']))
cDn = add(elbU, (1, L['F'] - 0.5))
cUp = add(elbU, vec(158, L['F']))
cu0 = frame(hipU, 180, cDn, cDn, (ux, ANK), (ux, ANK), pin='ankle1')
cu1 = frame(hipU, 180, cUp, cUp, (ux, ANK), (ux, ANK), eb1=-1, eb2=-1, pin='ankle1')
FIG['Dumbbell curl'] = [dict(v='s', db=1, f=[cu0, cu1], d=900, h=350)]
FIG['Hammer curl'] = [dict(v='s', db=1, f=[cu0, cu1], d=900, h=350)]

# ---------- lateral raise (front view) ----------
lx = 160
hipL = (lx, ANK - L['Th'] - L['S'] + 1.5)
def lat(up):
    neck = add(hipL, vec(180, L['T']))
    s1, s2 = add(neck, (-SW, 0)), add(neck, (SW, 0))
    if up:
        h1, h2 = add(s1, (-52, 4)), add(s2, (52, 4))
    else:
        h1, h2 = add(s1, (-7, 52)), add(s2, (7, 52))
    return frame(hipL, 180, h1, h2, (lx - 13, ANK), (lx + 13, ANK), ft1=-150, ft2=150, eb1=1, eb2=-1,
                 kb1=1, kb2=-1, front=True, pin='ankle1', Ft1=6, Ft2=6)
FIG['Lateral raise'] = [dict(v='f', db=1, f=[lat(False), lat(True)], d=1000, h=400)]

# ---------- warm-up clips ----------
wx = 150
legsw_hip = (wx, ANK - L['Th'] - L['S'] + 0.5)
def legswing(a):
    ank1 = add(legsw_hip, vec(a, L['Th'] + L['S'] - 0.5))
    neck = add(legsw_hip, vec(180, L['T']))
    wallhand = (214, 86)
    return frame(legsw_hip, 180, add(neck, (6, 52)), wallhand, ank1, (wx, ANK), ft1=a + 90, pin='ankle2')
def armcircle(a):
    hip = (wx, ANK - L['Th'] - L['S'] + 0.5); neck = add(hip, vec(180, L['T']))
    h = add(neck, vec(a, 52))
    return frame(hip, 180, h, h, (wx, ANK), (wx, ANK), pin='ankle1')
def hipcircle(dx):
    hip = (wx + dx, ANK - L['Th'] - L['S'] + 2)
    neck = (wx + dx * 0.25, hip[1] - L['T'] + 1)
    T = ang(sub(neck, hip)); u = unit(sub(neck, hip)); p = (-u[1], u[0])
    h1 = add(hip, p, -HW - 6); h2 = add(hip, p, HW + 6)
    return frame(hip, T, add(h1, (-2, -4)), add(h2, (2, -4)), (wx - 15, ANK), (wx + 15, ANK), ft1=-150, ft2=150,
                 eb1=-1, eb2=1, kb1=1, kb2=-1, front=True, pin='ankle1', Ft1=6, Ft2=6, H=180)
FIG['Warm-up'] = [
    dict(v='s', l='Leg swings', wall=212, f=[legswing(40), legswing(-28)], d=800, h=80),
    dict(v='s', l='Arm circles', f=[armcircle(0), armcircle(90), armcircle(180), armcircle(270)], d=380, h=0, lin=1),
    dict(v='f', l='Hip circles', f=[hipcircle(-9), hipcircle(9)], d=800, h=100),
    dict(v='s', l='Cat-cow', f=[cow, cat], d=1300, h=500),
    dict(v='s', l='Glute bridges', f=[dn, up], d=900, h=250),
]


# ================= added Dec 2026 =================
# ---------- single-leg balance: stand on the far leg, near foot lifted behind ----------
blx = 160
def balance(lean):
    hip = (blx + lean * 0.4, ANK - L['Th'] - L['S'] + 0.5)
    T = 180 - lean
    neck = add(hip, vec(T, L['T']))
    kn = add(hip, vec(6, L['Th'])); ank2 = add(kn, vec(-62, L['S']))
    return frame(hip, T, add(neck, (12, 49)), add(neck, (-9, 50)), (blx, ANK), ank2, ft1=90, ft2=-20, pin='ankle1', H=T)
FIG['Single-leg balance'] = [dict(v='s', f=[balance(-2), balance(2.5)], d=1400, h=500)]

# ---------- wall hip hinge (wall behind, hands on hips) ----------
HWL = 104
hhx = HWL + 32
def hinge(a):
    hip_st = (hhx, ANK - L['Th'] - L['S'] + 0.5)
    hip_bk = (HWL + 10, 0); hip_bk = (hip_bk[0], ANK - math.sqrt(71 ** 2 - (hhx - hip_bk[0]) ** 2))
    hip = (hip_st[0] + (hip_bk[0] - hip_st[0]) * a, hip_st[1] + (hip_bk[1] - hip_st[1]) * a)
    T = 180 - 56 * a
    hand = add(hip, vec(T, 7))
    return frame(hip, T, add(hand, (3, 0)), add(hand, (-1, 0)), (hhx, ANK), (hhx, ANK), pin='ankle1', H=T - 4 * a)
hst = hinge(0)
FIG['Wall hip hinge'] = [dict(v='s', lin=1, wall=HWL, f=path(hinge, hold=650, d=210),
                              ar=[[round(hhx + 18, 1), round(hip_of(hst)[1] + 9, 1), round(HWL + 14, 1), round(hip_of(hst)[1] + 9, 1)]])]

# ---------- bridge march and single-leg glute bridge (supine, head left) ----------
hipBU = hip_of(up); TBU = ang(sub(NECK_SUP, hipBU)); handB = (NECK_SUP[0] + 49, ANK)
def bpose(ank1, ank2, hip=hipBU, ft1=90, ft2=90, kb1=1):
    T = ang(sub(NECK_SUP, hip))
    return frame(hip, T, handB, handB, ank1, ank2, ft1=ft1, ft2=ft2, H=-80, eb1=1, eb2=1, kb1=kb1, kb2=1, pin='neck')
m0 = bpose((200, ANK), (200, ANK))
mA = bpose((197, ANK - 17), (200, ANK), ft1=105)
mB = bpose((200, ANK), (197, ANK - 17), ft2=105)
FIG['Bridge march'] = [dict(v='s', f=[m0, mA, m0, mB], d=650, h=450)]
def slb(f):
    hip = hip_of(f); kn2 = (f['j'][20], f['j'][21])
    d = unit(sub(kn2, hip)); a1 = add(hip, d, L['Th'] + L['S'] - 1)
    return bpose(a1, (200, ANK), hip=hip, ft1=ang(d) + 75)
FIG['Single-leg glute bridge'] = [dict(v='s', f=[slb(dn), slb(up)], d=1100, h=500, ar=[up_arrow(up)])]

# ---------- face-down Y raise (prone, head right) ----------
hipY = (128, 172)
def yraise(lift):
    neck = add(hipY, vec(90, L['T']))
    hand = add(neck, vec(84 + lift, 52))
    return frame(hipY, 90, hand, hand, add(hipY, (-74.4, 3)), add(hipY, (-74.4, 3)), ft1=-84, ft2=-84, H=96 + lift * 0.2,
                 eb1=1, eb2=1, pin='hip')
y0, y1 = yraise(0), yraise(26)
FIG['Face-down Y raise'] = [dict(v='s', f=[y0, y1], d=900, h=600,
                                 ar=[[round(y1['j'][6] - 4, 1), round(y1['j'][7] - 6, 1), round(y1['j'][6] - 4, 1), round(y1['j'][7] - 26, 1)]])]

# ---------- seated dumbbell shoulder press (sitting on the box) ----------
SBX, SBW = 104, 54
hipS = (SBX + 22, BOX_TOP - 6)
neckS = add(hipS, vec(180, L['T']))
ankS = (hipS[0] + 40, ANK)
def press(up_):
    hand = add(neckS, vec(174, 52)) if up_ else add(neckS, (11, -3))
    return frame(hipS, 180, hand, hand, ankS, ankS, ft1=90, ft2=90, pin='hip', H=180)
pr0, pr1 = press(False), press(True)
FIG['Seated dumbbell shoulder press'] = [dict(v='s', db=1, box=[SBX, BOX_TOP, SBW, FLOOR - BOX_TOP], f=[pr0, pr1], d=1000, h=400)]

# ---------- suitcase carry: farmer walk with one dumbbell ----------
FIG['Suitcase carry, walking'] = [dict(v='s', db='n', f=[walk(True), walk(False)], d=650, h=40)]

# ---------- cool-down ----------
KX = 128
def hipflex(s):
    hip = (KX + s, LIE - math.sqrt(L['Th'] ** 2 - s ** 2))
    ank1 = (KX + 44, ANK)
    k1, _ = ik(hip, ank1, L['Th'], L['S'], 1)
    hand = add(k1, (-3, -5))
    return frame(hip, 182, hand, hand, ank1, (KX - 37, ANK - 2), ft1=90, ft2=-92, pin='knee2', H=180)
hfs = path(lambda a: hipflex(10 * a), n=4, hold=1100, d=260)
seat = (160, BOX_TOP - 6)
def fig4(lean):
    h2 = add(seat, (HW, 0)); a2 = (seat[0] + 10, ANK)
    k2, _ = ik(h2, a2, 7, L['S'], 1)
    a1 = add(k2, (-1, -6))
    Tl = L['T'] - 11 * lean
    neck = add(seat, vec(180, Tl))
    h1 = add(seat, (-HW, 0))
    k1, _ = ik(h1, a1, 16, L['S'], 1)
    return frame(seat, 180, add(k1, (2, -5)), add(a1, (-5, -6)), a1, a2, ft1=75, ft2=150, front=True, pin='hip',
                 Th1=16, Th2=7, Tl=Tl, H=180, eb1=1, eb2=-1, kb1=1, kb2=1, Ft1=9, Ft2=6)
childx = 150
def child(b):
    kn = (childx, LIE); hip = add(kn, vec(-112, L['Th']))
    hip = (hip[0], hip[1] + b)
    T = 82 - b; neck = add(hip, vec(T, L['T']))
    return frame(hip, T, (neck[0] + 51, ANK), (neck[0] + 51, ANK), (childx - 37, ANK - 1), (childx - 37, ANK - 1),
                 ft1=-95, ft2=-95, H=75 - b, eb1=1, eb2=1, pin='knee1')
FIG['Cool-down'] = [
    dict(v='s', l='Hip flexor stretch', lin=1, f=hfs),
    dict(v='f', l='Figure-4 stretch', box=[132, BOX_TOP, 56, FLOOR - BOX_TOP], f=[fig4(0), fig4(1)], d=1300, h=900),
    dict(v='s', l="Child's pose", f=[child(0), child(1.5)], d=1600, h=600),
    dict(v='s', l='Pelvic floor squeezes', f=[dn, dn], d=600, h=1500),
]

json.dump(FIG, open('figs.json', 'w'), separators=(',', ':'))
print(len(FIG), 'moves', sum(len(c['f']) for v in FIG.values() for c in v), 'frames')
