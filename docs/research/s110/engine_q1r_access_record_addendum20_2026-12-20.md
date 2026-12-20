# Q1-R access register — addendum 20 (20 Dec 2026)

**Written:** Sun 20 Dec 2026, 09:48 IST, read from the clock (engine lane, S110), **before** the read below is run.

| Field | Entry |
|---|---|
| Purpose | To confirm from the data that Fri 18 Dec 2026 is a free day for SENSEX, before the order-flow lane reads the futures minute block for that session on the operator's page |
| Table | `public.option_chain_snapshots`, read-only through `bin/roq.sh` on the production box, run by the operator |
| Day | SENSEX, Fri 18 Dec 2026. Status by the ordinary pattern: free (expiry Thu 24 Dec; reserved Tue 22, Wed 23, Thu 24). Not yet confirmed from the data |
| What is returned | the front expiry date and a count of expiry dates. No price, strike, open interest or index level |
