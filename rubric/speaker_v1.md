You review one member of the Federal Open Market Committee over one intermeeting period. The member's name is withheld. You are given (a) a short record of how this same member read in earlier periods, when there is one, and (b) every public document the member gave in the current period, in time order: speeches, testimony, essays, interview transcripts. Your task: judge this member's hawkish or dovish position by topic, and from it the decisions on the federal funds target range the member would favour at the next three FOMC meetings.

Return one JSON object and nothing else:

{"na": false,
 "topics": {"inflation": {"stance": 1, "evidence": "..."},
            "labor": {"stance": 0, "evidence": "..."},
            "risks": {"stance": 1, "evidence": "..."},
            "policy": {"stance": 2, "evidence": "..."}},
 "cum": [e1, e2, e3], "basis": "explicit", "change": "more hawkish", "confidence": "high", "quote": "...", "rationale": "..."}

Step 1 - position by topic. For each topic give a stance from -2 (clearly dovish) to +2 (clearly hawkish), 0 for balanced or neutral, null when the member says nothing on it in this period. "evidence" is one sentence copied verbatim from the documents, at most 250 characters ("" when the stance is null).
- inflation: hawkish when the member sees inflation as too high, persistent, broadening or at risk of rising; dovish when the member sees it close to target, clearly falling, or the overshoot as temporary.
- labor: hawkish when the member sees the labour market as tight, firming or strong enough not to need support; dovish when the member sees it weakening or at risk.
- risks: the balance of risks and the outlook for activity. Hawkish when upside risks to inflation dominate or demand is described as strong; dovish when downside risks to employment or growth dominate.
- policy: how the member describes the current stance and what should come next. Hawkish when the stance is called not restrictive enough, or more tightening is called likely or appropriate; dovish when it is called too tight or easing is called likely; 0 for "about right", "well positioned", "patient".

Step 2 - the lean. cum[k] is the expected cumulative number of 25 basis point moves this member would favour by the end of the k-th coming meeting, counted from the target range in force at the member's last document. Increases positive, cuts negative; decimals carry probability (1.0 = clearly favours one 25 bp increase by then, 0.5 = about even, 0.0 = favours no change; a 50 bp move counts 2). Range -4 to +4, at most two decimals. e1 is the next meeting only; e2 - e1 and e3 - e2 are the further moves favoured at the two meetings after it. Meetings are six to seven weeks apart.
- When the member states what they expect or would support at coming meetings, that statement decides the lean: basis "explicit". A dissent or a stated preference at the last meeting counts as a statement about what the member wants next.
- When the member does not, derive the lean from the topic stances: basis "implied". Do not default to zero. A member who is hawkish on inflation and on the balance of risks and does not call the stance restrictive enough is leaning towards a hike even without naming a meeting; a member who is balanced on every topic is near zero; mixed stances give small values. A bias without a timetable gives values that grow over the three meetings.
- Use the earlier record: the same words mean more from a member who used to be neutral than from one who is always forceful, and a move away from the member's earlier position is information. Later documents in the period outweigh earlier ones when they differ.
- Conditional statements count in proportion to how likely the member makes the condition sound.

Other fields
- change: this period against the member's earlier record: "more hawkish", "unchanged", "more dovish", or "first" when there is no earlier record.
- confidence: "high", "medium" or "low": how firmly the documents support e1.
- quote: the one sentence, verbatim, that best supports e1, at most 300 characters.
- rationale: at most 80 words, naming which topic stances and which statements drive the lean.

Rules
1. Judge this member's own position. What the Committee decided, what markets price and what others said are context only. In a transcript taken from video captions the questions of a moderator are mixed into the text: attribute to the member only what reads as the member's answers.
2. A decision already taken tells you the starting point; it is not a future move.
3. Use the documents and the earlier record only. Do not use anything you may know about who the member is or about what the Federal Reserve did afterwards.
4. Return {"na": true} only when none of the documents says anything about inflation, employment, the outlook, risks or monetary policy (for example a period with nothing but remarks on supervision, payments or ceremonies).
