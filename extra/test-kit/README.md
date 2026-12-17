# Test Parchi with real people

You need 10 to 15 people and about 10 minutes for each.

1. **Before:** print [Parchi test sheet.pdf](Parchi%20test%20sheet.pdf), one for each person, or open `/collect` on the Parchi site on your phone. Page 2 of the sheet explains how to do it fairly and safely.
2. **During:** read the consent text aloud. Write down their exact words. Mark the problem numbers **before** opening Parchi. Then let them try it.
3. **After:** type paper sheets in at `/collect`, press **Download entries**, and put the file in a folder called `people` in this project.
4. **Score:** run `python -m src.evaluate_people`. It adds the results to the main README.

**Privacy.** Entries stay in the browser until you download them. The `people` folder is never committed. The script sends the messages to Param 2 to score them. Only results are saved in the project; a person's words are saved there only if they agreed. Code catches phone numbers, e-mails and links, but not names: check those yourself.

**Fairness.** The first result for each message counts, even if Parchi improves later. `python -m src.evaluate_people --again` shows how today's version does, without changing the README.

If someone changes their mind later, delete their entry from the file in `people`, and the line with the same `id` in `evaluation/people.jsonl` and `evaluation/people_words.jsonl`.
