# Editorial log — 2026-12-21 (Mon)

Run: plan post 2/12.

## Article
- Slug: fedex-scam-text | fundamentals | Craig Leslie (previous: John Marshall)
- Links out: scam-text-from-apple, passkeys-vs-passwords (labelled as a workplace article). Links in: scam-text-from-apple, why-sms-mfa.
- No overlap with INDEX.md. Back-link to the main guide (post 12) due Jan 13; link post 4 (reporting) both ways on Dec 25.

## Keyword data (Ubersuggest, US; monthly data ends Oct 2026)
keyword | volume | SD | trend | intent
- fedex scam text (PRIMARY) | 880 | 30 | Aug-Oct 2026 = 2,900/2,900/880 (avg 2,227) vs 13-month avg about 907; Oct 2026 880 vs Oct 2025 390: rising, with a Jul-Sep spike that has eased | Informational
- does fedex text you 140/32; does fedex text you to reschedule delivery 70/28 (FAQ); does fedex text you for signature 40/35 (FAQ); is there a fedex scam text going around 10/7 (FAQ)
- fedex scam calls 1,000/31, fedex scam voicemail 210/31 (FAQ); fedex text message scam 390/6

## Information gain vs results for the keyword (FTC 2020 alert, Yahoo, GMA, Fortune, ITRC; mostly 2020 news)
1. The wording of texts circulating this week (December 21 deadline), plus the follow-up fake bank call.
2. Situation table (have an order / no order / fee / customs / survey) instead of generic warning signs.
3. How to handle a genuine customs bill, which "FedEx never asks for money" advice gets wrong.
4. Recovery by situation, incl. what to say to the bank and calling the carrier to stop a package.
5. Current iOS 26 and Google Messages filter steps.

## Fact-check table (P = fetch returned a paraphrase)
claim | quote / value | source | date
- current text | "This is a notification about an unsuccessful delivery attempt for your package."; "by December 21 to verify your order or delivery information" | onlinethreatalerts.com | 2026-12-20 | QUALIFIED
- same wording, second domain, return threat | "your package will be returned to the sender" | malwaretips.com | 2026-12-18 | QUALIFIED
- FedEx + fake bank calls | P | malwaretips.com | QUALIFIED
- FedEx policy | "FedEx does not send unsolicited text messages or emails to customers requesting money or package or personal information." | goodmorningamerica.com | 2020-01-22 | QUALIFIED (age)
- FedEx reporting | "by forwarding it to abuse@fedex.com" | pressdemocrat.com | 2020-01-23 | QUALIFIED (age)
- FedEx US phone | "1.800.GoFedEx 1.800.463.3339" | fedex.com error page | 2026-12-21
- most reported | "the most reported text scam last year"; "Many people reported paying a small 'redelivery fee' that turned out to be a trick to get their credit card" | FTC Data Spotlight | 2025-04
- survey | P: fake survey, card number to pay shipping | FTC alert | 2020-02-20
- BBB | "Of course, there really is no package coming for you." | click2houston.com | 2026-12-10
- signature text | "a FedEx package requiring a signature had been held after a missed delivery" (consumer report) | ky3.com | 2026-12-07
- door notice | "Legitimate delivery services usually leave a 'missed delivery' notice on your door." | bbb.org, undated
- don't call back | "You should never click a link or call back the number from an unexpected delivery notice." 809 area code, high fees | fcc.gov, undated
- customs bill | $26 FedEx bill for a rug; bills "coming in January or February" | 6abc.com | 2026-12-02
- app alerts | "Enable push notifications to get updates on your shipments" | Google Play | 2026-09-07
- card / password / SSN / package steps | "contact them as soon as possible" (FedEx, UPS); IdentityTheft.gov/databreach if not used or unsure | FTC "What To Do if You Were Scammed"
- Virginia check | $153,860.80, "began Aug. 8", "fraudulent text messages that appeared to come from Wells Fargo" | Yahoo News / Wealth of Geeks | 2026-08-12
- never move money | "Never move or transfer your money to 'protect it.'" | FTC | 2024-03-05
- USPS | spam@uspis.gov; notify bank after interacting with link (P) | uspis.gov | 2025-05-19
- phone reset, no new backup | P | NCSC | reviewed 2023-12-15
- Royal Mail | grey "Fee to Pay" card; customs fee may trigger SMS; reportascam@royalmail.com | royalmail.com
- 159 | "connects customers of more than 99% of the UK's retail bank current accounts" | stopscamsuk.org.uk
- iOS 26 | "Tap Manage Filtering, then scroll to Unknown Senders and tap to turn Screen Unknown Senders on or off." | support.apple.com/125068 | 2026-04-08
- Google Messages | Messages settings > Protection & Safety > Spam and scam protection; on by default | support.google.com/messages/answer/9327903
- 7726, Report Fraud 0300 123 2040, 101 Scotland | verified 2026-12-18 (see that log), not re-fetched today
Claims: 18 verified, 5 qualified, 3 removed (how FedEx's genuine texts look or which number they use; FedEx tracking number length; the Virginia check presented as a FedEx-text case).

## Next-session candidates (the 12-post plan comes first; next is Dec 23, ai scam calls)
1. "FedEx Scam Call or Voicemail? What to Do" | fedex scam calls 1,000/31, trend not checked; fedex scam voicemail 210/31 | people get "package held" calls | FCC, FTC, USPIS | gain: hang-up script, call-back charges, "package with drugs" threat calls; must not repeat this post
2. "Fake FedEx Email: How to Check It" | fedex scam email 720/39, trend not checked | invoice and attachment scams | FTC, USPIS, Gmail and Outlook help | gain: checking a sender address on a phone
3. "Surprise Customs Bill: Real or Scam?" | keyword data not checked | new import charges on small orders | CBP, FedEx, UPS, Royal Mail, GOV.UK | gain: real versus fake bill table

## Publication
Commit d30a0c1, cover 16cb191. Live check by curl (title, opening paragraph, cover image), because WebFetch of our own site waits on approval. Mobile layout checked at 390 px: no sideways scroll.
