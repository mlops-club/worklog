# worklog

![Ever been here? A stick-figure comic: an engineering manager, pinching the bridge of his nose, tells an engineer that a month was too long for work the manager could have done in a week.](dialogue.png)

AI is impacting all of our jobs in some way. We are all a bit stressed.

Have you felt that people are quicker to judge? Sharper elbows? Cutting comments?

Honestly, if your situation is like this comic, you are probably too far gone for facts and logic to be helpful. But maybe you can prevent ever getting here by telling the story of your wins earlier and often.

## Keep an automatic work log

For every hour of every day, be able to answer **what** you worked on, **why** it was the highest priority, **who** it was for, and how much it **cost**.

Beyond being able to defend your decisions, tracking cost per intent, per PR, per issue, etc. is a central part of a software factory.

![Diagram: seven kinds of tools (agent harness, dictation, agent multiplexer, issues and code, chat and email, docs, meeting notes) feed one worklog, which answers What, Why, Who and Cost. The tools I use are in bold.](sources-mn.png)

> [!NOTE]
> About your data: `worklog` helps gather a structured knowledge base of your data. It keeps your data locally or, where possible, it leaves your data in place, e.g. in google drive, and accesses it over standard MCPs, CLIs, etc. 
>
> `worklog` pre-calculates metrics and adds correlated IDs to help tie cost to work and communications. You will use your harness to query that data, so data leaves to whatever LLM provider you use to answer questions about it.
>
> The data you choose to integrate comes down to: what data are you okay to travel to your machine? And what data are you okay sending to your LLM provider via your harness as you ask questions about it?

> [!NOTE]
> We are anti-surveillance. Companies are increasingly going to monitor every minute of our days. This is wrong. It has always been wrong. But it is easier now, hence this project. Companies will build surveillance into their software factories. An open-source effort like this should be *individual first*. We should know this information about ourselves and argue that our companies don't have to. Yet again, companies will push us to have cheaper, weaker machines and do all development through a browser. A benefit they will claim is: this lets us measure the cost of our work and see where our effort is going. A more decentralized alternative like worklog will defang that argument somewhat. And worklog can work alongside any software factory, whether it's cloud-first or local-first, which means it's helpful for individuals, too.

## Why worklog exists

Eric is a professional engineer. People pay Eric to deliver outcomes that they want. Eric has limited time and attention, so every piece of work Eric picks up makes another piece of work wait. Eric's problems are complex: at the start, nobody knows the whole problem, including the customer. So Eric works by continuous discovery. Each step tests an assumption, and the test either confirms the assumption or breaks it. Most of a month goes to learning which architecture to build. Once Eric knows, building that architecture is the quick part.

**We want** Eric to defend his decisions about what Eric worked on and to see what the work cost, **so it's important that when** a piece of work starts or changes course, **then** what the work was, why the work happened, who asked or decided, and how much the work cost are recorded from the tools Eric already uses.

| Source      | What | Why | Who | How much |
|-------------|:----:|:---:|:---:|:--------:|
| Claude Code |  ●   |  ●  |  ●  |    ●     |
| Spokenly    |      |  ●  |     |    ●     |
| Paradev     |  ●   |     |     |    ●     |
| GitHub      |  ●   |     |  ●  |          |
| Slack       |      |  ●  |  ●  |          |
| Google Docs |      |  ●  |  ●  |          |
| Zoom        |      |  ●  |  ●  |          |

## A story to illustrate complex vs. complicated

### From a Linkedin post:

> I recently did a company-wide observability rollout. 
> 
> I was new-ish to OpenTelemetry \[[project site](https://opentelemetry.io/)\] (it's come a long way since 2025!)
> 
> New to K8s.
> 
> New to the impact AI has had on the observability space.
> 
> New to the 'wide events' \[[Honeycomb blog on wide events](https://www.honeycomb.io/blog/wide-events-vs-three-pillars-ai-observability-costs)\] way of thinking about telemetry.
> 
> New to SLOs. \[[Google SRE book chapter](https://sre.google/sre-book/service-level-objectives/)\]
> 
> New to 'outside-in uptime monitoring'.
> 
> New to incident response management.
> 
> Unsure if I should go with an all-in-one tool, or multiple 'sharp knives'.
> 
> And I was in a new org- so there were priorities to figure out.
> 
> This isn't even 10% of the meandering that happened along the way.
> 
> I am very proud of the final result. MTTR went down from 8+ hours to <5m. We had all-day war room meetings because we didn't know what changed, and those went away. Clear roles. Etc.
> 
> But the story around the rollout wasn't always positive. This is a really good example of getting wrecked by unknown unknowns and struggling to communicate those as you go and after the fact.
> 
> If you looked back what was actually built: some services were instrumented, we had a doc of practices to follow, we had some IaC-scripted uptime alerts, and we had an on-call rotation.
> 
> You could look at that and go: "that took 2.5 months?? and there's still more polish you're saying we could do?"
> 
> I think this is a good example of how your 'footprints in the sand' wash away behind you when you work on a complex problem.
> 
> The final build? If you could start over with all the knowledge you have now. You could do it in half the time. Or less!
> 
> I mean, I just played through the Zelda: Ocarina of Time remake. Took 4 weeks. It was so fun, I did it again. Took 3 days haha.
> 
> I think people more or less understand that you don't perfectly understand big problems at the outset, so you have to learn and update as you go. I mean, that's why we got rid of waterfall (or did we? lol)
> 
> You should *definitely* surface complexity as it arises and let 'product' make the call on where you pivot or persist... and yet, organizational memory is just short.
> 
> Even when you do that, the narrative around you can still quickly become: 'Eric? Isn't that the guy who has been working on monitoring forever?'
> 
> Anyway, I think there's a lot to learn from this experience. I've reflected on it a lot, and I will keep doing so.
> 
> One thing I'm sure of: I want to make it easier to share the story of the learnings and updates that are made along the path of a complex project.

![A tall ballpoint-pen comic: one engineer's path through a dark cave, lighting up discoveries and sticking decision notes beside them, then coming out to a manager who asks what they've been doing all this time.](cave.jpg)

### Introducing the Cynefin framework \[written by claude\]

**Complexity theory and the Cynefin framework.** Complexity theory studies systems whose behaviour emerges from many interacting parts, so you can't predict it by analysing the parts. Cynefin \[[Wikipedia overview](https://en.wikipedia.org/wiki/Cynefin_framework)\] is Dave Snowden's way of using that idea for decisions. It sorts situations by how cause and effect relate:

| Domain | Cause and effect | Approach | Practice |
|---|---|---|---|
| Clear (formerly "simple", then "obvious") | Self-evident | sense → categorise → respond | best practice |
| Complicated | Knowable through analysis or expertise | sense → analyse → respond | good practice |
| Complex | Perceivable only in hindsight | probe → sense → respond | emergent practice |
| Chaotic | None you can perceive | act → sense → respond | novel practice |

**1. The request sounded complicated. The work was complex.** "Set up observability" sounds like expert work with known good practice: choose a vendor, build dashboards, add alerts. In complicated work you can analyse up front, write a plan, and judge success by whether the planned outputs were delivered. "You don't have a single dashboard" uses exactly that measure.

Your month didn't behave that way. The decisive facts couldn't be found by analysis. You only learned them by doing something and seeing what came back. Even the vendors told you so: "the only way to size your bill is to start logging everything and see how much it is." That sentence is close to a definition of the complex domain.

**2. Each beat in the cave is a probe → sense → respond loop.**

| Probe | Sense | Respond |
|---|---|---|
| Look into billing | Vendors bill differently, and you can only size the bill by trying | Log everything |
| Log everything | One k8s node generates 500GB/day of metrics, even with few requests | Filter those down |
| Build towards dashboards | Dashboards pile up, and asking AI ad hoc questions can be better | Deprioritise dashboards |
| Follow Honeycomb's guidance \[[Honeycomb blog](https://www.honeycomb.io/blog/wide-events-vs-three-pillars-ai-observability-costs)\] | AI answers ad hoc questions better over fewer, wider spans | Favour wide spans |
| Plan the rollout | Standard key-value pairs have to exist in every service, company-wide | Start with a few services |

The probes were sequential, not a parallel portfolio \[[Cynefin wiki on safe-to-fail probes](https://cynefin.io/wiki/Safe_to_fail_probes)\], so this is an informal version of the method rather than textbook Cynefin. The shape is the same: act, see what the system says, adjust. The output of a probe is learning, not a deliverable. That's why the Result card has "data format validated" and no dashboards.

**3. The manager's reaction is a known failure mode.** Snowden and Boone describe it directly \[[their 2007 HBR article, PDF copy](https://www.isbe.net/Documents_Ed_Stat/Leaders_Framework_Decision_Making.pdf)\]: leaders in complex situations who don't see that the work needs experimenting become impatient, and want plans with defined outcomes. Your manager is a believable person making a predictable mistake. That's why the comic is drawn the way it is, with crossed arms and no shouting.

**4. Retrospective coherence explains why the month looks like wandering, and why the story gets lost.** Looking back, your path looks like the obvious one. At the time it was one of many you could have taken \[[Kurtz & Snowden 2003, summarised by The Morning Paper](https://blog.acolyer.org/2017/10/17/the-new-dynamics-of-strategy-sense-making-in-a-complex-and-complicated-world/)\], and the turns happened because of things you only learned on the way. From outside, only the exit is visible. The Cynefin wiki adds a second problem \[[Cynefin wiki on retrospective coherence](https://cynefin.io/wiki/Retrospective_coherence)\]: later accounts of events get reshaped by what's politically useful at the time of retelling. By the time "what have you been doing?" is asked, your own memory of why you turned at each point has already faded or been rewritten. That's the strongest link to worklog: write down the reason at the moment of the decision, before hindsight cleans up the story.

> [!NOTE]
> Eric here: the idea behind SenseMaker is fascinating. I'd like to point out: 
>
> 1. `worklog` seeks to get direct quotes from Slack, call transcripts, Google docs, etc. so that multiple perspectives are represented. Stories are much more powerful if you can quote others. The goal is not to paint anyone in a bad light, but to be objective.
>
> 2. Also, you could possibly get a SenseMaker-like result by combining the `worklog` reports of multiple people on a team.

**5. Observability is a complexity idea, twice over.**
- **In software:** Charity Majors' framing is that monitoring covers *known unknowns*, the failures you can anticipate and put on a dashboard. Observability covers *unknown unknowns* in distributed systems \[[Majors' Chaos Conf 2018 talk, Gremlin write-up](https://www.gremlin.com/blog/charity-majors-closing-the-loop-on-chaos-with-observability-chaos-conf-2018)\]. Its building block is the wide event: structured key-value pairs with many fields and many distinct values per field \[[Observability Engineering, ch. 5](https://www.oreilly.com/library/view/observability-engineering/9781492076438/ch05.html)\]. Dashboards are questions decided in advance; ad hoc queries over wide events let you ask questions you didn't know you'd have. In the cave, the engineer learns the complexity lesson *about the system*: you can't fix your questions in advance. That's the same lesson the project itself teaches.
- **In control theory:** Kalman (1960) defined observability as how well a system's internal state can be inferred from its external outputs \[[Wikipedia on observability in control theory](https://en.wikipedia.org/wiki/Observability)\]. Your manager has the same problem with your work: they can only see outputs, like dashboards and PRs, not the internal state, meaning the decisions and what was learned. Worklog is meant to make *your work* observable in Kalman's sense, so someone else can infer the state from the record.

**6. The end of the cave is the start of complicated work.** Cynefin describes a drift as knowledge grows, from complex towards complicated \[[Wikipedia, "clockwise drift"](https://en.wikipedia.org/wiki/Cynefin_framework)\]. Once you've chosen wide spans and a few standard key-value pairs and proved them on a few services, rolling them out to every service is mostly known work you can plan. So the honest summary of the month is: *we turned a complex problem into a complicated one*. From that point the manager's way of tracking progress starts to fit. Snowden's own advice for when you're unsure which domain you're in is to assume it's complex \[[InfoQ interview with Snowden](https://www.infoq.com/articles/book-review-cynefin)\].

**7. Cynefin has roots in narrative.** Kurtz and Snowden built the framework out of research on narrative and complexity in organisations. Snowden's later tool, SenseMaker \[[research paper on SenseMaker](https://mdpi.com/2079-8954/7/2/25)\], collects many people's short stories, captured close to the moment without asking them to evaluate anything, and looks for patterns across them. Worklog is different: it's a record of one person's decisions, not a tool for many voices. The shared instinct is to capture fragments as they happen, because the reconstructed story is the one you can't trust.

## Go deeper

- **Intent**: what and why
- **People**: who
- **Cost**: how much
- **Review**: was it worth it
