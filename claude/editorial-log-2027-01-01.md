# Editorial log — 2027-01-01 (Fri) — plan item 7/12

Guard: no post dated 2027-01-01 before this run. GROWTH.md: no fix-only/refresh-only instruction set after Dec 16 (the Dec 25 trigger predates the owner decision). Author: John Marshall (Dec 30 post was Craig Leslie).

## Keyword (Ubersuggest, locId 2840, data to Nov 2026)
primary keyword | volume | SD | trend | intent
- is chatgpt safe for confidential information | 390 | 38 | rising: Sep–Nov 590/590/390 (avg ~523) vs Nov 2025 320; 12-mo avg ~375 | informational
- is chatgpt confidential | 480 | 30 | — | informational (FAQ + H2 wording)
- is chatgpt private | 1,600 | 43 | — | informational (covered in post 6; not targeted)
- what not to share with chatgpt | 50 | 29 | — | informational ("never-paste list")
- chatgpt confidential information | 30 | 36 | — | —
Calls used: 5.

## Information gain (top results: ESET 2026 guide, Proton, Surfshark, NordVPN, Keeper)
1. "Already pasted it?" steps by data type (password, card, bank, SSN, UK NI/Cifas, licence, work files, other people's data). ESET and Proton have none.
2. Full clean-up of the chat itself with exact taps: delete + "Also delete files" checkbox, memories survive chat deletion, shared links, Gemini reviewed chats not deleted.
3. A labelled before/after redaction example with placeholders (competitors only say "anonymise").
4. Personal vs work account in plain words (OpenAI business-data promise is a contract with the employer) and the HHS line that HIPAA stops applying once you send records to a non-covered app.

## Fact-check (claim | verbatim / value | source | date | scope)
- Delete steps | "Select the more options menu (•••)… Select Delete. Confirm the deletion." | help.openai.com/en/articles/8809935 | checked 2027-01-01 | all plans
- After deletion | "removes it from your account view immediately" / "schedules it for permanent deletion from its systems within 30 days"; exceptions "already de-identified and disassociated from your account" or "must retain it longer for security or legal obligations" | same | 2027-01-01
- Files | "Also delete files uploaded or created in this chat" → files moved to Trash; unticked, Library files stay | help.openai.com/en/articles/8983778 | 2027-01-01
- Temporary chat kept up to 30 days "for safety purposes" | same + openai.com/index/how-chatgpt-protects-privacy (2026-05-06, logged 2026-12-30)
- Shared links | Settings > Data controls > Shared links > Manage; "Deleting a conversation removes its shared conversation link." | help.openai.com/en/articles/7943629 | 2027-01-01
- Memory | "Deleting a chat doesn't erase its memories; you must delete the memory itself." "(Settings > Personalization > Manage Memory)" | openai.com/index/memory-and-new-controls-for-chatgpt | 2024-02-13, upd 2025-06-03 | QUALIFIED: help page 8590148 client_error; menu path may have moved
- Business data | "By default, we do not use your business data for training our models." Business, Enterprise, Healthcare, Edu, Teachers, API | openai.com/enterprise-privacy | stored 2026-12-31
- Health | dated 2026-01-07; "Conversations in Health are not used to train our foundation models."; "separate memories"; "It is not intended for diagnosis or treatment."; early access "outside of the European Economic Area, Switzerland, and the United Kingdom"; "launching to U.S. users 18 and older" | openai.com/index/introducing-chatgpt-health | US
- HIPAA | "the information is no longer subject to the protections of the HIPAA Rules" | hhs.gov access-right-health-apps-apis Q1 | US
- Gemini | "Please don't enter confidential information that you wouldn't want a reviewer to see or Google to use to improve our services…"; reviewed chats "are not deleted when you delete your history", kept up to three years | support.google.com/gemini/answer/13594961 | stored 2026-12-30
- NCSC | "not to include sensitive information in queries to public LLMs" | ncsc.gov.uk blog | 2023-03-14 | UK
- IdentityTheft.gov checklist (SSN: free credit reports, "Consider placing a credit freeze", "file your taxes early"; password: change, change reused; card: "cancel your card and request a new one", update automatic payments; bank: "close the account and open a new one"; licence: "Contact your nearest motor vehicles branch") | identitytheft.gov/assets/pdf/Data_Breach.pdf (dated 2015) | linked as identitytheft.gov/Info-Lost-or-Stolen | US
- Credit freeze free; Equifax, Experian, TransUnion | consumer.ftc.gov/free-credit-freezes-are-here
- Cifas | "warning flag against your name"; "£30 for two years"; 24 months | cifas.org.uk/pr | stored 2026-12-31 | UK
- Report Fraud 0300 123 2040, 101 Scotland, 159 | SOURCES.md (verified 2026-12-18/23)

Removed/rewritten in skeptical pass: "companies often have rules about reporting a leak quickly" (unsourced → removed); "most of the time nothing bad happens" (unsourced → removed); "watch for accounts opened in your name" on licence row (not in source → removed); bank row aligned to FTC wording; "Health isn't offered in the UK" → "early access left out the UK". Before/after letter labelled as made-up.

Internal links: to is-chatgpt-safe (x2), report-scam-text-messages, ai-scam-calls. From: is-chatgpt-safe ("Fine, think twice" section).
Cover: Kelly Sikkema, tLqtcDZltPs (free), previewed: tax form, checklist, calculator, laptop; no logos.

## Next-session candidates (plan items, in order)
1. Coinbase Scam Text: How to Spot Fake Withdrawal Texts | coinbase scam text 1,000 / SD 29 (Dec 16 data) | people getting "withdrawal" or login-code texts they didn't request | Coinbase help (scams/"Coinbase will never"), FTC crypto scams, IC3, NCSC | "Coinbase will never…" list + steps if you shared a code or moved crypto; say clearly Coinbase is being impersonated
2. How to Know If Your Phone Is Hacked | 9,900 / SD 30 stable; hacked phone signs 590 / SD 19 | worried phone users | Apple (102560, Safety Check), Google Play Protect, FTC, NCSC | real-sign vs harmless-glitch table; diagnosis only
3. Hacked Phone: What to Do in the First 10 Minutes | 590 / SD 36 | people who think they're compromised | Apple, Google, FTC IdentityTheft.gov, NCSC | first-10-minutes checklist + iPhone/Android steps; must not repeat item 2
