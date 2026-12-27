"""v44: J-sweep table from the compiler reports (SB/J<J>.json). GM from the verifier score each report carries
(in-sandbox, informative only) or a projection lambda_eff*(T_other + 2*P)*Q when it did not verify.
argv: <sb dir> <J...>"""
import json, sys
BASE_COST, BASE_GM, LAM, T_OTHER = 243995920.0541506, 33.95328, 46.86209255305696, 12856 - 6434
TGT = {5: 3217, 6: 3082, 7: 2977, 8: 2875, 9: 2777, 10: 2681}; BE = {5: 3217, 6: 3108, 7: 3002, 8: 2900, 9: 2801, 10: 2706}
print('| J | loaders | Q | per-pass Toffolis | target 34.00 | break-even | chem cost | GM | delta GM | loaders failed | best per-loader (min-max) | chosen |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for J in map(int, sys.argv[2:]):
    r = json.load(open(f'{sys.argv[1]}/J{J}.json'))
    L = r['loaders']; ok = [l for l in L if l.get('chosen')]; P = sum(l['toffoli'] for l in ok)
    Q = 83 + 7 * J + 287; v = r.get('verify') or {}
    if len(ok) < len(L):
        print(f"| {J} | {r['K']} | {Q} | none: {len(L) - len(ok)} of {len(L)} loaders failed to compile | {TGT[J]:,} | {BE[J]:,} | - | - | - | {len(L) - len(ok)} | - | - |"); continue
    if v.get('status') == 'PASS': cost, src = v['score'], 'verifier'
    else: cost, src = LAM * (T_OTHER + 2 * P) * Q, 'projected'
    gm = BASE_GM * (BASE_COST / cost) ** (1 / 3)
    ch = {}; [ch.__setitem__(l['chosen'], ch.get(l['chosen'], 0) + 1) for l in ok]
    tl = [l['toffoli'] for l in ok]
    print(f"| {J} | {r['K']} | {Q}{' (verifier ' + str(v['qubits']) + ')' if v.get('qubits') else ''} | {P:,.0f}{'' if len(ok) == len(L) else ' (incomplete)'} | {TGT[J]:,} | {BE[J]:,} | {cost:,.0f} ({src}) | {gm:.5f} | {gm - BASE_GM:+.5f} | {len(L) - len(ok)} | {min(tl) if tl else '-'}-{max(tl) if tl else '-'} | {ch} |")
