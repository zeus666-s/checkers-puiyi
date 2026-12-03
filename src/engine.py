import json, os, sys, time, urllib.request

E = os.environ["MAKEFUN_ENV_URL"]
F = "abcdefgh"
SQ = [(f, r) for r in range(8) for f in range(8) if (f + r) % 2 == 0]
IDX = {f"{F[f]}{r+1}": i for i, (f, r) in enumerate(SQ)}
DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

def post(path, body):
    req = urllib.request.Request(E + path, data=json.dumps(body).encode(),
                                 headers={"content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

# precompute neighbor indices: NB[i] = {(df,dr): (mid_idx, land_idx)}
NB = {}
for i, (f, r) in enumerate(SQ):
    for df, dr in DIRS:
        mf, mr = f + df, r + dr
        lf, lr = f + 2*df, r + 2*dr
        if 0 <= lf < 8 and 0 <= lr < 8:
            mi = IDX.get(f"{F[mf]}{mr+1}")
            li = IDX.get(f"{F[lf]}{lr+1}")
            if mi is not None and li is not None:
                NB.setdefault(i, {})[(df, dr)] = (mi, li)

ADJ = {}
for i, (f, r) in enumerate(SQ):
    for df in (1, -1):
        for dr in (1, -1):
            nf, nr = f + df, r + dr
            if 0 <= nf < 8 and 0 <= nr < 8:
                ni = IDX.get(f"{F[nf]}{nr+1}")
                if ni is not None:
                    ADJ.setdefault(i, {})[(df, dr)] = ni

def caps(i, bd, king, side, captured, path, out):
    f, r = SQ[i]
    for (df, dr), (mi, li) in NB.get(i, {}).items():
        if not king:
            if side == "b" and dr != 1: continue
            if side == "w" and dr != -1: continue
        if li in path: continue
        e = bd[mi]
        if e == ".": continue
        if (e in "bB") == (side == "b"): continue
        if bd[li] != ".": continue
        nb = list(bd)
        nb[i] = "."; nb[mi] = "."; nb[li] = bd[i]
        crowned = False
        if not king:
            if side == "b" and SQ[li][1] == 7: nb[li] = "B"; crowned = True
            elif side == "w" and SQ[li][1] == 0: nb[li] = "W"; crowned = True
        path.append(li)
        if crowned:
            out.append(("".join(f"{F[SQ[k][0]]}{SQ[k][1]+1}" for k in path), nb, len(captured)+1))
        else:
            ncd = frozenset(captured | {mi})
            before = len(out)
            caps(li, nb, king, side, ncd, path, out)
            if len(out) == before:
                out.append(("".join(f"{F[SQ[k][0]]}{SQ[k][1]+1}" for k in path), nb, len(captured)+1))
        path.pop()

def gen_moves(bd, side):
    pieces = [i for i, ch in enumerate(bd)
              if ch != "." and (ch in "bB") == (side == "b")]
    allcaps = []
    for i in pieces:
        caps(i, bd, bd[i] in "BW", side, frozenset(), [i], allcaps)
    if allcaps:
        return allcaps
    moves = []
    for i in pieces:
        ch = bd[i]
        king = ch in "BW"
        f, r = SQ[i]
        for (df, dr), li in ADJ.get(i, {}).items():
            if not king:
                if side == "b" and dr != 1: continue
                if side == "w" and dr != -1: continue
            if bd[li] != ".": continue
            nb = list(bd)
            nb[i] = "."; nb[li] = ch
            if not king:
                if side == "b" and SQ[li][1] == 7: nb[li] = "B"
                if side == "w" and SQ[li][1] == 0: nb[li] = "W"
            moves.append((f"{F[f]}{r+1}{F[SQ[li][0]]}{SQ[li][1]+1}", nb, 0))
    return moves

PST_MAN = [0,1,2,3,4,5,6,7, 1,2,3,4,5,6,7,8, 2,3,4,5,6,7,8,9, 3,4,5,6,7,8,9,10,
           4,5,6,7,8,9,10,11, 5,6,7,8,9,10,11,12, 6,7,8,9,10,11,12,13, 7,8,9,10,11,12,13,14]

def evaluate(bd):
    s = 0
    for i, ch in enumerate(bd):
        if ch == ".": continue
        if ch in "bB":
            if ch == "b": s += 100 + SQ[i][1]*2
            else: s += 135
        else:
            if ch == "w": s -= 100 + (7-SQ[i][1])*2
            else: s -= 135
    return s

NODES = 0
LIMIT = 60000

def ab(bd, side, depth, alpha, beta):
    global NODES
    NODES += 1
    moves = gen_moves(bd, side)
    if not moves:
        return -100000 if side == "b" else 100000
    if NODES > LIMIT or depth < -8:
        return evaluate(bd)
    if depth <= 0 and not any(m[2] for m in moves):
        return evaluate(bd)
    # order: more captures first
    moves.sort(key=lambda m: -m[2])
    if side == "b":
        best = -999999
        for mv, nb, _ in moves:
            v = ab(nb, "w", depth-1, alpha, beta)
            if v > best: best = v
            if best > alpha: alpha = best
            if alpha >= beta: break
        return best
    else:
        best = 999999
        for mv, nb, _ in moves:
            v = ab(nb, "b", depth-1, alpha, beta)
            if v < best: best = v
            if best < beta: beta = best
            if alpha >= beta: break
        return best

def best_move(bd, side, depth):
    global NODES
    NODES = 0
    moves = gen_moves(bd, side)
    if not moves: return None
    moves.sort(key=lambda m: -m[2])
    best = moves[0][0]
    if side == "b":
        alpha = -999999
        for mv, nb, _ in moves:
            v = ab(nb, "w", depth-1, alpha, 999999)
            if v > alpha: alpha = v; best = mv
    else:
        beta = 999999
        for mv, nb, _ in moves:
            v = ab(nb, "b", depth-1, -999999, beta)
            if v < beta: beta = v; best = mv
    return best

def main():
    depth = int(os.environ.get("ENGINE_DEPTH", "7"))
    while True:
        g = post("/game", {})
        if g.get("status") == "done":
            break
        while g.get("status") == "your_move":
            p = g["position"].split()
            bd = p[0]; side = p[1]
            mv = best_move(bd, side, depth)
            if mv not in g["legal_moves"]: mv = g["legal_moves"][0]
            g = post("/move", {"game": g["game"], "move": mv})
        print(f"g{g.get('game')} {g.get('outcome')} vs {g.get('opponent_name')}", file=sys.stderr)

main()
