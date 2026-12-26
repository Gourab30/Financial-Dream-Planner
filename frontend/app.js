const $ = (id) => document.getElementById(id),
  val = (id) => $(id).value,
  num = (id) => Number(val(id));
const money = (x) =>
  "₹" + x.toLocaleString("en-IN", { maximumFractionDigits: 2 });
const gap = (x) => (x > 0 ? "Shortfall " : "Surplus ") + money(Math.abs(x));
const esc = (x) =>
  String(x)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
let token = "",
  current,
  result,
  demo = false;
function notice(text = "", error = false) {
  $("notice").textContent = text;
  $("notice").className = error ? "error" : "";
}
async function run(fn, button) {
  notice("Working…");
  if (button) button.disabled = true;
  try {
    await fn();
    if ($("notice").textContent === "Working…") notice();
  } catch (e) {
    notice(e.message, true);
  } finally {
    if (button) button.disabled = false;
  }
}
function bind(id, fn, event = "click") {
  $(id).addEventListener(event, (e) => {
    e.preventDefault();
    run(() => fn(e), e.submitter || (event === "click" ? $(id) : null));
  });
}
async function api(path, body, method = body ? "POST" : "GET") {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = "Bearer " + token;
  const r = await fetch("/" + path, {
    headers,
    method,
    body: JSON.stringify(body),
    cache: "no-store",
  });
  if (r.status === 401 && token) clearSession();
  if (!r.ok)
    throw Error(
      (await r.json().catch(() => ({}))).detail ||
        "Request failed. Please retry.",
    );
  return path === "report" ? r.blob() : r.json();
}
const pages = [...document.querySelectorAll("section")];
function show(i) {
  pages.forEach((p, j) => {
    p.hidden = i !== j;
    document
      .querySelector("nav")
      .children[j].classList.toggle("active", i === j);
  });
  document.querySelector("h1").textContent = pages[i].dataset.title;
  notice();
  scrollTo(0, 0);
  if (i === 5 && token) run(refresh);
}
pages.forEach((p, i) => {
  const button = document.createElement("button");
  button.textContent =
    ["◫", "✎", "⇄", "÷", "✧", "▤", "◴"][i] + "   " + p.dataset.title;
  button.onclick = () => show(i);
  document.querySelector("nav").append(button);
});
document
  .querySelectorAll("[data-page]")
  .forEach((b) => (b.onclick = () => show(+b.dataset.page)));
show(0);
function theme(dark) {
  document.body.classList.toggle("dark", dark);
  $("theme").textContent = dark ? "Light mode" : "Dark mode";
  localStorage.theme = dark ? "dark" : "light";
}
theme(localStorage.theme === "dark");
$("theme").onclick = () => theme(localStorage.theme !== "dark");
function field(
  id,
  label,
  value = "",
  min = 0,
  max = 1e9,
  required = true,
  step = 0.01,
) {
  return (
    "<label>" +
    esc(label) +
    '<input type="number" id="' +
    id +
    '" min="' +
    min +
    '" max="' +
    max +
    '" step="' +
    step +
    '" value="' +
    value +
    '" ' +
    (required ? "required" : "") +
    "></label>"
  );
}
const presets = ["Marriage", "New Car", "New Home"],
  keys = ["marriage_years", "car_years", "home_years"];
function goalFields(i, g = {}, custom = false) {
  return (
    '<fieldset><div class="grid">' +
    (custom
      ? '<label>Goal name<input maxlength="80" required value="' +
        esc(g.name || "") +
        '"></label>'
      : "") +
    field(
      "y" + i,
      (custom ? "Timeline" : presets[i]) + " · years",
      g.years ?? "",
      1,
      50,
      custom,
      1,
    ) +
    field("c" + i, "Cost today ₹", g.cost_today ?? "", 1, 1e10, custom) +
    field("s" + i, "Already saved ₹", g.current_savings || 0, 0, 1e10) +
    "</div>" +
    (custom
      ? '<label><input type="checkbox" ' +
        (g.inflate === false ? "" : "checked") +
        '> Apply inflation</label><button type="button">Remove goal</button>'
      : "") +
    "</fieldset>"
  );
}
let seq = 3;
function add(g) {
  if ($("custom").children.length >= 12) throw Error("Up to 12 custom goals.");
  $("custom").insertAdjacentHTML("beforeend", goalFields(seq++, g, true));
  const row = $("custom").lastElementChild;
  row.querySelector("button").onclick = () => row.remove();
}
bind("add", () => add());
function mode() {
  const actual = $("mode").selectedIndex === 0;
  $("actual").hidden = !actual;
  $("income").disabled = !actual;
  $("ml").hidden = actual;
  $("take").disabled = actual;
}
$("mode").onchange = mode;
function fill(p = {}) {
  $("name").value = p.name || "";
  $("city").value = p.city || "Bangalore";
  $("mode").selectedIndex = p.city && !p.actual_monthly_income ? 1 : 0;
  mode();
  $("income").value = p.actual_monthly_income || "";
  $("take").value = p.estimated_take_home_percent ?? 80;
  $("role").value = p.job_role || "software-eng";
  $("band").value = p.experience_band || "0-1 yrs";
  $("budget").innerHTML =
    field("expenses", "Expenses excl. EMI ₹", p.monthly_expenses || 0) +
    field("emi", "Monthly EMI ₹", p.monthly_emi || 0) +
    field("savings", "Savings %", p.savings_percent ?? 20, 0.01, 100) +
    field(
      "return",
      "Annual return %",
      +(100 * (p.expected_investment_return ?? 0.09)).toFixed(2),
      0,
      30,
    ) +
    field(
      "inflation",
      "Inflation %",
      +(100 * (p.annual_inflation ?? 0.06)).toFixed(2),
      0,
      25,
    );
  $("presets").innerHTML = presets
    .map((name, i) =>
      goalFields(i, {
        years: p[keys[i]],
        cost_today: p.preset_costs?.[name],
        current_savings: p.preset_savings?.[name],
      }),
    )
    .join("");
  $("custom").replaceChildren();
  (p.custom_goals || []).forEach(add);
}
function read() {
  const p = {
    name: val("name"),
    city: val("city"),
    actual_monthly_income: $("income").disabled ? null : num("income"),
    job_role: val("role"),
    experience_band: val("band"),
    estimated_take_home_percent: num("take"),
    monthly_expenses: num("expenses"),
    monthly_emi: num("emi"),
    savings_percent: num("savings"),
    expected_investment_return: num("return") / 100,
    annual_inflation: num("inflation") / 100,
    preset_costs: {},
    preset_savings: {},
    custom_goals: [],
  };
  presets.forEach((name, i) => {
    if (num("y" + i)) {
      p[keys[i]] = num("y" + i);
      if (num("c" + i)) p.preset_costs[name] = num("c" + i);
      p.preset_savings[name] = num("s" + i);
    }
  });
  for (const row of $("custom").children) {
    const [name, y, c, s, inflate] = row.querySelectorAll("input");
    p.custom_goals.push({
      name: name.value,
      years: +y.value,
      cost_today: +c.value,
      current_savings: +s.value,
      inflate: inflate.checked,
    });
  }
  return p;
}
async function calculate(p, sample = false) {
  result = await api("plan", p);
  current = p;
  demo = sample;
  $("welcome").hidden = true;
  $("results").hidden = false;
  $("sample").hidden = !demo;
  $("comparison").replaceChildren();
  $("note").textContent = "";
  $("consent").checked = false;
  render();
  scenario();
  show(0);
}
bind("builder", () => calculate(read(), demo), "submit");
const samplePlan = {
  name: "Sample · Bengaluru",
  city: "Bangalore",
  actual_monthly_income: 125000,
  monthly_expenses: 46000,
  monthly_emi: 12000,
  savings_percent: 32,
  car_years: 4,
  home_years: 15,
  preset_savings: { "New Car": 260000, "New Home": 1200000 },
  custom_goals: [
    { name: "Holiday", cost_today: 180000, years: 2, current_savings: 45000 },
  ],
};
for (const id of ["demo", "preview"])
  bind(id, async () => {
    await ready;
    fill(samplePlan);
    await calculate(read(), true);
  });
function render() {
  const p = result,
    s = p.salary_estimate,
    d = p.overall_shortfall_or_surplus;
  $("estimate").textContent =
    (current.name || current.city) +
    " · " +
    p.overall_status +
    (s
      ? " · Advertised " +
        money(s.monthly_salary) +
        " (" +
        money(s.lower) +
        " – " +
        money(s.upper) +
        "). " +
        s.warning +
        " " +
        s.interval_note
      : " · Actual income");
  $("cards").innerHTML = [
    ["Monthly income", p.budget_monthly_income],
    ["SIP capacity", p.available_monthly_capacity],
    ["Required SIP", p.total_required_monthly_sip],
    [d > 0 ? "Monthly shortfall" : "Monthly surplus", Math.abs(d)],
  ]
    .map(
      ([k, v]) =>
        '<div class="card"><small>' +
        k +
        "</small><strong>" +
        money(v) +
        "</strong></div>",
    )
    .join("");
  const used = Math.min(
      p.available_monthly_capacity,
      p.total_required_monthly_sip,
    ),
    left = p.budget_monthly_income - p.monthly_expenses - p.monthly_emi - used;
  const values = [p.monthly_expenses, p.monthly_emi, used, Math.max(0, left)],
    colors = ["#5984df", "#e7a043", "#09af82", "#99afbe"];
  const total = values.reduce((a, b) => a + b, 0) || 1;
  let start = 0;
  $("donut").style.background =
    "conic-gradient(" +
    values
      .map(
        (v, i) =>
          colors[i] + " " + start + "% " + (start += (100 * v) / total) + "%",
      )
      .join(",") +
    ")";
  $("legend").replaceChildren();
  values.forEach((v, i) => {
    const b = document.createElement("button"),
      label = ["Expenses", "EMI", "Allocated SIP", "Unassigned"][i];
    b.style.borderColor = colors[i];
    b.textContent = label + " · " + money(v);
    b.onclick = () =>
      (b.textContent =
        label +
        " · " +
        (b.textContent.endsWith("%")
          ? money(v)
          : ((100 * v) / total).toFixed(1) + "%"));
    $("legend").append(b);
  });
  if (left < -0.01)
    $("legend").append(
      "Outflow exceeds income by " +
        money(-left) +
        ". Shares use total outflow.",
    );
  const data = p.projection,
    last = data.length - 1,
    peak = Math.max(1, data[last].balance);
  $("year").max = last;
  $("year").value = last;
  $("year").oninput = () => {
    const i = num("year"),
      r = data[i];
    $("value").textContent =
      "Year " +
      i +
      " · " +
      money(r.balance) +
      " projected / " +
      money(r.contributions) +
      " paid in";
    const line = (key, color) =>
      '<polyline fill="none" stroke="' +
      color +
      '" stroke-width="3" points="' +
      data
        .map((v, j) =>
          [10 + (j * 480) / last, 210 - (198 * v[key]) / peak].join(","),
        )
        .join(" ") +
      '"/>';
    $("plot").innerHTML =
      '<svg viewBox="0 0 500 220" role="img" aria-label="Projected balance in green and contributions in blue">' +
      line("balance", "#09af82") +
      line("contributions", "#5984df") +
      '<circle r="6" fill="#09af82" cx="' +
      (10 + (i * 480) / last) +
      '" cy="' +
      (210 - (198 * r.balance) / peak) +
      '"/></svg>';
  };
  $("year").oninput();
  $("funding").innerHTML = p.goals
    .map(
      (g) =>
        '<div class="row"><strong>' +
        esc(g.goal_type) +
        "</strong><span>" +
        g.years +
        " yr · " +
        g.cost_source +
        "</span>" +
        g.progress_percent +
        '% projected</div><progress max="100" value="' +
        g.progress_percent +
        '"></progress><div>Monthly SIP · ' +
        money(g.allocated_monthly_sip) +
        " allocated / " +
        money(g.required_monthly_sip) +
        " required</div><small>Saved " +
        money(g.current_savings) +
        " · Projected " +
        money(g.projected_balance) +
        " / " +
        money(g.future_cost) +
        " target</small>",
    )
    .join("");
}
function scenario() {
  $("scenario").innerHTML =
    '<div class="grid">' +
    field("altS", "Savings %", current.savings_percent, 0.01, 100) +
    field(
      "altR",
      "Return %",
      +(current.expected_investment_return * 100).toFixed(2),
      0,
      30,
    ) +
    result.goals
      .map((g, i) =>
        field("alt" + i, g.goal_type + " years", g.years, 1, 50, true, 1),
      )
      .join("") +
    "</div><button>Compare plans</button>";
}
bind(
  "scenario",
  async () => {
    if (!current) return;
    const proposed = structuredClone(current);
    proposed.savings_percent = num("altS");
    proposed.expected_investment_return = num("altR") / 100;
    let i = 0;
    keys.forEach((k) => {
      if (proposed[k]) proposed[k] = num("alt" + i++);
    });
    proposed.custom_goals.forEach((g) => (g.years = num("alt" + i++)));
    const r = await api("scenario", { baseline: current, proposed });
    $("comparison").innerHTML = ["baseline", "proposed"]
      .map(
        (k) =>
          '<div class="row">' +
          k.toUpperCase() +
          " · Required " +
          money(r[k].total_required_monthly_sip) +
          " · Capacity " +
          money(r[k].available_monthly_capacity) +
          " · " +
          gap(r[k].overall_shortfall_or_surplus) +
          "</div>",
      )
      .join("");
  },
  "submit",
);
$("loanFields").innerHTML =
  field("principal", "Loan ₹", "", 1, 1e10) +
  field("rate", "Annual interest %", "", 0, 100) +
  field("months", "Months", "", 1, 600, true, 1);
bind(
  "loan",
  async () => {
    $("payment").textContent =
      money(
        (
          await api("emi", {
            principal: num("principal"),
            annual_rate: num("rate") / 100,
            months: num("months"),
          })
        ).emi,
      ) + " / month";
  },
  "submit",
);
bind(
  "chat",
  async () => {
    const query = val("question"),
      r = await api("rag/query", { query });
    const el = document.createElement("p");
    el.textContent =
      query +
      "\n" +
      r.answer +
      "\n" +
      [...new Set(r.sources.map((s) => s.source))].join(", ");
    $("messages").append(el);
    el.scrollIntoView({ block: "nearest" });
    $("question").value = "";
  },
  "submit",
);
function requirePlan() {
  if (!current) throw Error("Calculate a plan or try the demo first.");
}
bind("advice", async () => {
  requirePlan();
  const consent = $("consent").checked;
  $("consent").checked = false;
  $("note").textContent = (
    await api("plan/advice?allow_groq=" + consent, current)
  ).ai_advisor_feedback;
});
bind("pdf", async () => {
  requirePlan();
  const a = document.createElement("a");
  a.href = URL.createObjectURL(await api("report", current));
  a.download = "DreamLedger.pdf";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
});
function clearSession() {
  token = "";
  $("guest").hidden = false;
  $("member").hidden = true;
  $("list").replaceChildren();
  $("identity").textContent = "";
  resetPlan();
}
$("reset").onclick = () => {
  resetPlan();
  show(1);
};
function resetPlan() {
  current = result = null;
  demo = false;
  fill();
  $("sample").hidden = true;
  $("results").hidden = true;
  $("welcome").hidden = false;
  for (const id of [
    "estimate",
    "cards",
    "funding",
    "legend",
    "plot",
    "value",
    "payment",
  ])
    $(id).replaceChildren();
  $("loan").reset();
  $("donut").removeAttribute("style");
  $("year").oninput = null;
  $("messages").replaceChildren();
  $("note").textContent = "";
  $("question").value = "";
  $("consent").checked = false;
  $("scenario").textContent = "Calculate a plan first.";
  $("comparison").replaceChildren();
}
bind(
  "auth",
  async (e) => {
    const body = { username: val("user"), password: val("pass") };
    $("pass").value = "";
    if (e.submitter === $("register")) await api("auth/register", body);
    token = (await api("auth/login", body)).token;
    $("guest").hidden = true;
    $("member").hidden = false;
    $("identity").textContent = body.username;
    $("user").value = "";
    await refresh();
  },
  "submit",
);
async function refresh() {
  const rows = await api("plans");
  $("list").textContent = rows.length ? "" : "No saved plans yet.";
  for (const r of rows) {
    const el = document.createElement("div");
    el.className = "row";
    el.innerHTML =
      "<span>" +
      esc(r.plan.name || r.plan.city) +
      " · " +
      esc(r.created) +
      ' UTC</span><button>Open</button><button class="danger">Delete</button>';
    const [open, del] = el.querySelectorAll("button");
    open.onclick = () =>
      run(async () => {
        fill(r.plan);
        await calculate(r.plan, r.plan.name?.startsWith("Sample ·"));
      }, open);
    del.onclick = () =>
      run(async () => {
        if (confirm("Delete this saved plan?")) {
          await api("plans/" + r.id, undefined, "DELETE");
          await refresh();
        }
      }, del);
    $("list").append(el);
  }
}
for (const id of ["save", "store"])
  bind(id, async () => {
    requirePlan();
    if (!token) {
      show(5);
      notice("Sign in or register, then select Save current plan.");
      return;
    }
    const body = { ...current };
    if (demo && !body.name.startsWith("Sample ·"))
      body.name = ("Sample · " + body.name).slice(0, 100);
    await api("plans", body);
    await refresh();
    notice("Plan saved.");
  });
bind("logout", async () => {
  await api("auth/logout", {});
  clearSession();
});
bind("erase", async () => {
  if (confirm("Permanently delete this account and every saved plan?")) {
    await api("account", undefined, "DELETE");
    clearSession();
  }
});
async function init() {
  const o = await api("options");
  for (const [id, data] of [
    ["city", o.cities],
    ["role", o.roles],
    ["band", o.experience_bands],
  ])
    for (const item of data)
      $(id).add(new Option(item.label || item, item.value || item));
  fill();
  const m = await api("model/performance");
  $("metrics").innerHTML =
    "<h3>" +
    esc(m.selected_model) +
    " · " +
    m.clean_rows +
    " usable records</h3><p>" +
    esc(m.selection_rule) +
    "</p>" +
    Object.entries(m.results)
      .map(
        ([k, v]) =>
          '<div class="row"><span>' +
          esc(k) +
          "</span>CV MAE " +
          money(v.CV_MAE) +
          "</div>",
      )
      .join("") +
    "<h3>Held-out employers</h3>MAE " +
    money(m.test_metrics.MAE) +
    " · Median error " +
    money(m.test_metrics.MedianAE) +
    " · R² " +
    m.test_metrics.R2 +
    "<p>" +
    esc(m.limitations) +
    "</p><small>Fliar BI · India Salary Data 2026 · CC BY-NC 4.0</small>";
}
const ready = init();
run(() => ready);
