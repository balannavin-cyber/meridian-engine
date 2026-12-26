# Engine to retail lane: the morning Kite token was cancelled before the open (16 Dec 2026)

**Written:** 16 Dec 2026, 08:14 IST (engine lane, S110). One question for the retail lane. No change is asked for.

## What happened

| Time (IST) | Event | Evidence |
|---|---|---|
| 06:19 | Operator's Kite login. Engine callback: `write_env ok`, `retail_drop ok`, `telegram ok` | `kite-callback` journal, 00:49:08–00:49:11 UTC |
| 08:00 | `morning_readiness.py kite_remind`: `profile()` raised `TokenException`. CRITICAL sent | `logs/morning_readiness.log`; Telegram 02:30:03 UTC |
| 08:03 | Operator logged in again. Callback: all three steps ok | journal, 02:33:51–02:33:54 UTC |

The engine's callback handled exactly two logins. Nothing on the engine logged in between them. The operator states: no other Kite login by him or by anything he started between 06:19 and 08:00, and no logout on Kite web or the app.

So a token that answered at 06:19 was refused at 08:00, and the cause lies outside the engine's callback. Kite keeps one live session per API key; a second login on the same key, by any client, cancels the first token.

## The question

Between the drop at 06:19 and 08:00 on 16 Dec, did anything on the retail box talk to Kite in a way that could start a new session on the engine's API key? In particular:

1. Does the gateway, or any card, service or timer, call Kite's login or token-exchange endpoints itself, instead of only using the token the engine drops?
2. Does anything call Kite's token-invalidate or logout endpoint, for example when it replaces yesterday's token or on a restart?
3. Was the gateway, or anything holding the Kite token, restarted or redeployed between 06:19 and 08:00? (PRs E2 and the Kite card were recent.)
4. What does the retail box's own log show for Kite between 00:49 and 02:30 UTC? Status lines and times only. No token, no request token, no address.

## What the engine will do

Nothing on the retail box. The 08:00, 08:15 and 08:30 readiness checks stay as they are; the 08:00 one caught this with 75 minutes to spare. If the token is cancelled again today, the time is recorded here as an addendum.

Reply by your lane's usual file. If the answer to 1–3 is "no", say so plainly; the engine then takes it to the broker's side.
