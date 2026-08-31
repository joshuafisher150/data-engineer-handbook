# Track B — The Internal Candidate Playbook

Run this in parallel with the technical weeks, starting **now**. For an Engineer I req, the
internal track is worth more per hour than the technical track. Not because the technical
work doesn't matter — it does, it's why you'll pass the screen — but because most of the
technical bar is "can be taught," and the things you already have (domain, relationships,
context) are the things that can't.

---

## 0. The compliance line, again

Everything here is about **conversations, visibility, and internal work products**. None of
it involves moving data out of PDS systems. Your capstone runs on synthetic data. When you
demo something to an internal person, demo it on synthetic data, or demo it *inside* PDS's
environment using PDS's tools with your existing authorized access. Do not blur that line —
and if you're unsure whether something crosses it, ask your manager before doing it, not
after.

---

## 1. Map the org (Week 0)

The req names three roles explicitly. Find the humans behind them:

| Role in the posting | What to find out |
|---|---|
| **Data Warehouse Product Owner** | Who is it? What's on their roadmap this year? What are they under pressure to deliver? |
| **Sr Engineer** | Who would you be paired with? What do they build in? |
| **Data Architect** | What's the target-state architecture? Is Fabric a migration in progress or already live? |
| **Business System Analyst (BSA)** | Who translates requests today? You may already work with them. |
| **The hiring manager** | Usually the Manager/Director of Data Engineering or BI. Find them on the org chart. |

Also worth knowing: is this a **new headcount** or a **backfill**? New headcount usually
means a roadmap item they're staffing for — ask what it is. A backfill means there's a
known body of work waiting.

**Action:** Build a one-page map. Names, titles, what they own, whether you've worked with
them.

---

## 2. Get in the room before you apply (Weeks 0–2)

The goal of every conversation below is *not* "please hire me." It's **"I'm making a
deliberate move toward data engineering, I'm already building, and I want your read on
whether I'm aiming at the right things."** That framing is low-pressure, flattering, and
makes them an advisor. Advisors advocate.

### The three conversations

**a) Your own manager — first, and before anything else.**
Do not skip this and do not let them hear it secondhand. Internal moves go badly when the
current manager feels blindsided. Frame it as career development, give them the chance to be
supportive, and ask directly whether they'll back the move. Most managers will; some will
even engineer a transition. If yours won't, you need to know that now, not in week 8.

**b) The Data Warehouse Product Owner or the Sr Engineer — an informational chat.**
Ask for 25 minutes. Questions worth asking:

- What does the data platform look like today, and where is it going? Is Fabric live, in
  migration, or a plan?
- How much of the estate is still SSIS? What's the migration story?
- How does Epic data land — Clarity, Caboodle, or extracts? Who owns those pipelines?
- What breaks most often, and why?
- What would make someone successful in the Engineer I seat in their first 90 days?
- What do you wish analysts understood about how the warehouse is built?

That last question is a gift. It's genuinely useful, it flatters, and the answer is
frequently the exact content of your interview.

**c) The hiring manager or the recruiter — signal intent.**
Once you've had (a) and (b), reach out: you've been working toward this deliberately, here's
what you've been building, you'd like to be considered. Internal recruiting teams generally
want internal placements to work — you're cheaper, faster, and lower-risk than an external
hire.

**Action by end of Week 2:** all three conversations booked or done.

---

## 3. Find a real internal problem and solve it

The single most persuasive artifact an internal candidate can bring is **a real PDS problem
you fixed or credibly scoped**, described without exposing any data.

Start from your own manual work. Every analyst has an inventory:

- A report you rebuild by hand every week
- An Excel file with a fragile chain of lookups
- A metric that two teams calculate differently and argue about
- A data quality issue you work around instead of fixing
- A request that takes three days because the data isn't modeled for it

Pick one. Then, using only tools and access you already have authorization for:

1. Write it up: what's manual, how long it takes, what it costs, what breaks.
2. Propose the engineered version: source, transformation, schedule, validation, owner.
3. If you can, **build it** — even partially, even in the tools you already have.
4. Show it to the DW Product Owner or Sr Engineer and ask for a critique.

Even if you never ship it, step 4 is the interview. You'll have demonstrated exactly the
job: "understand business needs → collaborate on data flow → implement automation to reduce
manual effort." That's three responsibility bullets in one conversation.

**Bonus:** if the fix requires warehouse changes, you have a legitimate reason to be in the
DW team's backlog conversations. That's how internal moves actually happen.

---

## 4. Convert your analyst history into engineering evidence

You have more relevant experience than your resume currently says. Go through the last two
years and re-frame:

| What you'd normally say | What to say instead |
|---|---|
| "Built reports in Power BI" | "Modeled the semantic layer and defined metric logic used by X teams" |
| "Wrote SQL queries" | "Developed SQL against the enterprise warehouse — window functions, incremental logic, performance tuning" |
| "Cleaned data in Excel" | "Identified and documented data quality issues in source systems; built reconciliation checks" |
| "Pulled data for stakeholders" | "Gathered requirements, clarified metric definitions and grain, delivered to spec" |
| "Automated a spreadsheet" | "Reduced a recurring manual process from N hours to automated" |

This is not embellishment — it's using the vocabulary of the target role for work you
actually did. The req literally asks for "2+ years of professional experience in database
development." Analyst SQL work against a warehouse *is* that, if you describe it as that.

**Do not overclaim.** If you haven't built a production pipeline, say "I haven't owned a
production pipeline yet; here's the one I built end-to-end to learn, and here's the internal
process I automated." Honesty plus evidence beats inflation, and an internal hiring manager
can check.

---

## 5. Timeline

| When | Track B action |
|---|---|
| Week 0 | Org map. Talk to your manager. |
| Week 1 | Book the informational chat with DW Product Owner / Sr Engineer. |
| Week 2 | Have the chat. Pick your internal problem from §3. |
| Week 3 | Write up the internal problem + proposed engineered fix. |
| Week 4 | Reach out to recruiter/hiring manager, signal intent. Apply if the req is live. |
| Week 5 | Update resume + LinkedIn with §4 reframing. |
| Week 6 | Show your internal proposal to the DW team; ask for critique. |
| Week 7 | Ask a Fabric/Azure question internally — what's live, what's planned. Shows engagement. |
| Week 8 | Mock interview with someone technical. |
| Week 9 | Capstone demo-able in 5 minutes. Share it with your advocate. |
| Week 10 | Interview reps. Thank-you notes to everyone in §2. |

**If the req closes before you're ready:** apply anyway, and keep every relationship warm.
Reqs at large organizations reopen, get re-leveled, or spawn siblings constantly. The
conversations you've had are what get you the call about the *next* one — and internally,
that call often comes before the posting goes public.

---

## 6. Questions to ask them (have these ready)

Asking good questions is itself a screened signal, and these double as genuinely useful
intel:

- Is the warehouse on SQL Server today, and where does Fabric fit — live, piloting, planned?
- How does Epic data reach the warehouse? Do you work with Clarity, Caboodle, or both?
- How much of the estate is SSIS, and is there a migration underway?
- What does the orchestration layer look like — SQL Agent, ADF, Airflow, Fabric pipelines?
- How does the team handle data quality today? Is there tooling, or is it code review and checks?
- What does the first 90 days look like for an Engineer I?
- How does this team work with analysts? (You'd be the bridge — say so.)
- What's the split between new build and keeping the lights on?
