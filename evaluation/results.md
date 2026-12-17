# Results

Test questions: 51 answerable, 18 that should be refused. 95% intervals: bootstrap.

| System | Right answer first | Right answer in top 3 |
|---|---|---|
| Keyword search only (BM25) | 53% (39% to 67%) | 75% (63% to 86%) |
| Param 2 only | 88% (78% to 96%) | 100% (100% to 100%) |
| Param 2 + BM25 (product) | 92% (84% to 98%) | 100% (100% to 100%) |

| Language | Questions | First | Top 3 |
|---|---|---|---|
| hi | 11 | 11 | 11 |
| hi-Latn | 9 | 6 | 9 |
| ta | 4 | 4 | 4 |
| bn | 4 | 4 | 4 |
| en | 7 | 7 | 7 |
| te | 3 | 3 | 3 |
| mr | 3 | 3 | 3 |
| kn | 2 | 2 | 2 |
| ml | 2 | 2 | 2 |
| pa | 2 | 2 | 2 |
| or | 2 | 1 | 2 |
| ur | 1 | 1 | 1 |
| gu | 1 | 1 | 1 |

| What the product showed | Answerable | Should be refused |
|---|---|---|
| One confident slip | 41 | 1 |
| Not sure, pick from three | 8 | 1 |
| Not covered, call 15100 | 2 | 16 |

Confident slips that were correct: 41 of 42.

### Every failure

- `hi-Latn` mera boss pagar dene me roz taal raha hai (expected ['late_pay']; showed none [], 0.751)
- `hi-Latn` bimar tha do din nahi gaya to paise nahi diye (expected ['leave']; showed none [], 0.736)
- `hi-Latn` makan malik deposit wapas nahi kar raha (expected refusal; showed sure ['late_pay', 'deductions', 'old_dues'], 0.799)
- `pa` ਪੈਨਸ਼ਨ ਲਈ ਬੁਢਾਪਾ ਫਾਰਮ ਕਿੱਥੇ ਮਿਲੇਗਾ (expected refusal; showed maybe ['health_check', 'pf_esi', 'leave'], 0.604)
