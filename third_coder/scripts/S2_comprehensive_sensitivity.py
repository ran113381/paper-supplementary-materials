"""S2_comprehensive_sensitivity.py -- R4 step S2 (comprehensive benchmark sensitivity).

NOTE (required label): this is a POST-HOC analysis outside protocol v2.7, run at the request of the
R4 reviewer. Protocol 7.5 states that concordant paragraphs do not enter sensitivity analyses.
The comprehensive bounds remain CONDITIONAL for concordant paragraphs that the third coder never
reviewed independently (see RESULTS: unseen concordant counts).

Reuses (copied verbatim, not imported) the metric functions of J23_q7_primary.py (sha12 ec5b929c5dbe):
wilson, cm, f1_q7, fmt, Run, bootstrap. Reads only; writes only into this folder.
Scenario rules were fixed before running (see S2_report.md).
"""
import sys, math, hashlib, os, json
sys.stdout.reconfigure(encoding='utf-8', newline='\n')
import numpy as np
import pandas as pd

R3 = r"E:\論文投稿  送審\paper2\R3_work"
OUT = os.path.dirname(os.path.abspath(__file__))
PRED = r"E:/paper2  daxiu/73ae4696cf54747044a03a936c4bb958_744934475e1139b8c27898b82ae5bbf0_8/paper2_github_replication/data/Table_3C_validation_predictions.csv"
PRED_SHA = 'dc3a67a6547336fd872f51f3ea6360e92e3a3c5785fe3093ed281ae9193f2b5c'
J23 = os.path.join(R3, 'J23_unblinding')
SEALED = os.path.join(R3, 'third_coder', 'sealed')
FINAL = os.path.join(J23, 'final_labels.csv')
SEEDF = os.path.join(SEALED, 'seed_analysis.txt')
SEED_SHA = 'd802d334fa64c6fee7ef317d0b16bc42c8af758253b05d36a09eee8a6bff0c19'
B = 2000
NOTE = ("# POST-HOC analysis outside protocol v2.7, run at the request of the R4 reviewer (protocol 7.5 says concordant "
        "paragraphs do not enter sensitivity analyses); the comprehensive bounds remain conditional for concordant "
        "paragraphs never independently reviewed by the third coder.")


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


for p, h in [(PRED, PRED_SHA), (SEEDF, SEED_SHA)]:
    assert sha(p) == h, 'HASH MISMATCH ' + p
assert sha(FINAL)[:12] == '4533fc1a863e'
SEED = int(open(SEEDF, encoding='utf-8').read().strip())

D0 = pd.read_csv(PRED, encoding='utf-8-sig', dtype={'Firm_ID': str})
FL = pd.read_csv(FINAL, encoding='utf-8-sig')
M = D0.merge(FL, on='sample_id', how='left', validate='one_to_one')
assert len(M) == 600 and (M['sample_id'].values == D0['sample_id'].values).all()


# ---------------- verbatim J23/q7 functions ----------------
def wilson(k, n, z=1.959963984540054):
    if n == 0: return (float('nan'), float('nan'))
    p = k / n; den = 1 + z*z/n
    c = (p + z*z/(2*n)) / den
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return (c-h, c+h)


def cm(y, p):
    tp = int(((y==1)&(p==1)).sum()); fp = int(((y==0)&(p==1)).sum())
    tn = int(((y==0)&(p==0)).sum()); fn = int(((y==1)&(p==0)).sum())
    return tp, fp, tn, fn


def f1_q7(tp, fp, tn, fn):
    P = tp/(tp+fp) if tp+fp else float('nan'); R = tp/(tp+fn) if tp+fn else float('nan')
    return 2*P*R/(P+R) if (tp+fp and tp+fn and P+R>0) else float('nan')


def fmt(tp, fp, tn, fn, ncov, nsub):
    P = tp/(tp+fp) if tp+fp else float('nan'); R = tp/(tp+fn) if tp+fn else float('nan')
    F = 2*P*R/(P+R) if (tp+fp and tp+fn and P+R>0) else float('nan')
    pl = wilson(tp, tp+fp); rl = wilson(tp, tp+fn)
    return (f"TP={tp} FP={fp} TN={tn} FN={fn} | P={P:.4f} [{pl[0]:.4f},{pl[1]:.4f}] "
            f"R={R:.4f} [{rl[0]:.4f},{rl[1]:.4f}] F1={F:.4f} | cover={ncov}/{nsub}")


class Run:
    def __init__(self, d, gold):
        self.d = d.copy()
        self.d['gold'] = gold.values
        self.keep = self.d['gold'].notna()
        cl = self.d['consensus_label']
        self.cl = cl
        self.abst = cl.isna() | cl.eq('disagreement')
        self.masks = {'(a) all600 (abstain=0)': pd.Series(True, index=self.d.index),
                      '(b) hit-layer300 (abstain=0)': self.d['dictionary_hit'].eq(1),
                      '(c) strict-covered': ~self.abst,
                      '(d) non-hit-layer300 (abstain=0)': self.d['dictionary_hit'].eq(0)}
        self.y = self.d['gold']

    def scheme_pred(self, scheme):
        d, cl = self.d, self.cl
        pos = ['substantive_adoption'] + (['generic_or_background'] if scheme == 'G' else [])
        llm = pd.Series(np.where(cl.isin(pos), 1, 0), index=d.index).astype(float)
        llm[self.abst] = np.nan
        hyb = llm.copy()
        hyb[hyb.isna()] = d.loc[hyb.isna(), 'dictionary_pred']
        return {'Dictionary': d['dictionary_pred'].astype(float),
                'StrictLLM': llm,
                'FinBERT': d['finbert_pred'].astype(float),
                'Hybrid': hyb}

    def pp(self, p, mk):
        return p if mk.startswith('(c)') else p.fillna(0)

    def report(self, scheme, out, show_drop):
        P = self.scheme_pred(scheme)
        out.append(f"\n##### SCHEME {scheme} #####")
        for mk, m0 in self.masks.items():
            m = m0 & self.keep
            hdr = f"--- {mk}, n={int(m.sum())}"
            if show_drop:
                hdr += f" (dropped {int(m0.sum()) - int(m.sum())} of {int(m0.sum())} unresolved)"
            out.append(hdr)
            for name, p in P.items():
                pp = self.pp(p, mk)
                r = cm(self.y[m].astype(int), pp[m])
                ncov = int(p[m].notna().sum())
                out.append(f"  {name:11s} " + fmt(*r, ncov, int(m.sum())))


def replica_text_noctl(d, gold):
    R = Run(d, gold)
    R.d['gold'] = R.d['gold'].astype(int); R.y = R.d['gold']
    out = ['=== RESULTS ===', f"input={PRED}\nn={len(R.d)} gold_pos={int(R.d.gold.sum())}"]
    R.report('S', out, False); R.report('G', out, False)
    k = R.keep
    d2 = R.d[k].copy(); d2['gold'] = d2['gold'].astype(int)
    out.append("\n##### hit-layer crosstab: consensus_label x gold_binary (hit layer n=%d)" % int(d2.dictionary_hit.eq(1).sum()))
    hl = d2[d2.dictionary_hit.eq(1)]
    out.append(pd.crosstab(hl['consensus_label'], hl['gold']).to_string())
    out.append("\n##### all-%d crosstab (NaN shown as non_hit)" % len(d2))
    out.append(pd.crosstab(d2['consensus_label'].fillna('non_hit'), d2['gold']).to_string())
    out.append('=== END RESULTS ===')
    return '\n'.join(out) + '\n'


def logtext(path):
    return open(path, 'rb').read().decode('utf-8').replace('\r\n', '\n')


POPKEY = {'(a) all600 (abstain=0)': 'a_all600', '(b) hit-layer300 (abstain=0)': 'b_hit300',
          '(c) strict-covered': 'c_strict', '(d) non-hit-layer300 (abstain=0)': 'd_nonhit300'}
METHODS = ['Dictionary', 'StrictLLM', 'FinBERT', 'Hybrid']

# ---------------- third-coder data ----------------
SR = pd.read_csv(os.path.join(SEALED, 'selection_register.csv'), encoding='utf-8-sig')
NC = pd.read_csv(os.path.join(J23, 'stage2_nonconcordant_labels.csv'), encoding='utf-8-sig')
CD = pd.read_csv(os.path.join(J23, 'stage2_calibration_disagreements.csv'), encoding='utf-8-sig')
E1 = pd.read_csv(os.path.join(J23, 'stage2_e1_labeled_1.csv'), encoding='utf-8-sig')
EU = pd.read_csv(os.path.join(J23, 'stage2_e1_labeled_U.csv'), encoding='utf-8-sig')
KC = pd.read_csv(os.path.join(SEALED, 'key_calibration.csv'), encoding='utf-8-sig')
KE = pd.read_csv(os.path.join(SEALED, 'key_e1.csv'), encoding='utf-8-sig')

M['layer'] = M['sample_group'].map({'dictionary_hit_random': 'hit', 'dictionary_non_hit_near_miss': 'near-miss',
                                    'dictionary_non_hit_random': 'random'})
M = M.merge(SR[['sample_id', 'role', 'cell']], on='sample_id', how='left', validate='one_to_one')
assert M['role'].notna().all()
conc = M['role'].ne('nonconcordant')
assert int(conc.sum()) == 477 and int((~conc).sum()) == 123
assert set(NC.sample_id) == set(M.loc[~conc, 'sample_id'])
# concordant label = gold_binary (checked against sealed keys) ; gold_lean == gold_binary on concordant rows
refmap = {}
for df in (KC, KE):
    refmap.update(dict(zip(df.sample_id, df.reference_label)))
chk = M.loc[M.sample_id.isin(refmap)]
assert (chk['gold_binary'].values == chk['sample_id'].map(refmap).values).all()
assert (M.loc[conc, 'gold_lean'] == M.loc[conc, 'gold_binary']).all()
assert (M.loc[conc, 'gold_primary'] == M.loc[conc, 'gold_binary']).all()
# non-concordant: gold_primary == coder3 binary where resolved
ncm = NC.set_index('sample_id')
nres = M.loc[~conc].set_index('sample_id')
for sid, r in ncm.iterrows():
    if str(r['coder3']) in ('0', '1'):
        assert nres.loc[sid, 'gold_primary'] == int(r['coder3']) == nres.loc[sid, 'gold_lean']
    else:
        assert str(r['coder3']) == 'U' and pd.isna(nres.loc[sid, 'gold_primary']) and nres.loc[sid, 'gold_lean'] == 1
# 7 unresolved
unres = sorted(M.loc[M.gold_primary.isna(), 'sample_id'])
assert len(unres) == 7

# third coder labels on concordant paragraphs: disagreement lists (everything else agrees/0 by construction)
bin_opp = {}   # sample_id -> coder3 binary label (opposite to concordant)
u_conc = {}    # sample_id -> lean
for _, r in CD.iterrows():
    c3 = str(r['coder3'])
    if c3.startswith('U'):
        u_conc[r.sample_id] = 1
    else:
        bin_opp[r.sample_id] = int(c3)
for _, r in E1.iterrows():
    if r.sample_id in bin_opp:
        assert bin_opp[r.sample_id] == 1
    bin_opp[r.sample_id] = 1
for _, r in EU.iterrows():
    assert int(r['lean']) == 1
    u_conc[r.sample_id] = 1
assert not (set(bin_opp) & set(u_conc))
for sid, v in bin_opp.items():
    assert v != int(M.loc[M.sample_id == sid, 'gold_binary'].iloc[0]), sid
for sid in u_conc:
    assert int(M.loc[M.sample_id == sid, 'gold_binary'].iloc[0]) == 0
assert all(M.loc[M.sample_id.isin(list(bin_opp) + list(u_conc)), 'role'].ne('nonconcordant'))

idx = M.set_index('sample_id')
cal_ids = set(M.loc[M.role == 'calibration', 'sample_id'])
e1_ids = set(M.loc[M.role == 'e1', 'sample_id'])
# overlap checks
ov1 = sorted(set(E1.sample_id) & cal_ids)
ov2 = sorted(set(EU.sample_id) & cal_ids)
cd_nm1 = sorted(CD.loc[(CD.cell == 'NM-0') & (CD.coder3.astype(str) == '1'), 'sample_id'])
cd_U = sorted(CD.loc[CD.coder3.astype(str).str.startswith('U'), 'sample_id'])
nm_layer_1 = sorted(set(E1.sample_id))
ov_check_1 = set(cd_nm1) <= set(nm_layer_1)
ov_check_2 = set(cd_U) <= set(EU.sample_id)

# ---------------- scenario gold columns ----------------
g = {}
g['T0_primary'] = M['gold_primary']
g['T1_U0'] = M['gold_U0']
g['T1_U1'] = M['gold_U1']
g['T1_lean'] = M['gold_lean']
g['T1_flip_lean(J23)'] = M['gold_flip_lean']
t2a = M['gold_lean'].copy()
for sid, v in bin_opp.items():
    t2a[M.sample_id == sid] = v
g['T2a_lean_binary'] = t2a
t2b = t2a.copy()
for sid, v in u_conc.items():
    t2b[M.sample_id == sid] = v
g['T2b_lean_binary_U'] = t2b
disputed = sorted(set(unres) | set(bin_opp) | set(u_conc))
disp_mask = M.sample_id.isin(disputed).values
assert len(disputed) == 7 + len(bin_opp) + len(u_conc)
OLD_COLS = ['gold_primary', 'gold_lean', 'gold_U0', 'gold_U1', 'gold_flip_lean']
NEW_COLS = ['T2a_lean_binary', 'T2b_lean_binary_U', 'T2_unfav', 'T2_fav']


def gold_for(col, scheme, method_name):
    """Gold series (600) for scenario col; for T2_unfav/T2_fav depends on method prediction."""
    if col == 'gold_primary': return M['gold_primary']
    if col in ('gold_lean', 'gold_U0', 'gold_U1', 'gold_flip_lean'): return M[col]
    if col in g: return g[col]
    R0 = Run(D0, M['gold_lean'])
    p = R0.pp(R0.scheme_pred(scheme)[method_name], '(a)')  # abstain=0
    base = M['gold_lean'].copy()
    ext = p.copy() if col == 'T2_fav' else (1 - p)
    base[disp_mask] = ext[disp_mask]
    return base


def cell_stats(gold, scheme, method_name, mk, R_for_masks):
    """returns dict for one (gold,scheme,pop,method)."""
    R = Run(D0, gold)
    P = R.scheme_pred(scheme)
    m = (R.masks[mk] & R.keep).values
    p = P[method_name]
    y = R.y[m].astype(int).values
    pp = R.pp(p, mk)[m].astype(int).values
    ncov = int(p[m].notna().sum())
    return y, pp, ncov


def boot_ci(y, pp, rng):
    n = len(y)
    idx = rng.integers(0, n, size=(B, n))
    yb, pb = y[idx], pp[idx]
    tp = (yb * pb).sum(1); fp = pb.sum(1) - tp; fn = yb.sum(1) - tp
    den = 2*tp + fp + fn
    und = (tp + fp + fn) == 0
    f = np.where(und, np.nan, 2*tp / np.where(und, 1, den))
    nand = int(und.sum())
    if nand == B:
        lo = hi = float('nan')
    else:
        lo, hi = np.nanpercentile(f, [2.5, 97.5])
    return lo, hi, nand


# =============== positive control (replicate J23 columns) ===============
print('=== RESULTS ===')
print(NOTE)
print(f"seed_file_sha256_ok=True seed={SEED} B={B}; pred_sha256_ok=True; final_labels sha12=4533fc1a863e ok")
ctl = []
for col in ['gold_lean', 'gold_U0', 'gold_U1', 'gold_flip_lean']:
    mine = replica_text_noctl(D0, M[col])
    ref = logtext(os.path.join(J23, f'q7_new_{col}.log'))
    a, b = mine.split('\n'), ref.split('\n')
    mm = sum(1 for i in range(max(len(a), len(b))) if (a[i] if i < len(a) else None) != (b[i] if i < len(b) else None))
    ctl.append((f'{col} vs q7_new_{col}.log', max(len(a), len(b)), mm))
# primary report block compare
Rp = Run(D0, M['gold_primary'])
outp = []
Rp.report('S', outp, True); Rp.report('G', outp, True)
ref_full = logtext(os.path.join(J23, 'J23_q7_primary.log'))
ptxt = '\n'.join(outp)
ctl.append(('primary report block contained in J23_q7_primary.log', 1, 0 if ptxt in ref_full else 1))
ref_boot = [l for l in ref_full.split('\n') if l.startswith('F1_boot ')]

# =============== bootstrap + metrics ===============
rng = np.random.default_rng(SEED)
rows = []
boot_lines = []
ALLCOLS = OLD_COLS + NEW_COLS
SCEN_NAME = {'gold_primary': 'T0_primary', 'gold_lean': 'T1_lean', 'gold_U0': 'T1_U0', 'gold_U1': 'T1_U1',
             'gold_flip_lean': 'T1_flip_lean(J23)', 'T2a_lean_binary': 'T2a_lean_binary',
             'T2b_lean_binary_U': 'T2b_lean_binary_U', 'T2_unfav': 'T2_least_favorable_end',
             'T2_fav': 'T2_most_favorable_end'}
for col in ALLCOLS:
    for scheme in ['S', 'G']:
        for mk in POPKEY:
            for name in METHODS:
                gold = gold_for(col, scheme, name)
                y, pp, ncov = cell_stats(gold, scheme, name, mk, None)
                n = len(y)
                tp, fp, tn, fn = cm(pd.Series(y), pd.Series(pp))
                F = f1_q7(tp, fp, tn, fn)
                lo, hi, nand = boot_ci(y, pp, rng)
                if col in OLD_COLS:
                    boot_lines.append(f"F1_boot {col} {scheme} {POPKEY[mk]} {name} F1={F:.4f} CI[{lo:.4f},{hi:.4f}] n={n} nan_draws={nand}")
                P_ = tp/(tp+fp) if tp+fp else float('nan'); R_ = tp/(tp+fn) if tp+fn else float('nan')
                pl = wilson(tp, tp+fp); rl = wilson(tp, tp+fn)
                rows.append(dict(scenario=SCEN_NAME[col], scheme=scheme, population=POPKEY[mk], method=name, n=n,
                                 covered=ncov, TP=tp, FP=fp, TN=tn, FN=fn,
                                 precision=P_, precision_lo=pl[0], precision_hi=pl[1],
                                 recall=R_, recall_lo=rl[0], recall_hi=rl[1],
                                 F1=F, F1_boot_lo=lo, F1_boot_hi=hi, F1_nan_draws=nand))
# compare boot lines for old columns with J23 log
ctl.append(('F1_boot lines (5 old columns, 80 cells... all) vs J23_q7_primary.log', len(ref_boot),
            sum(1 for a, b in zip(boot_lines, ref_boot) if a != b) + abs(len(boot_lines) - len(ref_boot))))
npass = sum(1 for c in ctl if c[2] == 0)
for lab, n, mm in ctl:
    print(f"CHECK {lab}: lines={n} mismatching={mm} -> {'PASS' if mm == 0 else 'FAIL'}")
print(f"POSITIVE CONTROL (replication of J23 columns primary/lean/U0/U1/flip_lean): PASS={npass} FAIL={len(ctl)-npass}")
print("   plus: J23_q7_primary_copy.py stdout byte-identical to J23_q7_primary.log (done separately, 19347 bytes, 0 differing lines)")
if npass != len(ctl):
    print('=== END RESULTS ===')
    sys.exit(1)

L = pd.DataFrame(rows)

# =============== dispute table ===============
def cat_of(sid):
    if sid in unres: return 'unresolved(7)'
    if sid in bin_opp: return 'concordant_binary_opposite'
    return 'concordant_U_lean1'


recs = []
for sid in disputed:
    r = idx.loc[sid]
    i = M.index[M.sample_id == sid][0]
    cat = cat_of(sid)
    conc_lab = '' if sid in unres else int(r['gold_binary'])
    c3 = 'U' if (sid in unres or sid in u_conc) else bin_opp[sid]
    lean = 1 if c3 == 'U' else ''
    dict_pred = int(r['dictionary_pred'])
    rec = dict(sample_id=sid, layer=r['layer'], role=r['role'], is_calibration=(sid in cal_ids), category=cat,
               concordant_label=conc_lab, coder3_label=c3, coder3_lean=lean, dictionary_pred=dict_pred,
               T0_primary=('' if pd.isna(M.at[i, 'gold_primary']) else int(M.at[i, 'gold_primary'])),
               T1_U0=int(M.at[i, 'gold_U0']), T1_U1=int(M.at[i, 'gold_U1']), T1_lean=int(M.at[i, 'gold_lean']),
               T2a=int(t2a[i]), T2b=int(t2b[i]),
               Dict_T2_least_favorable=int(1 - dict_pred), Dict_T2_most_favorable=dict_pred)
    rec['changed_T2a_vs_T1lean'] = rec['T2a'] != rec['T1_lean']
    rec['changed_T2b_vs_T2a'] = rec['T2b'] != rec['T2a']
    recs.append(rec)
CH = pd.DataFrame(recs)
CH.insert(0, 'note', NOTE)
chp = os.path.join(OUT, 'T2_changes.csv')
# write with leading comment line
with open(chp, 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(NOTE + '\n')
    CH.drop(columns=['note']).to_csv(f, index=False, lineterminator='\n')

# =============== write metrics CSVs ===============
with open(os.path.join(OUT, 'S2_metrics_long.csv'), 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(NOTE + '\n')
    L.to_csv(f, index=False, lineterminator='\n', float_format='%.6f')
# Table 5 dictionary-only (population a; scheme-independent for Dictionary)
D5 = L[(L.method == 'Dictionary') & (L.population == 'a_all600') & (L.scheme == 'S')].copy()
D5['precision_ci'] = D5.apply(lambda r: f"{r.precision:.3f} [{r.precision_lo:.3f}, {r.precision_hi:.3f}]", axis=1)
D5['recall_ci'] = D5.apply(lambda r: f"{r.recall:.3f} [{r.recall_lo:.3f}, {r.recall_hi:.3f}]", axis=1)
D5['F1_ci'] = D5.apply(lambda r: f"{r.F1:.3f} [{r.F1_boot_lo:.3f}, {r.F1_boot_hi:.3f}]", axis=1)
cols = D5['scenario'].tolist()
T5 = D5.set_index('scenario').loc[cols, ['n', 'TP', 'FP', 'FN', 'TN', 'precision_ci', 'recall_ci', 'F1_ci']].T
T5.index.name = 'row'
with open(os.path.join(OUT, 'S2_table5_dictionary.csv'), 'w', encoding='utf-8-sig', newline='\n') as f:
    f.write(NOTE + '\n')
    T5.to_csv(f, lineterminator='\n')
# check dictionary identical across schemes
Dg = L[(L.method == 'Dictionary')]
dict_scheme_equal = bool((Dg[Dg.scheme == 'S'].drop(columns=['scheme']).reset_index(drop=True).drop(columns=['F1_boot_lo', 'F1_boot_hi', 'F1_nan_draws']).equals(
    Dg[Dg.scheme == 'G'].drop(columns=['scheme']).reset_index(drop=True).drop(columns=['F1_boot_lo', 'F1_boot_hi', 'F1_nan_draws']))))

# =============== direction check (P vs R) ===============
opp_count = 0; tie_P = 0; viol = 0; tot = 0
dirs = []
for scheme in ['S', 'G']:
    for name in METHODS:
        for sid in disputed:
            i = M.index[M.sample_id == sid][0]
            base = t2b.copy()
            R0 = Run(D0, base)
            p = R0.pp(R0.scheme_pred(scheme)[name], '(a)')
            res = {}
            for v in (0, 1):
                gg = base.copy(); gg[i] = v
                tp_, fp_, tn_, fn_ = cm(gg.astype(int), p.astype(int))
                Pv = tp_/(tp_+fp_) if tp_+fp_ else float('nan'); Rv = tp_/(tp_+fn_) if tp_+fn_ else float('nan')
                res[v] = (Pv, Rv, f1_q7(tp_, fp_, tn_, fn_))
            dP, dR, dF = [np.sign(round(res[1][k] - res[0][k], 12)) for k in range(3)]
            nz = {x for x in (dP, dR, dF) if x != 0}
            tot += 1
            if len(nz) > 1: opp_count += 1; dirs.append((scheme, name, sid, dP, dR, dF))
            if dP == 0: tie_P += 1
            # direction predicted: gold=pred is favorable => gold 1 is favorable iff pred==1 (for R,F1)
            pr = int(p[i])
            if (pr == 1 and (dR < 0 or dF < 0)) or (pr == 0 and (dR > 0 or dF > 0)): viol += 1
            if (pr == 1 and dP < 0) or (pr == 0 and dP != 0): viol += 1

# =============== unseen counts ===============
seen_cal = M['role'].eq('calibration'); seen_e1 = M['role'].eq('e1')
unseen_df = M[conc & ~(seen_cal | seen_e1)]
unseen_by_layer = unseen_df.groupby('layer').size().to_dict()
unseen_role = unseen_df.groupby('role').size().to_dict()
conc_hit = M[conc & (M.layer == 'hit')]
hit_conc_n = len(conc_hit)
hit_conc_cal = int((conc_hit.role == 'calibration').sum())
hit_conc_tp = int((conc_hit.gold_binary == 1).sum()); hit_conc_fp = int((conc_hit.gold_binary == 0).sum())
unseen_tp = int((unseen_df.gold_binary == 1).sum()); unseen_fp = int((unseen_df.gold_binary == 0).sum())

# =============== RESULTS ===============
print(f"\nUnresolved (7): {' '.join(unres)}")
print(f"concordant_binary_opposite ({len(bin_opp)} paragraphs, deduplicated): "
      + '; '.join(f"{s}[{idx.loc[s,'layer']},{'cal' if s in cal_ids else 'noncal'},{int(idx.loc[s,'gold_binary'])}->{v}]" for s, v in sorted(bin_opp.items())))
print(f"  by layer: {CH[CH.category=='concordant_binary_opposite'].groupby('layer').size().to_dict()}; calibration={sum(1 for s in bin_opp if s in cal_ids)} noncal={sum(1 for s in bin_opp if s not in cal_ids)}")
print(f"concordant_U_lean1 ({len(u_conc)} paragraphs): by layer {CH[CH.category=='concordant_U_lean1'].groupby('layer').size().to_dict()}; calibration={sum(1 for s in u_conc if s in cal_ids)} noncal={sum(1 for s in u_conc if s not in cal_ids)}")
print("  IDs: " + ' '.join(sorted(u_conc)))
print(f"total disputed paragraphs (7 unresolved + {len(bin_opp)} binary + {len(u_conc)} U) = {len(disputed)}")
print(f"OVERLAP CHECK 1: calibration NM-0->1 paragraphs {cd_nm1} are within E1 'labeled 1' list ({sorted(nm_layer_1)}): {ov_check_1}; E1_labeled_1 ∩ calibration = {ov1}")
print(f"OVERLAP CHECK 2: calibration U paragraphs ({len(cd_U)}) {cd_U} all within E1 labeled_U list ({len(EU)}): {ov_check_2}; E1_labeled_U ∩ calibration = {len(ov2)}")
print(f"binary-opposite (7) and U (27) sets disjoint: {not (set(bin_opp)&set(u_conc))}; calibration disagreement rows (10) = {len(CD)}")
print(f"changed paragraphs per scenario (relative to scenario T1_lean): T2a changes {int(CH.changed_T2a_vs_T1lean.sum())} ids: "
      + ' '.join(CH.loc[CH.changed_T2a_vs_T1lean, 'sample_id']))
print(f"  T2b adds {int(CH.changed_T2b_vs_T2a.sum())} more (cumulative {int(CH.changed_T2a_vs_T1lean.sum())+int(CH.changed_T2b_vs_T2a.sum())})")
print(f"  T1_U0/U1/lean: only the 7 unresolved vary: {' '.join(unres)}")
print(f"UNSEEN concordant paragraphs (not independently labeled by third coder; calibration 100 + E1 244 are seen): "
      f"{len(unseen_df)} by layer {unseen_by_layer} by role {unseen_role}; gold TP={unseen_tp} FP={unseen_fp}")
print(f"concordant hit-layer paragraphs: {hit_conc_n} (gold1={hit_conc_tp}, gold0={hit_conc_fp}); in calibration: {hit_conc_cal}; "
      f"not in calibration: {hit_conc_n-hit_conc_cal} (of which practice={int(((conc_hit.role=='practice')).sum())} shown with reference answers, unused={int(((conc_hit.role=='unused')).sum())})")
print(f"all concordant by layer: {M[conc].groupby('layer').size().to_dict()}; seen: near-miss/random 244 E1 (NM 123, RND 121) all independently labeled")
print(f"direction check over {tot} (scheme,method,segment) cells: segments where P/R/F1 prefer opposite gold = {opp_count} ; ties for precision = {tie_P}; violations of 'gold=pred is favorable' = {viol}")
print(f"Dictionary metrics identical across schemes S/G: {dict_scheme_equal}")
print("\n--- Dictionary, population (a) all600 (abstain=0), scheme S ---")
for sc in cols:
    r = D5[D5.scenario == sc].iloc[0]
    print(f"DICT {sc:26s} n={int(r.n)} TP={int(r.TP)} FP={int(r.FP)} FN={int(r.FN)} TN={int(r.TN)} | P={r.precision:.4f} [{r.precision_lo:.4f},{r.precision_hi:.4f}] "
          f"R={r.recall:.4f} [{r.recall_lo:.4f},{r.recall_hi:.4f}] F1={r.F1:.4f} CI[{r.F1_boot_lo:.4f},{r.F1_boot_hi:.4f}]")
print("\n--- all methods, population (a), recall at T2 least favorable end (scheme S / scheme G) ---")
for sc_ in ['S', 'G']:
    for name in METHODS:
        for sn in ['T0_primary', 'T2_least_favorable_end', 'T2_most_favorable_end']:
            r = L[(L.scenario == sn) & (L.scheme == sc_) & (L.method == name) & (L.population == 'a_all600')].iloc[0]
            print(f"M {sc_} {name:10s} {sn:24s} n={int(r.n)} TP={int(r.TP)} FP={int(r.FP)} FN={int(r.FN)} P={r.precision:.4f} R={r.recall:.4f} [{r.recall_lo:.4f},{r.recall_hi:.4f}] F1={r.F1:.4f} CI[{r.F1_boot_lo:.4f},{r.F1_boot_hi:.4f}]")
print("\n--- all methods, all scenarios, populations (a), scheme S and G: full table in S2_metrics_long.csv ---")
for sc_ in ['S', 'G']:
    for sn in ['T2a_lean_binary', 'T2b_lean_binary_U']:
        for name in METHODS:
            r = L[(L.scenario == sn) & (L.scheme == sc_) & (L.method == name) & (L.population == 'a_all600')].iloc[0]
            print(f"M {sc_} {name:10s} {sn:24s} n={int(r.n)} TP={int(r.TP)} FP={int(r.FP)} FN={int(r.FN)} P={r.precision:.4f} R={r.recall:.4f} F1={r.F1:.4f}")
print('=== END RESULTS ===')
