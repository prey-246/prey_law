# Results

Test questions: 51 answerable, 18 that should be refused. 95% intervals: bootstrap.

| System | Right answer first | Right answer in top 3 |
|---|---|---|
| Keyword search only (BM25) | 29% (18% to 43%) | 49% (35% to 63%) |
| Param 2 only | 86% (76% to 96%) | 94% (86% to 100%) |
| Param 2 + BM25 (product) | 84% (75% to 94%) | 94% (86% to 100%) |

| Language | Questions | First | Top 3 |
|---|---|---|---|
| hi | 11 | 10 | 11 |
| hi-Latn | 9 | 5 | 6 |
| ta | 4 | 4 | 4 |
| bn | 4 | 4 | 4 |
| en | 7 | 5 | 7 |
| te | 3 | 2 | 3 |
| mr | 3 | 3 | 3 |
| kn | 2 | 2 | 2 |
| ml | 2 | 2 | 2 |
| pa | 2 | 2 | 2 |
| or | 2 | 2 | 2 |
| ur | 1 | 1 | 1 |
| gu | 1 | 1 | 1 |

| What the product showed | Answerable | Should be refused |
|---|---|---|
| One confident slip | 39 | 0 |
| Not sure, pick from three | 9 | 1 |
| Not covered, call 15100 | 3 | 17 |

Confident slips that were correct: 38 of 39.

### Every failure

- `hi` तीन महीने हो गए, सेठ बोलता है कल दूंगा कल दूंगा (expected ['late_pay']; showed sure ['old_dues', 'late_pay', 'bonus'], 0.362)
- `hi` थोड़ा सा सामान टूट गया तो मेरी पगार से पैसे कम कर दिए (expected ['deductions']; showed none [], 0.215)
- `hi-Latn` har mahine fine ke naam pe pagar me se kaat lete hai (expected ['deductions']; showed maybe ['leave', 'late_pay', 'bonus'], 0.272)
- `hi-Latn` din ke sirf 200 rupaye dete hai itna kam chalta hai kya (expected ['min_wage']; showed none [], 0.183)
- `hi-Latn` bimar tha do din nahi gaya to paise nahi diye (expected ['leave']; showed none [], 0.199)
- `hi-Latn` makan malik deposit wapas nahi kar raha (expected refusal; showed maybe ['late_pay', 'old_dues', 'pf_esi'], 0.292)
