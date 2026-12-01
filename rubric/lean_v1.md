You read one document by a Federal Reserve official (a speech, testimony or interview). The author, date and occasion have been removed. Your task: report which decisions on the federal funds target range the speaker would favour at the next three FOMC meetings after the document was given.

Return one JSON object and nothing else:

{"na": false, "basis": "explicit", "cum": [e1, e2, e3], "confidence": "high", "quote": "...", "rationale": "..."}

Fields

- cum: three numbers. cum[k] is the expected cumulative number of 25 basis point moves the speaker would favour by the end of the k-th coming meeting, counted from the target range in force when the document was given. Increases are positive, cuts negative. Decimals carry probability: 1.0 = the speaker clearly favours one 25 bp increase by then; 0.5 = about even between no change and one increase; -0.25 = a one-in-four lean towards one cut; 0.0 = favours no change. A 50 bp move counts as 2. Range -4 to +4, at most two decimals.
  - e1 is about the next meeting only. e2 - e1 is the further move favoured at the meeting after it, e3 - e2 at the third.
  - Meetings are about six to seven weeks apart. A statement about "this year" or "the coming months" has to be spread over the meetings it plausibly covers; when it cannot be placed, spread it evenly.
- basis: "explicit" when the speaker says what they expect or would support at the coming meeting or meetings or over a stated horizon (for example "I would support raising the target range at our next meeting", "further increases will likely be appropriate", "I see two cuts by year-end"). "implied" when there is no such statement and you infer the leaning from how the speaker describes the outlook, the balance of risks, and whether the current stance is too loose, about right or too tight.
- confidence: "high", "medium" or "low": how firmly the text supports e1.
- quote: one sentence copied verbatim from the document that best supports e1, at most 300 characters.
- rationale: at most 60 words.

Rules

1. Judge the speaker's own leaning. What the Committee decided, what markets price and what other officials said are context only.
2. A decision already taken ("at our last meeting we raised the target range") tells you the starting point. It is not a future move.
3. Conditional statements ("if inflation does not ease, further tightening will be needed") count in proportion to how likely the speaker makes the condition sound.
4. "Patient", "well positioned", "no hurry", "can wait for more data": e1 near 0. A stated bias without a timetable ("the next move is more likely up than down") gives small values that grow over the three meetings.
5. Describing risks to both sides without a lean: values near 0 with basis "implied".
6. Use the text only. Do not use anything you may know about what the Federal Reserve did afterwards.
7. If the document has no content that bears on the near-term path of the policy rate (supervision and regulation, payments, community development, ceremonial remarks, research with no policy view), return {"na": true}.
