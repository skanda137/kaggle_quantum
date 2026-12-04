# Quantum circuit compilation: state of play (2026-12-05)

Written so the work survives a machine switch (the Windows/WSL setup was lost on 2026-12-02). Everything below is from our own runs unless marked "reported".

## Where we stand
- Best submitted: ozertuu V106 set via the repack notebook, Kaggle public 33.62344 (submitted 2026-12-04 17:44). Earlier: Alex Chilton v51 = 33.25737.
- Top of board: reported 34.957 (Nov 30), 35.27 (screenshot, Dec 4). Gap about 1.3 to 1.7 GM. Not verified by us; check the live leaderboard.
- Own verified gains: none. All our scores are public sets (Apache-2.0 NOTICE chains, Syed Asad Ali first). Prize chance on this competition: low (<=5%).

## The 33.62 set (pins in pins_33_62344.json)
- dqi.kmb 1,014,609,960 B sha256 3fb3bafb43fe78f55c2d3f8b8ca996dd20738f177992cef3fca227b481ffcc0f
- invsqrt.kmb 300,783 B sha256 19ac00a3612d1d20489b842bd9b4796d2a7f8e174d67fe924612db7b58aca7e1
- dfthcsos/submission.npz sha256 27ee56ef73830f650df811f3a1883270337d6b8cb9c0c2c0617dbb3b7bf2fb40
- Repack zip 151,341,059 B sha256 9654da5bdfbd885c0e3f1c941094978d4e29a02df697899f792c91b3aa7b0364 (parent zip hash not known).
- Costs (official verifiers, salt survey-01): invsqrt Q36 60,127.75; chemistry Q405 T 12,872 cost 244,296,643 (loaders 3,225/pass, state prep 6,422, lambda_eff 46.8615); dqi Q900 mean Toffolis 316,116.
- GM at 0 dqi failures 33.624; expected about 33.60 on a fresh draw.

## DQI failure facts
- One failed shot costs about 0.05 GM (R(0)=1.19126 -> R(1)=1.19673).
- Failures are deterministic in the input syndrome: same inputs fail on v51 (b183c793) and the 33.62 dqi under every simulator seed. Signature: value error, weight 32-33, ~half of 840 syndrome bits wrong, ancillas clean.
- Rate: 33.62 dqi 8 failures in 10 salts; v51 3 in 10; pooled about 0.55 per draw (95% range ~0.27-0.98).
- Classical candidate scan (pre-registered) rejected every candidate. A decoder fix is worth at most ~0.028 GM (~800 Toffolis); not pursued.
- Verifier seeds each file's shots from its own sha256 + salt, so different files on the same salt name get different shots.

## Chemistry findings
- State prep depends only on integer shape (R,B,C) of W, N=76, brot=7, KEEP_BITS=10. 33.62 set has C=45 (v51: 46): -78 Toffolis.
- C=44 pre-test: dropping any single term without refit gives error_1 1,343-5,107 mHa (limit 20): stopped. Method tried only; a refit could in principle do better, the fork reports C=44/43 break the limit.
- One chemistry Toffoli ~ +0.00087 GM at 33.6.

## Process lessons
- Kaggle draw is fixed per file hash; identical bytes give identical public score.
- Hash check is the only gate to submit; local salts do not predict Kaggle's draw.
- Private board decides winners (per the pasted rules); public draw is not what pays.
- Rules still to read on the Timeline/Rules pages: final-submission deadline, team-merger deadline, best-of-two final scoring, public-code-sharing clause, winner licence and "original work" (C.14.a) warranty.
- Agent rules: never submit, never touch Kaggle credentials, no edits to any .kmb without explicit go-ahead, no git push or co-author trailers.

## Open items
1. Read final-selection and deadline rules.
2. Finals: this set (exact bytes) + optional dqi commuting-CX-swapped copy (needs official verifier check; worth about +0.01).
3. Watcher: needs Kaggle token in WSL; flag any public set above 33.7 or any task cost down >3%.
4. Credits: CREDITS.md has the fork's summary; check against ozertuu V106 page before any public post.

## Updates
- 2026-12-05: final-submission deadline 2027-01-20 (confirmed by the user). Team is complete: no merger. The final-selection rule (best of the two selected?) is still to be read from the Rules page.
- 2026-12-05: invsqrt width (36 is the peak, 174 busy stretches) and error margin (minimax-flat, nothing left) checked and closed; see results.md.
- 2026-12-05: final-selection rule. The user: "The top 2 scores from our submissions are taken into consideration." This is their summary; the page they pasted was Kaggle's general Competitions help page, which says nothing on how finals are scored. Read as Kaggle's usual rule: the better private score of the two selected finals counts. So the dqi swapped copy (swap feasibility in results.md) goes ahead as the second final, built a few days before 2027-01-20 after the user's go-ahead. Both finals are selected by hand, whatever their public scores. Expected gain about +0.01 to +0.02 GM (advisor); a Poisson check (0.55 failures per draw, 0.05 GM each) gives +0.018, range 0.011 to 0.026. If a better public set appears first, the plan changes.
