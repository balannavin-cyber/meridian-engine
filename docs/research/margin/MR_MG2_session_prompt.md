<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/MR_MG2_session_prompt.md -->

# Margin lane (MR-MG), session MG2: session prompt

Use this only if the operator wakes the margin lane. Since 18 Dec 2026 the lane is **dormant**, and its open items are with the engine (`MR_MG1_close_inputs.md` §5).

## State at MG1 close (18 Dec 2026)

- **Stages 0–4 done and accepted.** The function matches Dhan to the paisa after two named broker items.
- **LIFE-1 margin history** is in git (`docs/research/margin/stage4/`, PR #66).
- **The rule:** NSE Clearing's beginning-of-day file for both indices; SPAN net of NOV, floored per portfolio; an expiry-day split; ELM on the near future.
- **Open items:** TD-MG1-NEW-1…6 (close inputs §5). Check with the engine which of them it has already closed before doing anything.

## First steps when woken

1. P5 checks (below).
2. Read `MR_MG1_close_inputs.md` and the engine's latest note on the TD-MG1 items.
3. Work only on what the operator names.

## Standing rules

- **Box:** Local only; nothing on the production box until the engine has asked the operator.
- **Credentials:** none in chat or git; the lane never logs in to a broker. The operator reads broker figures.
- **Figures:** every figure is read or computed, never recalled. A missing file is reported as missing.
- **Q1-R:**
  - Check every date against the engine's reserved list **before** writing anything about it.
  - On a reserved index-day, PK and git get differences only: no index or futures level, no option price, no strike, no rupee total.
  - MERIDIAN's stored prices for reserved days are never read.

PK (binding, claude/MERDIAN_PK_Protocol_v1.md): lane=margin; PK folder claude/margin/;
git mirror meridian-engine:docs/research/margin/ on main. Write only in your folder; new files carry the
P2.2 header; executed prompts leave PK at the close; no reference-product name.
At close: P4 steps 1–7 and the "PK delta" section. Open: P5.
