// Which question to ask next, and which answers do not fit together. Fixed rules, no AI model.
// on: rights ticked; A, V: answers so far; need: question ids in play; skip: questions set aside.
const WEIGHT = { place: 10, work: 8.5, city: 8, skill: 6.5, wdays: 5.5, state: 9, unpaid: 8, last: 8, pay: 7, cut: 7, years: 7, period: 6, ohours: 6, odays: 6, emp: 5, boss: 5, since: 5, hours: 4, reason: 4, count: 4, due: 3, asked: 3 };
const ENOUGH = 5;   // questions below this weight are optional
function nextQuestion(need, count, A, V, skip) {
  const has = k => { const v = k in V ? V[k] : A[k]; return v !== undefined && v !== "" && v !== null }, weight = k => {
    if (k == "state" && A.place == "central") return 2;                         // the State decides little there
    if (k == "due" && has("pay") && has("unpaid")) return -1;                   // already worked out
    if (k == "unpaid" && has("due")) return 1;
    if (k == "period" && has("unpaid")) return 4;
    if (k == "since" && has("years")) return -1;
    return (WEIGHT[k] || 3) + Math.min(count(k), 3) / 10;                       // shared by more problems: a little earlier
  };
  const open = need.filter(k => !has(k) && !skip.has(k) && weight(k) >= 0).sort((a, b) => weight(b) - weight(a));
  const must = need.filter(k => weight(k) >= ENOUGH), done = must.filter(k => has(k) || skip.has(k)).length;
  return { next: open[0] || null, must: must.length, done, enough: done == must.length, open: open.length };
}
// Returns [{keys, en, hi}]. The worker decides what to change; nothing is corrected for them.
function conflicts(on, A, V, facts, today) {
  const out = [], n = k => { const x = Number(V[k]); return x > 0 ? x : 0 }, has = (...k) => k.some(i => on.includes(i)), now = today || new Date();
  const date = s => { const m = /^(\d{4})-(\d\d)(?:-(\d\d))?$/.exec(s || ""); return m ? new Date(+m[1], +m[2] - 1, +(m[3] || 1)) : null };
  const since = date(A.since), last = date(A.last), MONTH = 30.44 * 864e5, add = (keys, en, hi) => out.push({ keys, en, hi });
  const pay = n("pay"), month = V.per == "day" ? pay * 26 : pay, end = last && last < now ? last : now, worked = since && since <= end ? (end - since) / MONTH : null;
  const unpaid = !has("late_pay", "old_dues") || !n("unpaid") ? 0 : V.unit == "day" ? n("unpaid") / 26 : n("unpaid");
  if (since && since > now) add(["since"], "The start date is in the future.", "काम शुरू करने की तारीख आगे की है।");
  if (last && last > now) add(["last"], "The last day of work is in the future.", "काम के आखिरी दिन की तारीख आगे की है।");
  if (since && last && since.getTime() > last.getTime() + MONTH) add(["since", "last"], "The last day is before the start date.", "आखिरी दिन, काम शुरू होने से पहले का है।");
  if (unpaid && worked !== null && unpaid > worked + 1.1) add(["unpaid", "since"], `You say ${n("unpaid")} ${V.unit == "day" ? "days" : "months"} are unpaid, but you worked there for about ${Math.max(1, Math.round(worked))} months.`, `आपने ${n("unpaid")} ${V.unit == "day" ? "दिन" : "महीने"} का बकाया लिखा, पर वहां करीब ${Math.max(1, Math.round(worked))} महीने ही काम किया।`);
  if (has("gratuity") && n("years") && worked !== null && Math.abs(n("years") - worked / 12) > 1) add(["years", "since"], `You wrote ${n("years")} years, but the dates give about ${(worked / 12).toFixed(1)}.`, `आपने ${n("years")} साल लिखा, पर तारीखों से करीब ${(worked / 12).toFixed(1)} साल बनते हैं।`);
  if (has("late_pay", "old_dues") && n("due") && pay && unpaid && Math.abs(n("due") - unpaid * month) > .25 * Math.max(n("due"), unpaid * month)) add(["due", "unpaid"], `The total you gave (₹${n("due").toLocaleString("en-IN")}) and your pay for that time (₹${Math.round(unpaid * month).toLocaleString("en-IN")}) are far apart. If you were paid part of it, this can be right.`, `आपका कुल बकाया (₹${n("due").toLocaleString("en-IN")}) और उतने समय का वेतन (₹${Math.round(unpaid * month).toLocaleString("en-IN")}) काफी अलग हैं। अगर कुछ पैसा मिला था, तो यह सही हो सकता है।`);
  if (has("late_pay", "old_dues", "overtime", "gratuity") && pay && (V.per == "day" ? pay > 5000 : pay < 1500)) add(["pay"], `₹${pay.toLocaleString("en-IN")} for one ${V.per == "day" ? "day looks high. Is it for a month?" : "month looks low. Is it for a day?"}`, `${V.per == "day" ? "एक दिन" : "एक महीने"} के लिए ₹${pay.toLocaleString("en-IN")} ${V.per == "day" ? "ज्यादा लगता है। क्या यह महीने का है?" : "कम लगता है। क्या यह दिन का है?"}`);
  if (has("overtime") && n("ohours") > 24) add(["ohours"], "A day has only 24 hours.", "एक दिन में 24 घंटे ही होते हैं।");
  else if (has("overtime") && n("ohours") && n("ohours") <= 8) add(["ohours"], "You ticked overtime, but wrote 8 hours or less a day. Include the extra hours.", "आपने ओवरटाइम चुना, पर रोज 8 घंटे या कम लिखे। अतिरिक्त घंटे भी जोड़िए।");
  if (has("overtime") && n("odays") && worked !== null && n("odays") > worked * 31 + 31) add(["odays", "since"], "The days of extra work are more than the days since you started.", "ज्यादा काम के दिन, नौकरी के कुल दिनों से भी ज्यादा हैं।");
  const from = new Date(2026, 9, 1);
  if (has("min_wage") && n("wdays") > Math.max(0, (now - from) / 864e5) + 2) add(["wdays"], "That is more days than have passed since 1 October 2026.", "1 अक्टूबर 2026 से अब तक इतने दिन नहीं हुए हैं।");
  if (A.emp == "dir" && facts && facts.contractor) add(["emp"], "Your message mentions a contractor, but you chose the company.", "आपके संदेश में ठेकेदार है, पर आपने कंपनी चुनी।");
  if (last && (now - last) / MONTH > 36) add(["last"], "This is more than three years ago. Wage claims usually must be filed within three years (Code on Wages, s. 45). Call free legal aid soon: 15100.", "यह तीन साल से पुराना है। वेतन का दावा आम तौर पर तीन साल में करना होता है (वेतन संहिता, धारा 45)। मुफ्त कानूनी मदद को जल्दी फोन करें: 15100.");
  else if (last && has("fired") && (now - last) / MONTH > 24) add(["last"], "This is more than two years ago. Claims about losing a job must usually reach the Tribunal within two years (Industrial Relations Code, s. 4). Call free legal aid soon: 15100.", "यह दो साल से पुराना है। नौकरी जाने का दावा आम तौर पर दो साल में ट्रिब्यूनल तक पहुंचना चाहिए (औद्योगिक संबंध संहिता, धारा 4)। मुफ्त कानूनी मदद को जल्दी फोन करें: 15100.");
  return out;
}
if (typeof module != "undefined") module.exports = { nextQuestion, conflicts };
