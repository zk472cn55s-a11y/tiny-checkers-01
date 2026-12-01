import json, os
from urllib.request import urlopen, Request
U = os.environ["MAKEFUN_ENV_URL"]
D = ((1,-1),(1,1),(-1,-1),(-1,1))
ST = []; TV = []
for i in range(32):
 r, k = divmod(i, 4); f = 2 * k + (r & 1)
 ST.append(tuple((r+dr)*4+(f+df)//2 if 0<=r+dr<8 and 0<=f+df<8 else -1 for dr, df in D))
 c = f if f < 4 else 7 - f
 w = 100 + 3 * c
 TV.append((-(290+6*c), -(w+7*(7-r)+(6 if r == 7 else 0)), 0, w+7*r+(6 if r == 0 else 0), 290+6*c))
DR = {1:(0,1),-1:(2,3),2:(0,1,2,3),-2:(0,1,2,3)}
VAL = {".":0,"b":1,"B":2,"w":-1,"W":-2}
INF = 10**7; MATE = 999999; TT = {}; ND = [0]; LIM = [14000]
class Abort(Exception): pass
def caps(b, i, s, out, path, taken, ST=ST, DR=DR):
 v = b[i]
 for d in DR[v]:
  m = ST[i][d]
  if m < 0: continue
  l = ST[m][d]
  if l < 0 or b[l] or b[m]*s>=0: continue
  w = b[m]; b[i] = 0; b[m] = 0
  cr = (v == 1 and l >= 28) or (v == -1 and l < 4)
  b[l] = 2 * s if cr else v
  p2 = path + [l]; t2 = taken + [m]
  if cr: out.append((p2, t2))
  else:
   n0 = len(out); caps(b, l, s, out, p2, t2)
   if len(out) == n0: out.append((p2, t2))
  b[i] = v; b[m] = w; b[l] = 0
def gen(b, s, ST=ST, DR=DR):
 out = []; own = []
 for i in range(32):
  if b[i]*s>0: own.append(i); caps(b, i, s, out, [i], [])
 if out: return out
 for i in own:
  v = b[i]
  for d in DR[v]:
   j = ST[i][d]
   if j >= 0 and not b[j]: out.append(([i, j], []))
 return out
def do(b, mv):
 p, t = mv; nb = b[:]; v = nb[p[0]]; nb[p[0]] = 0
 for c in t: nb[c] = 0
 e = p[-1]
 if v==1 and e>=28: v = 2
 elif v==-1 and e<4: v = -2
 nb[e] = v; return nb
def ev(b, TV=TV):
 sc = n = 0
 for i in range(32):
  v = b[i]
  if v: n += 1; sc += TV[i][v + 2]
 return sc*(88-n)//64
def ab(b, s, dep, a, be, nc, pl, ply):
 ND[0] += 1
 if ND[0]>LIM[0]: raise Abort
 if nc>=40 or pl>=400: return 0
 mv = gen(b, s)
 if not mv: return -MATE + ply
 if dep<=0 and not mv[0][1]: return s * ev(b)
 tm = None; key = None
 if dep >= 2:
  key = (tuple(b), s); tt = TT.get(key)
  if tt:
   tm = tt[3]
   if tt[0]>=dep:
    v, fl = tt[1], tt[2]
    if fl==0: return v
    if fl==1: a = max(a, v)
    else: be = min(be, v)
    if a>=be: return v
 def ok(m):
  if tm is not None and m[0] == tm: return 10**7
  if m[1]: return 10**6 + sum((100, 290)[abs(b[c]) // 2] for c in m[1])
  e = m[0][-1]
  return 500 if b[m[0][0]] == s and (e >= 28 or e < 4) else 0
 mv.sort(key=ok, reverse=True)
 nd = dep-1 if dep>0 else 0; best = -INF; bm = None; a0 = a
 for n1, m in enumerate(mv):
  nb = do(b, m); nnc = 0 if m[1] else nc + 1
  if n1 == 0 or dep <= 0:
   v = -ab(nb, -s, nd, -be, -a, nnc, pl + 1, ply + 1)
  elif dep >= 3 and n1 >= 3 and not m[1]:
   v = -ab(nb, -s, nd - 1, -a - 1, -a, nnc, pl + 1, ply + 1)
   if v > a: v = -ab(nb, -s, nd, -be, -a, nnc, pl + 1, ply + 1)
  else:
   v = -ab(nb, -s, nd, -a - 1, -a, nnc, pl + 1, ply + 1)
   if a < v < be: v = -ab(nb, -s, nd, -be, -a, nnc, pl + 1, ply + 1)
  if v>best: best = v; bm = m[0]
  if v>a: a = v
  if a>=be: break
 if dep >= 2: TT[key] = (dep, best, 2 if best <= a0 else 1 if best >= be else 0, bm)
 return best
def mstr(m):
 return "".join("abcdefgh"[2*(i & 3)+(i >> 2 & 1)] + str((i >> 2)+1) for i in m[0])
def choose(g):
 p = g["position"].split(); b = [VAL[c] for c in p[0]]; s = 1 if p[1]=="b" else -1
 nc = int(p[2]); pl = g["plies"]; legal = set(g["legal_moves"])
 mv = [m for m in gen(b, s) if mstr(m) in legal] or gen(b, s)
 if len(mv)==1: return mstr(mv[0])
 if len(TT)>200000: TT.clear()
 n = sum(1 for x in b if x)
 LIM[0] = 12000 if n > 10 else 20000 if n > 6 else 30000
 ND[0] = 0; bm = mv[0]
 try:
  for dep in range(1, 40):
   a = -INF; cur = None
   for m in mv:
    v = -ab(do(b, m), -s, dep - 1, -INF, -a, 0 if m[1] else nc + 1, pl + 1, 1)
    if v>a: a = v; cur = m
   if cur is not None: bm = cur
   mv.sort(key=lambda m: m is not bm)
 except Abort: pass
 return mstr(bm)
def post(path, body):
 q = Request(U + path, data=json.dumps(body).encode())
 with urlopen(q) as r: return json.load(r)
while True:
 g = post("/game", {})
 if g["status"] == "done": break
 while g["status"] == "your_move": g = post("/move", {"game": g["game"], "move": choose(g)})
