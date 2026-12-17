// What may be owed: plain arithmetic on the worker's own numbers. No AI model is used.
// Rules: month = 26 days, day = 8 hours (Code on Wages (Central) Rules, 2026, rules 3(2), 5 and 6(4));
// overtime at least twice the normal rate (Code on Wages, section 14);
// gratuity 15 days' pay for each full year, a part over six months counts as a year (Code on Social Security, section 53).
function owed(on, v, w = { h: "hours", d: "days", m: "months", y: "years" }) {
  const n = k => { const x = Number(v[k]); return Number.isFinite(x) && x > 0 ? x : 0 }, has = (...k) => k.some(i => on.includes(i));
  const rs = x => "₹" + x.toLocaleString("en-IN", { maximumFractionDigits: 2 }), rows = [], pay = n("pay"), daily = v.per == "day";
  const day = daily ? pay : pay / 26, month = daily ? pay * 26 : pay, hour = day / 8, dayOf = daily ? rs(pay) : rs(pay) + " ÷ 26";
  const add = (id, sum, value, law) => rows.push({ id, sum, value: Math.round(value), law });
  if (has("late_pay", "old_dues")) {
    const c = n("unpaid");
    if (n("due")) add("unpaid", rs(n("due")), n("due"), "Code on Wages, s. 17");
    else if (c && pay) {
      if (v.unit == "day") add("unpaid", `${c} ${w.d} × ${dayOf}`, c * day, "Code on Wages, s. 17");
      else add("unpaid", daily ? `${c} ${w.m} × 26 ${w.d} × ${rs(pay)}` : `${c} ${w.m} × ${rs(pay)}`, c * month, "Code on Wages, s. 17");
    }
  }
  if (has("overtime") && pay && n("odays") && n("ohours") > 8 && n("ohours") <= 24) {
    const x = n("ohours") - 8; add("overtime", `${x} ${w.h} × ${n("odays")} ${w.d} × (${dayOf} ÷ 8) × 2`, x * n("odays") * hour * 2, "Code on Wages, s. 14");
  }
  if (has("deductions") && n("cut")) add("cut", rs(n("cut")), n("cut"), "Code on Wages, s. 18");
  if (has("gratuity") && pay && n("years") >= 5) {
    const y = Math.floor(n("years")) + (n("years") % 1 > .5 ? 1 : 0); add("gratuity", `${dayOf} × 15 ${w.d} × ${y} ${w.y}`, day * 15 * y, "Code on Social Security, s. 53");
  }
  return { rows, total: rows.reduce((a, r) => a + r.value, 0) };
}
if (typeof module != "undefined") module.exports = owed;
