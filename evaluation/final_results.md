# Final test

The questions were written by AI, not by workers. The right answers were marked with an AI coding tool before any Parchi output was seen. No speaker of each language has checked them.

Run 3 of this test, 2026-12-17 04:25. **Not the first run, so the questions are no longer unseen. Quote run 1 from final_runs.jsonl.**

**When Parchi was confident, it was wrong 3 of 42 times. With 95% confidence, its true error rate on questions like these is at most 18%.**

This holds only for AI-written questions like these. Real workers may ask differently, and questions from one source are less independent, so the real error rate may be higher.

| System | Right first (of 61) | In top 3 |
|---|---|---|
| Keyword search only | 26 (43%) | 39 (64%) |
| Param 2 only | 51 (84%) | 57 (93%) |
| Product | 52 (85%) | 57 (93%) |

| What Parchi showed | Has a right answer | Should be refused |
|---|---|---|
| One confident slip | 40 | 2 |
| Pick from three | 15 | 2 |
| Not covered | 6 | 19 |

Left out before scoring: 0 with a phone number, ID or email, 0 already used in building, 0 repeated, 0 marked unclear.

## Confident mistakes

- ऑफिसची कँटीनची च्या एकदम बेकार आसता पियेवपाक जायना (expected refusal, showed facilities)
- منهنجي باس گذريل ٻن مهينن کان پگهار ناهي ڏني (expected ['late_pay'], showed old_dues)
- आमच्या ऑफिसचा बाथरूमचा नळ ३ दिवसांपासून गळतोय कोणी दुरुस्त करत नाही (expected refusal, showed facilities)
