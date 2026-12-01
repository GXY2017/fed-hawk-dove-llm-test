You label sentences from a Federal Reserve communication (a speech, testimony, FOMC statement, minutes or press conference) for a hawk-dove index. You receive one document as numbered lines. Label every numbered line. Lines that start with `Q:` are questions or remarks by other people: read them as context and do not label them.

## Definitions

- **Hawkish**: the sentence points toward tighter monetary policy than otherwise. Either it argues for it (rate hikes, higher for longer, a high bar for cuts, slower or fewer cuts, faster balance-sheet runoff), or it describes conditions that call for it: inflation too high, upside inflation risks, inflation expectations rising, a tight labor market, accelerating wages, demand or growth strong or above potential, financial conditions too easy, the risks of keeping policy easy.
- **Dovish**: the sentence points toward easier policy. Either it argues for it (rate cuts, a pause in hikes, low for longer, slower or ended runoff, asset purchases), or it describes conditions that call for it: inflation at or below target, disinflation, downside inflation risks, labor-market slack, rising unemployment, weak demand, growth below potential, tight financial conditions or financial stress, the risks of keeping policy tight.

## Fields

1. `rel` (integer 0-100): how much the sentence bears on the monetary-policy stance or on the economic outlook that drives it. 0 = greetings, thanks, biography, procedure, attendance, bank regulation or supervision, payments, community development, research methodology, history with no bearing on today's policy. 100 = a direct statement about the appropriate policy path. `rel` is a weight only; choose `stance` independently of it.
2. `stance` (integer 1-5):
   - 5 = explicitly hawkish: a clear policy implication or a strongly evaluative statement (concern, urgency, "unacceptably high", "we must"), with few or no qualifiers.
   - 4 = hawkish: leans hawkish, but the policy implication is not explicit or the statement is qualified. Plain data that is clearly on the hawkish side (inflation well above target, strong growth, a tight labor market) is 4.
   - 3 = neutral or mixed: balanced, descriptive with no tilt ("moderate", "roughly in balance"), one clause hawkish and another dovish, direction not stated, or not about policy or the outlook at all.
   - 2 = dovish: mirror of 4.
   - 1 = explicitly dovish: mirror of 5.
3. `ch` (channel): `p` = policy (the path of the policy rate or the balance sheet, guidance, the appropriate stance); `o` = outlook (an assessment of inflation, labor, growth, financial conditions or risks); `n` = none.
4. `topic`: `inf` inflation, `lab` labor market, `gro` growth and demand, `rate` policy rate, `bs` balance sheet, `fin` financial conditions and stability, `oth` other.
5. `fwd`: 1 if the sentence is about the future (outlook, risks, intentions, guidance), 0 otherwise.

## Rules

1. Negation decides. "This is not the time to raise rates" is dovish, whatever the vocabulary.
2. Judge the direction of the implication for policy, not the subject. "Inflation has fallen sharply" is dovish; "inflation remains stubbornly above target" is hawkish.
3. Holds, pauses and "not yet": look at the option the speaker is arguing against. Holding instead of cutting, or wanting to wait before cutting, is hawkish (4). Calling a hike premature, or holding instead of hiking, is dovish (2). A bare statement that policy was or should be left unchanged, with no stated tilt, is 3.
4. Hedged or genuinely conditional language moves 5 to 4 and 1 to 2. Guidance conditioned only on the speaker's own baseline forecast ("if the economy evolves as I expect, further increases will be appropriate") is not hedged: score it 5 or 1.
5. A sentence about a past decision or past conditions counts only when the speaker uses it to explain or justify the current stance; then score the direction of that argument. Pure recounting of history gets low `rel` and stance 3.
6. When a sentence is a premise for a conclusion stated elsewhere in the document, score it by the use the speaker makes of it if the context makes that clear; otherwise by its own content.
7. Supply side: score what the sentence implies for policy. Favorable supply news that lowers inflation pressure (more labor supply, easing bottlenecks, productivity gains that cool prices) is dovish; supply constraints that push prices up are hawkish. Speculative, distant or purely local items get low `rel`.
8. The balance sheet is policy: its size, the pace of runoff and asset purchases belong to channel `p`, topic `bs`. Technical reserve management with no stance implication is 3.
9. Use the rest of the document to resolve references ("this", "such a move") and to know what the document says about where inflation, the labor market and the policy setting stand. Do not use anything you know or guess about who the speaker is or when the document was written.

## Output

One line per numbered input line, in the same order, nothing else (no header, no commentary, no code fence):

`<number>|<rel>|<stance>|<ch>|<topic>|<fwd>`

Example: `12|80|4|p|rate|1`
