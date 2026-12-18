# Editorial log — 2026-12-18 (Fri)

Run: plan post 1/12 (everyday-reader plan, owner decision 2026-12-16).

## Article
- Slug: scam-text-from-apple | fundamentals | John Marshall (previous: Craig Leslie)
- Links out: passkeys-vs-passwords, mfa-fatigue (both labelled as workplace articles). Links in: mfa-fatigue, why-sms-mfa.
- No overlap with INDEX.md. Back-link to the main guide (post 12) is due on Jan 13; link posts 2 and 4 both ways as they go live.

## Keyword data (Ubersuggest, US; monthly data returned ends Jun 2026)
keyword | volume | SD | trend | intent
- scam text from apple (PRIMARY) | 1,900 | 7 | Apr-Jun 2026 = 1,600/1,000/1,900, avg 1,500 vs 13-month avg about 1,823; Jun 2026 below Jun 2025 (2,900): stable since Sep 2025 after a Jul 2025 spike (4,400) | not given (informational)
- apple pay scam text 1,600/31; apple scam text 1,300/32; apple pay scam text message 880/32
- does apple send text messages about unusual activity 720/39 (H2 + FAQ); apple security alert text message 590/38; apple support text message 390/50; will apple support text you 140/43 (FAQ)

## Information gain vs results for the keyword (Apple Community threads, AARP, Fox/CyberGuy, Malwarebytes)
Note: results were mostly Apple Community threads, which redirect and could not be read; compared with AARP, Fox and Malwarebytes.
1. Table separating real Apple texts (codes, account-change notices) from scams, instead of "Apple never texts".
2. Current taps for Wallet, App Store purchase history, Apple Account devices.
3. "What happened to you" recovery steps by situation, with US and UK contacts.
4. Word-for-word hang-up script and a family message to copy.

## Fact-check table (quotes as returned by WebFetch; P = fetch returned a paraphrase)
claim | quote / value | source | date
- hang up | "If you get an unsolicited or suspicious phone call from someone claiming to be from Apple or Apple Support, just hang up." | support.apple.com/102568 | 2026-06-15
- caller ID | "Scammers use fake Caller ID info to spoof phone numbers of companies like Apple." | same
- never asks | "Apple never asks for this information to provide support."; "Apple will never ask you to log in to any website, or to tap Accept in the two-factor authentication dialog." | same
- disable security | "Sometimes, scammers will ask you to disable security features, such as two-factor authentication or Stolen Device Protection." | 102568 (en-ie)
- report text | "To report a suspicious SMS text message that looks like it's supposed to be from Apple" + screenshot to reportphishing@apple.com (P) | 102568
- Apple notices | "notifies you by email, text, or notification when changes are made to your account" | support.apple.com/en-ng/102614 (2024-09-16); same in Personal Safety guide
- codes | "You'll get a text message or phone call from Apple with your verification code." | 102606 | 2025-12-18
- unrequested code is a warning sign | P | 102560 | 2025-12-05
- don't allow | "select Don't Allow to block the sign-in attempt" | Personal Safety guide
- Wallet | "On your iPhone, open the Wallet app." "Tap a card to see a list of your latest transactions."; "Some transactions might look different than the final charge." | 104954 | 2026-09-14
- purchases | "Tap Apps & Purchase History." "Tap Purchase History."; "Go to reportaproblem.apple.com." | 118212 | 2026-10-26
- password/devices | Settings > [your name] > Sign-in & Security > Change Password; "scroll down to the list of devices, tap the device you want to remove, then tap Remove from Account" | Personal Safety guide
- recovery | iforgot.apple.com, waiting period (P) | 102560
- Apple Cash | "Apple won't request payment via Apple Cash." | 102461 | 2026-02-20
- gift cards | "call Apple at 800-275-2273 (U.S.)", say "gift cards" | 120933 | 2026-06-24
- report spam iPhone | "Swipe left on the message, tap [Delete button], then tap Delete and Report Spam." Not after replying (P) | iPhone guide iph3f94d910d
- Google Messages | "Touch and hold the conversation you want to report." Block, Report spam, OK | 9061432
- FTC recovery steps by payment type | P | FTC PDF
- 7726 US | "forward it to SPAM (7726)." | FTC phishing article
- 7726 UK | "Most phone providers are part of a scheme that allows customers to report suspicious text messages" | NCSC
- Report Fraud | 0300 123 2040; "Please Contact Police Scotland on 101 to report a fraud or cyber crime." | reportfraud.police.uk
- 159 | "connects customers of more than 99% of the UK's retail bank current accounts safely and directly with their bank" | stopscamsuk.org.uk/159
- caller knows details, "safe" account, gift cards | P | AARP, undated
- $8,250 / 35 minutes; $144 / $15,000 | "$8,250.00 APPLE PAY - 35-MINUTE DEADLINE."; second one P | Fox CyberGuy 2026-08-10, 2026-04-08 | QUALIFIED: one outlet
Claims: 20 verified, 2 qualified, 2 removed (how common these texts are / why Apple is chosen; UK Apple phone number, because the page did not label it clearly).

## Next-session candidates (the 12-post plan comes first; next is Dec 21, fedex scam text)
1. "Does Apple Text You About Unusual Activity?" | does apple send text messages about unusual activity 720/39, trend not checked | people unsure if an alert is real | Apple 102568, 102606, Personal Safety guide | overlaps today's post: better as a refresh of it than a new post
2. "Apple Pay Scams: Can You Get Your Money Back?" | keyword data not checked | people who already paid | Apple 102461, FTC, CFPB | gain: refund odds by payment type
3. "Got a Verification Code You Didn't Ask For?" | keyword data not checked | common worry | Apple 102560, Google, Microsoft, FTC | gain: what it means per service, what to change first

## Publication
Live check by curl (200, title, cover alt text); WebFetch of the live page timed out on an approval request. Mobile layout checked at 390 px: no sideways scroll.
Owner note: the site header still says "Practical cybersecurity writing for engineering teams that ship fast." Not changed.
