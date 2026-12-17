# Coverage report

Where Parchi fails and what to fix first. Made by `python -m src.coverage`. It sends every test message through the current version. **These messages have been seen before, so use this to find weak spots, not to judge quality.** The messages were written by AI, so how often a right appears here says nothing about how common the problem is in real life. When Parchi is unsure and offers three choices, it counts as right if the right one is among them.

451 messages: 391 had no mistake at all (76 of them were correctly left unanswered). Mistakes: 51 wrong, marked unsure, 21 right not shown, 3 wrong and confident.

**Priority** = severity × the highest failure rate that the tests cannot rule out (95%). Severity is 3 for wrong and confident, 2 for a right not shown, 1 for wrong but marked unsure. Something that was hardly tested therefore ranks high even with no failures.

## Rights

| Priority | Right | Tests | Mistakes | What went wrong | Next step |
|---|---|---|---|---|---|
| 1.48 | Women and night work | 8 | 2 | 1 wrong and confident, 1 right not shown | Fix the failures |
| 1.33 | Wage slip | 3 | 3 | 2 wrong, marked unsure, 1 right not shown | Write test messages |
| 1.25 | Maternity leave and pay | 4 | 4 | 3 wrong, marked unsure, 1 right not shown | Write test messages |
| 1.03 | App and delivery work | 7 | 1 | 1 right not shown | Write test messages |
| 0.91 | Money cut from pay | 20 | 10 | 7 wrong, marked unsure, 3 right not shown | Fix the failures |
| 0.88 | Accident on the way to work | 5 | 3 | 3 wrong, marked unsure | Write test messages |
| 0.77 | Contract workers | 5 | 2 | 2 wrong, marked unsure | Write test messages |
| 0.70 | Weekly day off | 6 | 2 | 2 wrong, marked unsure | Write test messages |
| 0.70 | Water, rest, canteen | 15 | 5 | 4 wrong, marked unsure, 1 right not shown | Fix the failures |
| 0.70 | Free health check-up | 4 | 1 | 1 wrong, marked unsure | Write test messages |
| 0.65 | Equal pay | 8 | 0 | none | Nothing urgent |
| 0.62 | Accident at work | 5 | 1 | 1 wrong, marked unsure | Write test messages |
| 0.60 | Bonus | 9 | 0 | none | Nothing urgent |
| 0.58 | PF, ESIC and insurance | 21 | 3 | 2 right not shown, 1 wrong, marked unsure | Fix the failures |
| 0.51 | Workers from other states | 7 | 1 | 1 wrong, marked unsure | Write test messages |
| 0.46 | Leave | 42 | 8 | 5 wrong, marked unsure, 3 right not shown | Fix the failures |
| 0.45 | Safety equipment | 20 | 2 | 1 right not shown, 1 wrong, marked unsure | Fix the failures |
| 0.40 | Overtime pay | 58 | 10 | 6 wrong, marked unsure, 4 right not shown | Fix the failures |
| 0.39 | Written proof of job | 16 | 0 | none | Nothing urgent |
| 0.37 | Minimum wage | 17 | 0 | none | Nothing urgent |
| 0.31 | Gratuity | 14 | 1 | 1 wrong, marked unsure | Fix the failures |
| 0.31 | Pay on time | 99 | 13 | 9 wrong, marked unsure, 2 right not shown, 2 wrong and confident | Fix the failures |
| 0.23 | Losing your job | 46 | 3 | 2 wrong, marked unsure, 1 right not shown | Fix the failures |

## Languages

| Priority | Language | Tests | Mistakes | What went wrong | Next step |
|---|---|---|---|---|---|
| 1.59 | Assamese in English letters | 1 | 0 | none | Write test messages |
| 1.59 | Nepali | 1 | 0 | none | Write test messages |
| 1.59 | Nepali in English letters | 1 | 0 | none | Write test messages |
| 1.59 | Urdu in English letters | 1 | 0 | none | Write test messages |
| 1.12 | Assamese | 3 | 0 | none | Write test messages |
| 1.03 | Bengali in English letters | 7 | 1 | 1 right not shown | Write test messages |
| 1.03 | Gujarati in English letters | 7 | 1 | 1 right not shown | Write test messages |
| 0.98 | Odia in English letters | 4 | 0 | none | Write test messages |
| 0.98 | Punjabi in English letters | 4 | 0 | none | Write test messages |
| 0.94 | Tamil in English letters | 8 | 1 | 1 right not shown | Fix the failures |
| 0.89 | Punjabi | 8 | 2 | 1 wrong, marked unsure, 1 right not shown | Fix the failures |
| 0.78 | Malayalam in English letters | 6 | 0 | none | Write test messages |
| 0.78 | Marathi in English letters | 6 | 0 | none | Write test messages |
| 0.71 | Odia | 7 | 0 | none | Write test messages |
| 0.71 | Urdu | 7 | 0 | none | Write test messages |
| 0.66 | Marathi | 18 | 2 | 1 wrong and confident, 1 wrong, marked unsure | Fix the failures |
| 0.64 | Kannada in English letters | 7 | 2 | 2 wrong, marked unsure | Write test messages |
| 0.52 | English | 63 | 15 | 9 wrong, marked unsure, 5 right not shown, 1 wrong and confident | Fix the failures |
| 0.52 | Hindi in English letters | 55 | 14 | 10 wrong, marked unsure, 3 right not shown, 1 wrong and confident | Fix the failures |
| 0.49 | Malayalam | 12 | 0 | none | Nothing urgent |
| 0.47 | Telugu in English letters | 8 | 1 | 1 wrong, marked unsure | Fix the failures |
| 0.42 | Kannada | 13 | 2 | 2 wrong, marked unsure | Fix the failures |
| 0.40 | Hindi | 56 | 9 | 5 wrong, marked unsure, 4 right not shown | Fix the failures |
| 0.40 | Gujarati | 14 | 2 | 2 wrong, marked unsure | Fix the failures |
| 0.37 | Tamil | 17 | 0 | none | Nothing urgent |
| 0.28 | Telugu | 16 | 1 | 1 wrong, marked unsure | Fix the failures |
| 0.27 | Bengali | 17 | 1 | 1 wrong, marked unsure | Fix the failures |

## Rights that get mixed up

| Should be | Shown instead | Times |
|---|---|---|
| App and delivery work | Contract workers | 1 |
| Overtime pay | Leave | 1 |
| Money cut from pay | Pay on time | 1 |
| Leave | Money cut from pay | 1 |
| Overtime pay | Money cut from pay | 1 |
| Money cut from pay | Leave | 1 |
| Maternity leave and pay | Leave | 1 |
| Safety equipment | Water, rest, canteen | 1 |

## Gaps that tests cannot show

- **No official sentence:** Working hours, Weekly day off, Wage slip, Maternity leave and pay, Accident at work. Only a note with its law section is shown.
- **Official text missing in a language:** Marathi: Pay on time, Minimum wage, Overtime pay, Written proof of job, PF, ESIC and insurance, ESIC in small workplaces, Gratuity, Free health check-up, Women and night work, Equal pay, App and delivery work, Contract workers, Leave, Bonus, Water, rest, canteen, Safety equipment, Losing your job; Bengali: Money cut from pay, Old unpaid wages, Overtime pay, Gratuity, Equal pay, Contract workers, Leave, Bonus, Water, rest, canteen, Safety equipment, Accident on the way to work, Workers from other states, Losing your job; Assamese: PF, ESIC and insurance, Losing your job; Telugu: Losing your job; Kannada: Losing your job; Urdu: Losing your job; Odia: Losing your job.
- **No official text at all in:** Tamil, Punjabi and the other languages outside the 11.
- **State rules:** none of the States' own rules are included.
- **Languages with fewer than 8 test messages:** Assamese, Assamese in English letters, Bengali in English letters, Gujarati in English letters, Kannada in English letters, Malayalam in English letters, Marathi in English letters, Nepali, Nepali in English letters, Odia, Odia in English letters, Punjabi in English letters, Urdu, Urdu in English letters.
- **Real people:** no message from a real worker has been tested yet.
