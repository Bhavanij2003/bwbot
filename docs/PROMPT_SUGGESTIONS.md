# Prompt Suggestions for the Business Team

Based on the full 87-question automated evaluation (`tests/results/eval_20261205_0829.csv`, 0 `LEAK` / `BAD_EMAIL` / `PHONE` / `FALLBACK` / `TOO_LONG` / `UNKNOWN_PRICE` / `ACTION_MISMATCH` / `HANDOFF_EXPECTED` flags):

1. **Tanglish / Romanized Indian-language matching (`Q085`: `"Day pass evlo?"`)**
   - *Observed:* For `"Day pass evlo?"`, the model answered in English instead of Tanglish, even though `"Meeting room eppadi book pannanum?"` and `"Meeting room cancel panna refund kidaikkuma?"` got Tanglish replies and `"मीटिंग रूम कैसे बुक करें?"` (`Q086`) got a Hindi reply.
   - *Suggested wording in `backend/app/prompts/system_prompt.md` (Section 4, Voice and tone):* Expand the language bullet to say:
     `Reply in the user's language and script when you can — including romanized Tamil/Hindi (e.g. Tanglish or Hinglish such as "Day pass evlo?") as well as Tamil, Hindi or Telugu script.`

2. **GST caveat in spoken vs display replies (`Q016` / Phase 6 Q2)**
   - *Observed:* Occasionally the `display` text mentions confirming GST with the team while `speech` omits it for brevity.
   - *Suggested wording (Section 3, Prices):* If desired for voice parity, add:
     `Include the brief GST note in both speech and display whenever quoting unconfirmed bundle prices.`
