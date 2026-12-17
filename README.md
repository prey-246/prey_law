# Parchi · पर्ची

**A worker describes a problem in their own language. Parchi finds the government's own sentence about that right and shows it in two languages: theirs, and the one their employer or officer reads.**

Built for the BharatGen Embeddathon 2026 (Techfest, IIT Bombay). The only AI model in the product is **Param 2 Embedding**.

**Live demo: [parchi-beige.vercel.app](https://parchi-beige.vercel.app)**

![A question typed in English letters, and the official sentence in Hindi and English](extra/images/slip.png)

**Contents:** [At a glance](#at-a-glance) · [Problem](#the-problem) · [Rules we worked under](#rules-we-worked-under) · [What we built](#what-we-built) · [Run it](#run-it) · [How the law is checked](#how-the-law-is-checked) · [Every call to a model](#every-call-to-a-model) · [How it works](#how-it-works) · [Privacy](#privacy) · [Ideas we considered](#ideas-we-considered) · [Can it grow?](#can-it-grow) · [What changed and why](#what-changed-and-why) · [Results](#results) · [Languages](#languages) · [Limits](#limits) · [What is next](#what-is-next) · [Files](#files) · [Credits](#credits)

## At a glance

*Updated 17 December 2026.*

| | |
|---|---|
| **Covers** | 22 work rights with official sentences in up to 11 languages, and 4 more with a note and its law only. Questions can be asked in more |
| **Finds the right one** | First in 94 of 99 unseen messages, in the top 3 in all 99 |
| **Wrong but confident** | 4 of 86 on the same messages |
| **Stays quiet when it should** | 770 of 800 unseen everyday messages that have nothing to do with work rights |
| **Rights nobody asked about** | Points out 39 of 49 in unseen messages. The version before found 19 |
| **Several problems at once** | Found 64 of 78 in 51 unseen messages |
| **Law behind it** | 45 sections, each checked against the Gazette of India |
| **AI used** | Param 2 Embedding only. About 0.8 seconds for a question |
| **Not done yet** | No real worker, lawyer or speaker of each language has checked it. The work-related test messages were written by AI |

## The problem

**The task we were given:** in 24 hours, build a working product that helps real people in India, with Param 2 Embedding as the only AI model inside it. Param 2 turns text into numbers that capture its meaning, across 22 Indian languages and English.

**The problem we chose:** millions of people in India work in a state whose language they do not speak. A worker who is not paid may not know the rule, and may not be able to explain it to a contractor or officer who speaks another language.

With Parchi, an Odia speaker in Gujarat types "I have not been paid" in Odia, then shows the official sentence in Gujarati. The official sentences are not translated or written by AI: the government already published the same release in many languages. Param 2 finds the right sentence and pairs its versions.

## Rules we worked under

| Rule | What it meant for us |
|---|---|
| Param 2 is the only AI model allowed in the product | No chatbot, translation, re-ranking, speech or transliteration model. Everything else is plain code, counts and lookup tables |
| A hidden model call means disqualification | All calls go through one file, every call is listed below, and a test checks this |
| No generated text | Parchi shows published sentences and fixed text written in advance. It never writes an answer |
| 24 hours, 1 or 2 people | Small, fixed content instead of thousands of unchecked pages |
| API access ends at 6 pm on 17 December | Slips and stored examples work without the API. New questions fall back to keyword matching, and the page says so |
| The API key must stay private | It is read from the server's environment and never sent to the browser |

The organisers also confirmed a few points when participants asked: dictating with the phone's own keyboard is fine, fixed rules are fine, and re-ranking is better left out. We use no re-ranker, and we removed our own Speak button, because it started the browser's speech service.

We set ourselves two more: **say "not sure" rather than guess**, because a wrong legal answer does harm, and **report failures as well as scores**.

## What we built

| Feature | What it does |
|---|---|
| **Two-language slip** | Finds the official sentence for a problem and shows it in any two available languages, with its source and date |
| **"Check first" note** | Gives the main condition and the section of law |
| **Where this comes from** | Shows the exact law sections behind each note, with the Gazette link, the date they came into force and the day we last checked them |
| **Not sure / not covered** | Offers three choices when unsure. Points to the legal-aid helpline, 15100, when the topic is not covered |
| **You may not know this** | Someone describes an ordinary day, such as working all seven days. Parchi points out rights they never asked about, each as a yes or no question |
| **Prepare my case** | Finds several problems in one message, asks for what is missing one question at a time, points out answers that do not fit together, lists the papers to collect, and prints one page for the labour office |
| **What may be owed** | Works out unpaid pay, overtime, cuts and gratuity from the worker's own numbers, and shows every sum and the law behind it |
| **Minimum wage check** | For workplaces under the Central Government, compares the worker's pay with the official rates from 1 October 2026 |
| **Group claim (Saanjhi Parchi)** | Turns several workers' statements, in different languages, into one draft of the official Form II |
| **English-letter typing** | Understands "pagar nahi mila" as well as "पगार नहीं मिला" |
| **Why this match?** | Shows which words Param 2 relied on |
| **QR slip** | Holds the slip's text inside the code, so it can be read without internet |
| **Test kit for real people** | A collecting page (`/collect`), a printable sheet in Hindi and English, and a script that scores the messages |
| **Keyword comparison** | Switches the group claim to ordinary keyword search, to show what Param 2 adds |

## Run it

```
pip install -r requirements.txt
cp .env.example .env        # then add your key as PARAM_API_KEY
python -m uvicorn src.app:app --port 8017
```

Without a key, browsing, slips and the example questions still work. New questions use word matching only, and the page says so.

`python -m unittest discover tests` runs 27 checks: that only Param 2 is contacted, that every law section has a record, that the sums are right, and that no example phrase copies a test message.

**Rebuilding** is needed only after changing the rights, notes or phrases. It needs `requirements-build.txt` and the November 2025 file of PIB Parallel (`FILE` below).

```
python -m src.outside
python -m src.build_data FILE
python -m src.restore FILE
python -m src.demo_claim
python -m src.build_examples
python -m src.discover       # phrases for rights nobody asked about
python -m src.case
python -m src.law            # checks the law sections against the Gazette again
python -m src.rates          # checks the wage order
```

## How the law is checked

Slips quote a press release, which is not the law. So every law section named in a note, a sum or a form has its own record in `data/law.json`: document, type, number, section, date in force, where it applies, official link, file fingerprint and the day it was checked.

`python -m src.law` downloads the six documents from the Gazette of India, finds each of the 45 sections, and confirms the words behind each fact we state, such as "seventh day" or "twice the normal rate". A test then fails if any note names a section without a record, a date does not fit, or a slip has no source. Differences in numbers between translations are listed for a person to read. The result is in [evaluation/source_check.md](evaluation/source_check.md).

Building this found three things to fix: the safety-gear note named no section, the contract-work note did not give the 50-worker limit, and the Wages Rules had been renamed. The check cannot say what a law means, and it does not discover new amendments by itself. After six months the site tells people the check is old.

## Every call to a model

The only AI model is **BharatGen `param2-embedding`**. All calls go through `src/param2.py`. Vectors are saved on disk, so the same text is never sent twice from one machine.

| When | Text sent | Instruction |
|---|---|---|
| Once, while building | Lines of the official releases, everyday example phrases, group-claim phrases, phrases for topics Parchi does not cover, everyday facts, and plain background sentences | None |
| Once, while building | The example questions, example case messages and sample statements | `Retrieve text based on user query.` |
| Each new question | The question. If it was typed in English letters, also the version in its own script | Same |
| "Why this match?" pressed | The question, and copies with one word removed each time | Same |
| Prepare my case | The message, each piece and each pair of neighbouring pieces, plus own-script versions if typed in English letters | Same |
| Group claim | Each sentence of the statements, plus its own-script version if typed in English letters | Same |
| Evaluation | The test questions | Same |

`python -m unittest discover tests` checks that Param 2's address is the only one contacted and that no other model library is included. The pages contain no speech service either, and a test checks that. People who prefer to talk can use the mic on their own phone keyboard; Parchi only ever receives text.

## How it works

```mermaid
flowchart LR
  A["Question in any supported language"] --> B{"Typed in English letters?"}
  B -- yes --> C["Word lookup restores its script"]
  B -- no --> D["Param 2 Embedding"]
  C --> D
  D --> E["Compare with 22 rights, plus a small keyword boost"]
  E --> F{"Clear enough?"}
  F -- yes --> G["One slip, two languages"]
  F -- unsure --> H["Pick from three"]
  F -- no --> I["Not covered: call 15100"]
```

1. **Pair.** Param 2 compares each English line with each translated line. Plain code keeps the best pairing in document order (`src/align.py`). Matching by line number would have been wrong: the Gujarati and Telugu versions are shifted.
2. **Check.** Code drops untranslated lines, weak pairs and lines about the law before the reform, and compares the numbers in each pair.
3. **Search.** Each right holds official sentences and about 25 everyday phrases on average, in up to 14 languages. Its score is the average Param 2 similarity to its three closest lines. BM25 keyword search adds a small boost.
4. **Decide.** The same score is worked out for topics Parchi does not cover, such as office annoyances, rent, and things people ask a phone: alarms, music, taxis. Plain thresholds on the difference choose between one slip, "not sure, pick one", and "not covered, call 15100". The closest other rights are always shown.

### On every slip

- **Why this match?** hides each word of the question in turn and shows which ones Param 2 relied on (leave-one-out). It makes one extra Param 2 call, only when pressed.
- **QR slip** stores the slip's text inside the code, so it can be read without internet. Uses [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) (MIT), which is not AI.

### Prepare my case

![Two problems found in one message](extra/images/case.png)

A real complaint is often several problems at once: "removed without telling me, and two months' pay is due".

1. **Split.** Fixed rules cut the message at full stops, commas and joining words such as "and", "और" and "ஆனால்".
2. **Match.** Param 2 compares each piece, each pair of neighbouring pieces and the whole message with three kinds of text: the rights, topics Parchi does not cover, and plain background such as "I have worked here three years". Code then keeps the set of problems with the most evidence. Each problem counts once, and one that the whole message does not support loses weight (`src/case.py`).
3. **Stay careful.** Unsure matches are not ticked, and the worker can change them. Amounts add two unticked suggestions: money cut, and very low daily pay. A piece that is neither background nor a match is shown to the worker.
4. **Read the numbers.** Durations, hours and amounts already in the message are filled in by fixed rules (`src/facts.py`) and marked for checking. They read forms such as "15 hazaar", "डेढ़ महीना", "2-3 mahine", "₹12,000/-", "subah 8 se raat 10" and "September se".
5. **Ask what is missing.** Each right has its own short list of questions, written in advance. Parchi asks one at a time, the most useful first (`src/static/ask.js`). The kind of workplace comes before the State, because it decides which rules apply. It skips what is already known, accepts "I do not know", and says when the important ones are done.
6. **Point out what does not fit.** For example, five unpaid months in a job started last month. It also warns when a legal time limit may have passed. It never changes an answer.
7. **Work out the sum.** Plain arithmetic in the browser (`src/static/money.js`), shown line by line. If it is unclear what an amount means, Parchi asks: pay for a month, pay for a day, or the total unpaid. It uses these rules:
   - A month is 26 days and a day is 8 hours: Wages (Central) Rules, 2026, rules 3(2), 5 and 6(4).
   - Central minimum wages come from the Labour Bureau's [order of 30 September 2026](https://clc.gov.in/wp-content/uploads/2026/10/VDA-Oct-26.pdf): 44 rates by work, skill and area, and 102 cities (`src/rates.py`). The order is a scan, so its English and Hindi tables were read and typed in, and code checks that every row adds up. States set their own rates for other workplaces, and Parchi says so instead of guessing.
   - Overtime is at least twice the normal rate: Code on Wages, section 14.
   - Gratuity is 15 days' pay for each year, usually after five years: Code on Social Security, section 53.

   It is marked as an estimate. State rules may differ, and not every job is covered.

   ![Pay compared with the official central minimum wage](extra/images/wage.png)

8. **Central or State?** The kind of workplace decides which government's rules are likely to apply, following section 2(d) of the Code on Wages. Parchi does not hold each State's rules.
9. **Print.** One page with the worker's own words, the official sentences in two languages, the facts, the papers they have and the papers still to collect.

### You may not know this

People cannot ask about a right they have never heard of. So "Prepare my case" also looks for everyday facts that point to one (`src/discover.py`).

![Rights that the worker did not ask about](extra/images/discover.png)

1. **Number rules.** More than eight hours a day points to overtime, five years in one job to gratuity, seven days a week to the weekly day off, ten or more workers to PF and ESI. Pay below ₹486 a day, the lowest central rate, points to the minimum wage.
2. **Meaning.** Param 2 compares each piece of the message with about 250 short facts in ten languages, such as "I am pregnant and still working" or "I was hired by word of mouth". Opposite facts, such as "Sunday is my day off", stop false alarms. This uses the vectors already made for the message, so it needs no extra call.
3. **Ask.** Each suggestion shows the worker's own words, the rule and its law section, and asks "Is this true for you?". Nothing is added without a yes.

Four rights were added for this: weekly day off, wage slip, maternity leave, and compensation for accidents at work. The official release has no sentence we could use for them, so Parchi shows a note with the checked law section and says there is no official sentence.

The questions, notes and lists are in English and Hindi. They were drafted with an AI coding tool, and no lawyer has checked them.

### Group claim (Saanjhi Parchi)

Workers at one site each write what happened in their own language. Param 2 sorts each sentence under the six grounds of Form II (rule 49, Wages (Central) Rules, 2026). Plain code checks that pay periods match and lists missing details. The page then drafts one form with everyone's original words attached.

- The sorter asks the worker to confirm whenever it is unsure. Each ground can be changed by hand.
- The draft is not filed and has not been checked by a lawyer. The central form covers central-sphere workplaces only.
- The sample workers, contractor, site and amounts are invented. We changed three of their languages (to Gujarati, Malayalam and Kannada) after seeing that keyword search could also handle the first set. Judge the comparison by the table below, not by the sample.

![Group claim: what the sample workers share](extra/images/claim.png)

*Invented sample data, before anyone confirms the unsure matches. Workers 1 and 6 are left out until someone checks them, and worker 5 because the pay period differs.*

### Hosting

`app.py` is the entry point (the live site runs on Vercel). Set `PARAM_API_KEY` as an environment variable on the host; it is never sent to the browser.

- Each visitor can send 20 requests a minute, and each server instance stops after 4,000 texts a day (`PARAM_DAILY_TEXTS`). These counts are kept in memory, so they reset when an instance restarts.
- If Param 2 is unreachable or the limit is reached, the site falls back to keyword matching and says so. Stored examples keep working.

## Privacy

- **Sent to our server and Param 2:** the question, the case message, or the group's statements. Parchi does not save the text. A machine that can write files keeps the text's vector, under a name that does not show the words. The log of model calls holds only the time, the purpose and the number of texts.
- **Stays in the browser:** every other answer on the case page, and names, amounts and dates in a group claim. No files are uploaded and there are no accounts.
- **Voice:** Parchi never receives audio. A phone keyboard's mic belongs to the keyboard's maker.
- **Real-people test:** entries stay in the helper's browser until downloaded, and the folder that holds them is never committed. A person's words are published only if they agree.

## Ideas we considered

We looked at 20 public entries. Six were scheme finders, four answered farmers' questions and four handled complaints. None covered worker rights. Private entries are not visible to us.

| Idea | Why we did not choose it |
|---|---|
| Government scheme finder | The most crowded idea, and the main scheme site's terms do not allow scraping |
| Farmer questions | Noisy data, and wrong pesticide advice is dangerous |
| Merging repeated complaints | Several teams were doing it, and government systems already detect repeats |
| Scam message matcher | Good fallback, but WhatsApp and Truecaller already do this |
| **Two-language rights slip** | **Chosen:** a clear need, official text in many languages, and small enough to check |

The first version worked but felt too simple. We ranked add-ons and built the group claim, the word highlighting, the QR slip, the keyword comparison and the measured error limit. We did not build contract checking, recorded voices, or Tamil and Punjabi slips.

Later we looked at seven larger ideas:

| Idea | What we did |
|---|---|
| 1. Split a situation into several problems | Built, in "Prepare my case" |
| 2. Link one right to the next, such as injury to compensation to insurance | Left out. A wrong link could promise something the worker is not owed, so it needs a lawyer |
| 3. Follow-up questions, and answers that do not fit together | Built, with fixed rules |
| 4. State-by-state law | Small part: Parchi says which government's rules are likely to apply, and has central minimum wages. It holds no State rules, because we cannot check them |
| 5. Evidence checklist | Built as a tick list. Uploads were left out: they add privacy risk, and reading them would need another AI model |
| 6. Show when sources disagree | Small part: it warns that State rules may differ, and the one wrong line in the release is hidden |
| 7. Check every source | Built: see [How the law is checked](#how-the-law-is-checked) |

Three more ideas came later:

| Idea | What we did |
|---|---|
| Point out rights the worker did not ask about | Built: [You may not know this](#you-may-not-know-this) |
| Find patterns of exploitation across many workers' reports | Left out. It needs stored reports linked to an employer, could reveal who complained, and could accuse an employer on unchecked claims. Group claim covers the safe part: workers choose to join |
| A report on where Parchi fails | Built: see the [coverage report](#where-parchi-still-fails) |

**Tried and dropped**

| Attempt | Result |
|---|---|
| Pairing translations by line number | Wrong: the Gujarati and Telugu versions are shifted |
| Two published corrections for search scores (hubness and language centring) | No gain |
| Converting English-letter Hindi letter by letter, on its own | No gain. It became useful only as a backup to the word lookup |
| Adding English-letter phrases to the search index | Fewer wrong refusals, but more wrong picks |
| A separate reference point for English-letter questions | Worse |
| Fine-tuning Param 2 | Not tried: it could count as a different model |
| A transliteration model, as in an earlier project of ours | Not allowed here, so we built a lookup table |

We also ran the public Param 2 weights on our own machine as a possible backup. Its vectors matched the API's on 149 test texts (similarity 0.9999 or higher). **The product does not use it.**

## Can it grow?

**Speed.** A question needs one call to Param 2, usually 0.8 seconds (about 1 second on slow days), measured on our own calls. Our search after that takes about 1 millisecond.

**More laws.** Everything is compared in memory, with no database. The Param 2 comparison with 100 times more text took 12 milliseconds on a laptop.

**Cost.** One question sends one or two short texts to Param 2, or a few more for "Prepare my case". Browsing, slips, examples, questions, sums and the printed page need no call at all. The stored data is about 3 MB.

**Adding a right:** list the official lines, write everyday phrases and a "Check first" note, then run the build. Nothing is trained. **Adding a language:** questions already work in Param 2's languages; a slip needs an official translation, which the build pairs by itself.

**What does not grow by itself:** a person must check each note against the law, update the wage rates twice a year, and review new languages.

## What changed and why

| Step | What we found | What we changed |
|---|---|---|
| 1. First version | Best-match scoring gave 4 wrong answers out of 39 confident ones | Balanced "typical points" for each right: 0 of 38 on the same questions |
| 2. Legal check | Some slips could mislead. The release says "8 -12 hours per day"; the Code says eight | Hid that sentence, removed an unclear safety line, added "Check first" notes |
| 3. Group claim | Param 2 sorted 39 of 42 statements correctly; keyword search 14 | Unsure matches always ask the worker |
| 4. Design | The page looked too plain | New design inspired by BharatGen's site. Parchi is independent and does not use their logo |
| 5. Final test, 84 unseen questions | 7 of 35 confident answers were wrong. Office problems and dismissal had no place to go | Added topics to refuse, then a slip for losing a job |
| 6. Getting ready to host | A failed API or a busy day could break the site | Request limits, security headers, and a labelled keyword fallback |
| 7. English-letter typing | Respelling the same questions cut right-first answers from 92% to 49% | Word lookup: 81% on that test |
| 8. 31 chat-style messages, unseen | 16 of 25 right first, against 13 without the lookup | Added short forms, letter-by-letter backup, Nepali and Assamese: 18 of 25 |
| 9. Honesty check | Reports did not say who wrote the test questions | Labelled them as AI-written and renamed the files |
| 10. Messages with two problems | One slip can never answer both | "Prepare my case" found both in 17 of 26 unseen messages |
| 11. Short and everyday wording | "No leave either" and similar phrases failed | Added about 450 everyday phrases for the rights and 100 for other topics, and scored against the three closest lines. On 99 unseen covered messages, right-first answers rose from 73 to 94 |
| 12. Spoken spellings | The official word list lacks words like "solranga" and "kodtilla" | Added everyday spoken words for 12 languages, and let long vowels decide between "kal" and "kaal" |
| 13. Numbers | "15 hazaar", "डेढ़" and dates were ignored | New number reader, and the sum of what may be owed |
| 14. Extra problems | "Prepare my case" forced every piece, even "my wife is expecting", onto the nearest right | Added plain background to the comparison and weighed all pieces together. Unseen: extras 33 to 14, confident mistakes 7 to 1 |
| 15. Questions and sources | All questions came at once, and notes named laws without a way to check them | One question at a time, checks for answers that do not fit, and a dated Gazette record for all 45 sections |
| 16. Unrelated messages | On 800 everyday messages from a public dataset, 60 got a confident but pointless slip. "Cancel my appointment" looked like losing a job | Added about 200 everyday phrases as a topic to refuse: 60 to 2 |
| 17. Pay below the minimum | Parchi could only say "ask the labour office" | Official central rates from October 2026, compared with the worker's pay |
| 18. Speech input | The Speak button used the browser's own speech service | Removed. A hint points to the phone keyboard's mic, and a test keeps speech services out |
| 19. Rights people do not know | Someone who worked all seven days for six years, without complaining, got no answer | Everyday facts now point to rights, as questions. Unseen: 39 of 49 found, before 19 |
| 20. No real users yet | Every work-related test message was written by AI | A test kit, with consent text and rules that keep the test fair |

## Results

**In short: the newest unseen test.** 124 messages, written and [locked in a commit](evaluation/locked.jsonl) before the improvements in steps 11 to 13. Old and new versions were each run once.

| 99 covered, 25 not covered | Old version | New version, unseen |
|---|---|---|
| Right first | 73 of 99 | **94 of 99** |
| In top 3 | 81 of 99 | **99 of 99** |
| Covered, but wrongly refused | 14 of 99 | **0 of 99** |
| Confident and wrong | 2 of 53 | 4 of 86 |
| Not covered, correctly refused | **22 of 25** | 20 of 25 |

| Right first, by kind | Old | New, unseen |
|---|---|---|
| Own script | 33 of 46 | 45 of 46 |
| English letters | 30 of 38 | 35 of 38 |
| Very short | 10 of 15 | 14 of 15 |

The new version refuses slightly less well. After seeing these mistakes we fixed the main ones, such as "salary not received" matching bonus. The current version gets 97 of 99 right first, 0 of 86 confident and wrong, and 23 of 25 refused, but that is **not** an unseen result. The runs are in `evaluation/locked_runs.jsonl`.

**Read this with care:** the same AI tool drafted the test messages and the new example phrases. No phrase copies a test message (`tests/test_phrases.py` checks this), but their style may be alike, so real workers' messages are likely to score lower.

<!-- people:start -->
**Real people.** Not tested yet. The [test kit](extra/test-kit/) is ready: a collecting page (`/collect`), a printable sheet in Hindi and English, and a script that scores the messages and fills in this part.
<!-- people:end -->

**Unrelated messages, unseen.** Does Parchi stay quiet when someone asks for music or a taxi? We took 200 messages from the public [MASSIVE](https://huggingface.co/datasets/AmazonScience/massive) test set, each in English, Hindi, Bengali, Telugu, Kannada, Malayalam, Tamil and Urdu. People translated these, not AI. We looked at one half to find the problem, and ran the other half only after the fix.

| 800 messages, the half we had not looked at | Before | After |
|---|---|---|
| Correctly refused | 578 (72%) | **770 (96%)** |
| Offered "not sure" choices | 162 | 28 |
| Confident and wrong | 60 | **2** |

This had a small cost. On 394 earlier test messages, one more real complaint is now refused (5 of 306, before 4) and three moved from a confident slip to "not sure". One mistake left: "how safe is the city" still suggests safety gear. Messages and both runs: `evaluation/refusal.jsonl`, `evaluation/refusal_runs.jsonl`.

**Earlier unseen tests**, each the first run of the version at that time:

| Test | Right first | Confident and wrong |
|---|---|---|
| 84 questions, 20 Indian languages and English (45 covered) | 82% (keyword search: 44%) | 7 of 35 |
| 31 chat-style messages in English letters (25 covered) | 16 of 25 (no lookup: 13) | 1 of 11 |
| 26 messages with two problems | Both found in 17 (one slip: 0; three choices: 16) | 2 of 42 |
| 42 group-claim statements | 39 of 42 (keyword search: 14) | 0 of 32 |

The current version, on those same messages (now seen, and used for tuning): 57 of 61 right first on the 84 (61 are covered since the job-loss slip was added), 24 of 25 on the 31, both problems found in 23 of 26, and 40 of 42 statements.

**All test questions about work were written by AI, and an AI coding tool marked the right answers.** They show how Parchi behaves, not how it would do with real workers.

### Final test: 84 questions in 20 Indian languages and English

The questions were written by AI, not by workers, so they do not show how Parchi does with real users. The right answers were marked with an AI coding tool before any Parchi output was seen; speakers of each language have not checked them. 45 questions match a right on Parchi and 39 do not.

| | Right first (of 45) | In top 3 |
|---|---|---|
| Keyword search only | 44% | 64% |
| Param 2 only | 82% | 91% |
| Product | 82% | 93% |

**Run 1, unseen questions:** confident answers were wrong 7 of 35 times, so the true error rate on similar AI-written questions is at most 35% (95% confidence). The rate with real workers is unknown. Parchi refused 22 of the 39 questions it does not cover. [Full result](evaluation/final_results_run1.md).

Run 1 showed two gaps: everyday office problems, and being fired, which Parchi had no slip for. We then added topics Parchi can recognise as not covered (`src/outside.py`). Run 2 on the same questions: 3 of 30 wrong, 35 of 39 refused. It also wrongly refused 6 of the 45 covered questions, up from 1. We then added a slip for losing a job and marked it as a right answer for 17 questions. Run 3: 3 of 42 confident answers wrong. Runs 2 and 3 are **not** unseen tests. The labels used in run 1 are in `evaluation/final_run1.jsonl`. Every run is logged in `evaluation/final_runs.jsonl`.

### Questions typed in English letters

Many people type "pagar nahi mila", not "पगार नहीं मिला". Param 2 handles this much less well than native script. Parchi first looks up each word by how it sounds in a word list counted from official press releases, restores the script, and averages the Param 2 vectors of both spellings. The page shows how it read the question.

This is a lookup table with fixed spelling rules (`src/roman.py`, `src/restore.py`). It uses no AI model and nothing is trained. Word counts come from [PIB Parallel](https://huggingface.co/datasets/micahchoo/pib-parallel) press releases, November 2025.

A word the list does not contain is spelled out letter by letter in the same script.

We tested this on 31 casual messages written by AI to imitate chat typing, each with its own-script version beside it. No worker typed them, so this is not proof of how it handles real typing. 25 are covered by Parchi.

| 25 covered messages | Right first | In top 3 | Confident and wrong |
|---|---|---|---|
| Own script | 19 | 24 | 1 of 16 |
| English letters, no lookup | 13 | 16 | 3 of 10 |
| English letters, with lookup, **first run, unseen** | **16** | **20** | 1 of 11 |
| English letters, current version | 24 | 25 | 0 of 16 |

Only the first run is an unseen result ([first run](evaluation/typed_run1.md), [latest](evaluation/typed.md)). The fixes included short forms such as "nhi", and a few everyday Nepali and Assamese words, some of which appear in these messages. An AI coding tool marked the right answers before any output was seen.

A second, larger check respells 111 covered questions by rule, with random misspellings: right first is 52% without the lookup and 91% with it, against 95% in their own script ([details](evaluation/roman.md)). Real typing is harder to predict. Urdu typed in English letters is read as Hindi.

### Messages with more than one problem

**Newest unseen test.** 51 messages, [locked in a commit](evaluation/case_locked.jsonl) before this feature was changed. 28 hold two or three problems. Many include background such as family, job or pay. The old and new versions were each run once.

| 51 messages, 78 problems | Old version | New version, unseen | Current version (seen) |
|---|---|---|---|
| Exactly the right set of problems | 20 | **32** | 37 |
| Extra problems suggested | 33 | **14** | 10 |
| Confident and wrong | 7 of 66 | **1 of 44** | 1 of 46 |
| Problems found | **67** | 64 | 68 |
| Every problem found (28 messages) | **21** | 19 | 20 |

The new version suggests far fewer wrong problems, but at first it also missed three more real ones. All runs are in `evaluation/case_locked_runs.jsonl`. The numbers in `src/case.py` were set on 482 practice messages, made by joining old test messages (`src/tune_case.py`).

**First test, first run.** 36 messages, 26 of them with two problems ([details](evaluation/case_run1.md)).

| | Both problems found | Problems found | Extra ones suggested | Confident and wrong |
|---|---|---|---|---|
| One question, one slip | 0 of 26 | 28 of 60 | 4 | 1 of 18 |
| One question, all three choices | 16 of 26 | 48 of 60 | 48 | 1 of 18 |
| Prepare my case, first version | 17 of 26 | 49 of 60 | 9 | 2 of 42 |
| Prepare my case, now (seen) | 23 of 26 | 57 of 60 | 2 | 0 of 52 |

The messages were written by AI, not by workers.

### Rights nobody asked about

56 messages, [locked in a commit](evaluation/hidden_locked.jsonl) before the feature was built. Most describe normal work without complaining, and their facts point to 49 rights. 12 hold nothing to find.

| | Before | New version, unseen | Current version (seen) |
|---|---|---|---|
| Rights found | 19 of 49 | **39 of 49** | 45 of 49 |
| Wrong ones shown, in all | 38 | **24** | 24 |
| Wrong and confident | 8 | 7 | 2 |
| "You may not know this": wrong suggestions | | **3 of 23** | 3 of 29 |
| Messages with nothing to find that got a suggestion | | **0 of 12** | 0 of 12 |

Most of the wrong ones are unsure matches from the older search, marked "not sure" and never ticked. On 800 unseen everyday messages that have nothing to do with work rights, 5 got a suggestion. The tests above did not get worse. The messages were written by AI. All runs are in `evaluation/hidden_runs.jsonl`.

### Where Parchi still fails

`python -m src.coverage` sends all 451 test messages through the current version and ranks what to fix first ([report](evaluation/coverage.md)). Priority is the severity of the mistakes times the highest failure rate the tests cannot rule out, so something we hardly tested ranks high too. It is plain counting.

What it says now:

1. **Typing in English letters is tested well only for Hindi.** It has 55 such messages here. No other language has more than 8.
2. **The new rights need more tests**, above all wage slip and maternity.
3. **Women and night work, and money cut from pay,** have the most mistakes to fix among the rights tested more.
4. **No State rules, and no official text in Tamil or Punjabi.**

### Group-claim statements

42 statements drafted with an AI coding tool ([details](evaluation/claims.md)). The first run got 39 right. The English-letter lookup, added later, made it 40.

| Statements | Param 2, first run | Param 2, now | Keyword search |
|---|---|---|---|
| All | 39 of 42 | 40 of 42 | 14 of 42 |
| Languages with example phrases | 19 of 22 | 20 of 22 | 10 of 22 |
| Languages without any | 20 of 20 | 20 of 20 | 4 of 20 |

### Tuning questions

**These are tuning results, not a final test.** The thresholds were set on these questions. Full output and every failure: [evaluation/results.md](evaluation/results.md).

On 51 answerable questions:

| System | Right answer first | In top 3 |
|---|---|---|
| Keyword search only | 53% | 75% |
| Param 2 only | 88% | 100% |
| Param 2 + keywords (product) | 90% | 100% |

None of the 40 confident slips was wrong. An earlier version used one balanced "typical point" for each right, adapted from [SimpleShot](https://arxiv.org/abs/1911.04623). With many more phrases, the three closest lines worked better: 93% right first against 79% on all 340 covered messages seen so far.

The questions were drafted with an AI coding tool, not collected from workers. This test does not use the word lookup; without it, Hindi typed in English letters is the weakest case: 6 of 9 right first. Official releases may have been in Param 2's training data.

## Languages

- **Slips** (counting the main sentence of each right): English, Hindi, Gujarati, Telugu, Kannada, Malayalam, Urdu and Odia for 20 rights; Assamese for 19, Bengali for 8, Marathi for 4. The 21st, working hours, shows a note only.
- **Losing your job** comes from a different official release and is available in English, Hindi, Gujarati and Malayalam only. The one-month notice rule is in our "Check first" note, taken from section 70 of the Industrial Relations Code, because that release does not state it.
- **Questions tested:** English, Hindi, Bengali, Marathi, Gujarati, Tamil, Telugu, Kannada, Malayalam, Punjabi, Odia, Urdu, Assamese, Nepali, Konkani, Bodo, Dogri, Kashmiri, Sanskrit, Santali and Sindhi. Many have only four questions each. Typed in English letters: Hindi, Marathi, Gujarati, Bengali, Punjabi, Odia, Tamil, Telugu, Kannada, Malayalam, and one message each in Urdu, Assamese and Nepali.
- **The pages themselves** are in English and Hindi.
- Maithili and Manipuri, the other two Param 2 languages, can be typed but are untested.

## Limits

- The text is a government announcement of 21 November 2025, not the full law. Some lines were written about one sector, and the page says which.
- Each slip has a "Check first" note with the main condition and law section. We drafted these notes with an AI coding tool from the Codes and 2026 Central Rules. They are not official text, and no lawyer has reviewed them.
- The release says "8 -12 hours per day", but the Code says eight, so that sentence is never shown.
- No real worker has tested Parchi yet. Every test question about work so far was written by AI.
- No speaker of each language has checked the pairs, notes or test labels.
- State rules may differ. Parchi does not give legal advice.
- The sum of what may be owed is only as good as the numbers typed in. It does not know State minimum wages, and no lawyer has reviewed it. The central rates change every April and October; from 1 April 2027 the page says they are probably out of date.
- Some questions outside its scope still get a slip, mainly ones about safety or odd work topics.

## What is next

1. Test with 10 to 15 real workers, using the kit.
2. Have a legal-aid volunteer read the 26 "Check first" notes, and speakers read the pages and pairs.
3. Slips that open without internet, and sharing on WhatsApp.
4. Official minimum wages for two or three States.

## Files

| Path | What is there |
|---|---|
| `app.py`, `src/app.py` | Hosting entry point, and the web server |
| `src/param2.py` | The only file that contacts a model |
| `src/search.py`, `src/outside.py` | Search, confidence and refusals |
| `src/phrases.py` | Everyday phrases for each right and for topics not covered |
| `src/restore.py`, `src/roman.py`, `src/spoken.py` | Word lookup for English-letter typing |
| `src/law.py`, `src/static/law.js`, `data/law.json` | The law records, their checks, and how they are shown |
| `src/rates.py`, `data/rates.json` | Official central minimum wages |
| `src/case.py`, `src/facts.py`, `src/static/case.html`, `src/static/money.js`, `src/static/ask.js` | Prepare my case, number reading and the sum |
| `src/discover.py`, `src/events.py` | Rights nobody asked about |
| `src/coverage.py`, `evaluation/coverage.md` | Where Parchi fails, and what to fix first |
| `src/claim.py`, `src/grounds.py` | Group claim |
| `src/rights.py`, `src/checks.py`, `src/align.py`, `src/build_data.py` | The rights, the notes, and how slips are built |
| `src/evaluate*.py`, `src/final_test.py` | The tests behind every table here |
| `extra/test-kit/`, `src/static/collect.html` | Kit for testing with real people |
| `data/` | Slips, stored Param 2 vectors and the word list |
| `evaluation/` | Test questions, results and run logs |
| `tests/` | Automatic checks |

## Credits

- Official text: Press Information Bureau, Government of India, [release 2192463](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2192463), used under [PIB's policy](https://pib.gov.in/Content/102_2_Copyright-Policy.aspx). Only spacing and bullets were changed.
- Datasets: [PIB Parallel](https://huggingface.co/datasets/micahchoo/pib-parallel) for official text and word counts. [MASSIVE](https://huggingface.co/datasets/AmazonScience/massive) by Amazon ([paper](https://arxiv.org/abs/2204.08582), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)), through the [MTEB copy](https://huggingface.co/datasets/mteb/amazon_massive_intent), for the refusal test only; we took a sample and changed no text.
- Minimum wages: Labour Bureau, Government of India, from the Chief Labour Commissioner's [site](https://clc.gov.in/?page_id=144).
- Libraries: FastAPI, Uvicorn, NumPy, httpx; pandas and PyArrow for building. Fonts: Google Noto.
- Built with Claude Code.
