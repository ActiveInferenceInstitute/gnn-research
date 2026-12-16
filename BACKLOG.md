> Historical design background. Current repository names and contribution instructions are in the README.

# Later research programs

IDs 11–30 have no active assignments. Promote a proposal only after a separate scope decision naming an owner, independent evaluator, comparator budget and contribution beyond existing work. Full sources and methodological constraints are in [later.json](later.json).

## 11 · Tutoring and curriculum design

**Should a tutor teach, test or wait?**

Begin with two prerequisite skills and a confusable misconception. Scale to courses where the teacher infers a learner model and students infer which explanations help them.

Infer mastery, forgetting and misconceptions from answers, latency if available and hints. Offer a probe, explanation, practice or delayed review. Prefer retained learning per learner-minute.

Compare Bayesian knowledge tracing and a mastery rule on future response log loss using learner-held-out sequences. In simulation compare delayed retention under equal teaching time. Remove forgetting.

Release a prerequisite graph and a trace of why each item was selected. Logged choices cannot identify the effect of tutoring actions absent from the records. Reserve causal claims for controlled evaluation.

**Data dependencies.** Versioned ASSISTments response, problem-skill and hint records with learner-level linkage. Include latency only where its definition and completeness are documented.

**Go/no-go.** Proceed once a learner-disjoint time-ordered split and mastery baseline can replay the same response stream. Defer claims about tutoring effects until controlled action variation and delayed retention outcomes are available.

## 12 · Community energy and flexible demand

**When do cooperating buildings create a new peak?**

Grow from two simulated buildings sharing a capacity limit to districts with storage and flexible loads. Existing active inference work already covers building and community control.

Infer occupancy, thermal inertia and neighbors’ flexibility from local meters, forecasts and delayed summaries. Schedule simulated storage and shift flexible demand under comfort constraints.

Give controllers a common forecast error. Compare local control, rule-based demand response and model predictive control on coincident peak, energy cost and discomfort. Hold out weather years.

Publish a CityLearn-compatible stress test for correlated responses. Vary message delay and shared forecast error separately. Look for cases where coordination raises peak demand despite better local forecasts.

**Data dependencies.** CityLearn scenario and weather-file versions, load and tariff time series, comfort bounds and feeder capacity in consistent units.

**Go/no-go.** Proceed once energy balance, comfort constraints and year-disjoint splits replay under equal forecast inputs. Defer district conclusions if either benchmark or novel controller receives different feasible actions.

## 13 · Irrigation commons and water rights

**What keeps downstream users in a shared system?**

Start with an upstream and a downstream user maintaining a canal. Add households, tributaries, seasonal supply and competing allocation rules over several years.

Infer available flow, maintenance quality and others’ willingness to contribute from deliveries and public accounts. Invest, request a reading or adjust simulated withdrawals. Declare group and individual preferences separately.

Vary upstream advantage and reporting accuracy. Compare equal shares, conditional cooperation and self-interested policies. Measure downstream shortfall, total yield and contribution persistence at fixed inflow.

Publish a simulation of rule changes informed by field games. Separate physical scarcity from beliefs about compliance. Report the distribution of outcomes under multiple equity criteria.

**Data dependencies.** Published field-game protocol where available and a documented synthetic canal model with inflow, conveyance losses, allocation rights and task costs.

**Go/no-go.** Proceed once water balance closes and downstream shortfall changes in a known stress case. Defer calibration to real watersheds until authoritative allocation and flow histories are available.

## 14 · Open-source maintenance networks

**Which review prevents a queue from stalling?**

Model one repository, then shared maintainers, dependencies and release cycles across projects. Connect changes in source structure to the social process of review.

Estimate task difficulty, queue pressure and reviewer availability from public event histories. Assign a simulated review, request clarification or batch changes. Prefer timely review without concentrating load.

Compare first-in-first-out, shortest-task and expertise-based routing. Predict time to first response on future repositories. Simulate assignment changes and measure long waits, rework and load concentration.

Publish an anonymized queue replay. Group repeat notifications by underlying change and model incomplete event histories. Keep individuals out of rankings and distinguish observed latency from hypothetical routing improvements.

**Data dependencies.** Bounded GH Archive snapshots joined by immutable repository and change IDs, with timestamp normalization, event coverage and redaction rules.

**Go/no-go.** Proceed once a repository-held-out split and censoring-aware baseline replay. Defer policy effects when the logs omit the reviewer-availability state or relevant alternatives.

## 15 · Weather and adaptive observation

**Where would one more measurement help most?**

Expand the Institute’s four-state weather example to a coastal region with sparse stations, then to linked regions and moving fronts. Begin by choosing observations for a fixed forecaster.

Infer a weather regime, spatial residuals and sensor bias from sparse pressure, wind and temperature. Query a cell, cross-check a station or wait. Prefer lower forecast error within a sampling budget.

Mask reanalysis fields and reveal selected values. Compare uniform, maximum-variance and ensemble sensitivity sampling. Score next-day probabilistic forecasts on held-out years and rare regimes.

Publish a station-placement simulator with moving observation gaps. Use reanalysis as a proxy field and disclose that simulated station readings cannot validate physical deployment.

**Data dependencies.** Pinned WeatherBench 2 variables, grids and UTC times plus a versioned collection of synthetic masks aligned to that grid.

**Go/no-go.** Proceed once a persistence or fixed forecaster and uniform queries run on disjoint years with identical observation budgets. Defer sensor deployment claims until independent physical station readings are available.

## 16 · Grounded language and conversational repair

**When is a question better than a guess?**

Start with a speaker describing a scene to a listener, then add several partners, shared reference and evolving conventions. Extend linguistic inference into consequential action.

Infer intended objects, relations and shared knowledge from an instruction and partial scene. Ask a contrastive question, place an object or revise. Minimize scene errors and unnecessary turns.

Withhold later turns. Compare always-ask, never-ask and entropy-threshold policies. Score human clarification prediction on held-out dialogues and scene accuracy per turn with a simulated respondent.

Release a replay showing alternative referents and the question that would separate them. Counterfactual answers require a respondent model. A recorded dialogue supplies one realized path.

**Data dependencies.** CoDraw-iCR release files with dialogue IDs, scenes, clarification turns and their applicable terms. Supply a separately versioned simulated respondent.

**Go/no-go.** Proceed once scene or dialogue grouping blocks leakage and the held-out labels can support a clarification baseline. Defer alternative-turn claims if they depend on untested respondent behavior.

## 17 · Fisheries and changing ecosystems

**When should a manager buy a better survey?**

Build a stock, survey and fleet loop, then add multiple stocks, regions and management bodies. Couple costly observation to slow recovery under competing ecological hypotheses.

Infer biomass, recruitment regime and sampling bias from surveys, effort and catch. Purchase a simulated survey, revise a harvest rule or wait. Use explicit preferences for stock persistence and stable yield.

In openMSE scenarios compare fixed surveys and a biomass threshold rule to joint monitoring and management. Score time below a stock reference point, yield variability and monitoring cost across unseen regimes.

Release scenario files with independent population and decision models. Vary catchability without changing biomass. Test whether agents mistake easier observation for population growth.

**Data dependencies.** Pinned openMSE operating models with separate recruitment, observation and management components, known recovery trajectories and recorded scenario seeds.

**Go/no-go.** Proceed once catchability can vary with biomass fixed and a fixed-survey comparator reproduces a known trajectory. Defer stock-specific use without licensed surveys, validated stock inputs and a documented reference point.

## 18 · Distributed consensus under delay

**What can a local observer know about agreement?**

Start with a three-replica simulated log, then add changing workloads and heterogeneous links. Extend the existing stack’s failover statistics into a model of sequential belief and observation.

An observer infers progress and message delay from local terms, acknowledgments and elapsed time. Wait, request a status update or issue a forecast. Prefer calibrated estimates with few messages.

Use a reference protocol simulator for the true commit trace. Compare fixed-time and empirical-latency predictors on commit-time log score and messages per estimate. Hold out delay patterns.

Publish a local-view replay that separates an observer’s confidence from protocol guarantees. Keep the protocol unchanged. Forecasting a commit does not certify consensus or replace a formal invariant.

**Data dependencies.** Pinned protocol simulator version, generator for delays and partitions, and an independent committed-index trace with event times.

**Go/no-go.** Proceed once the three-replica reference log passes a known commit and no-commit replay using only local observations. Defer expansion if the forecast trace violates intervention budgets or the truth oracle disagrees with the protocol simulator.

## 19 · Warehouse fleet coordination

**Which local signal prevents congestion?**

Build a narrow aisle and two robots, then multiple workstations and rolling pickup orders. Treat a feasible route and an informative coordination message as separate decisions.

Infer queue lengths, intended routes and new orders from local occupancy and reservations. Wait, reroute or exchange a reservation. Prefer deliveries with bounded delays and low communication.

Use a collision-free planner to enforce feasibility. Compare rolling-horizon planning with and without inferred intent at equal compute and communication limits. Measure throughput, tail delay and deadlock rate.

Release a fleet replay that scales density separately from fleet size. Check whether gains persist when a strong baseline receives the same reservation information.

**Data dependencies.** Versioned grid, job arrival streams and robot kinematics or timing model. Store planner reservations and an independent feasibility checker.

**Go/no-go.** Proceed once the smallest aisle trial checks collision freedom, starvation or deadlock, and equalizes information and compute for both planners. Defer deployment without calibrated movement and service-time data.

## 20 · Participatory budgeting

**Whose priorities remain uncertain after the vote?**

Model voters choosing projects under a fixed budget, then neighborhoods and citywide allocation rounds. Separate information gathering from the rule used to allocate funds.

Infer support for project bundles from partial ballots. Request a comparison, sample another simulated ballot or stop. Fix the voting rule and disclose alternative representation objectives.

Mask known ballots and compare uniform versus uncertainty-directed elicitation. At fixed query count, score agreement with the complete-ballot allocation and underrepresentation of small preference groups.

Publish a rule-comparison tool with synthetic missingness scenarios. A complete recorded ballot set is a reference for the selected rule. Unobserved nonparticipants remain outside the inference.

**Data dependencies.** Versioned Pabulib instance, project costs, rules and ballot format. Define a missingness generator and a disclosure threshold for preference groups.

**Go/no-go.** Proceed once the complete-ballot rule returns a checkable allocation and masking preserves a sealed evaluator. Defer population-representation claims when nonparticipants have no sampling frame.

## 21 · Manufacturing and quality control

**Where is an inspection worth the delay?**

Move from a two-machine line to job shops with parallel stations, rework and supplier batches. Jointly schedule production and inspections while a defect source remains hidden.

Infer machine condition and batch quality from durations, inspection results and downstream rework. Route, inspect or reschedule. Prefer timely completion and fewer escaped defects.

Overlay a disclosed defect process on public scheduling instances. Compare periodic inspection, shortest-processing-time dispatch and a rolling optimizer. Hold out job mixes and score escaped defects at matched tardiness.

Publish paired schedules sharing identical latent faults. The synthetic quality layer must stay separate from the benchmark’s processing times. Check sensitivity to correlated defects.

**Data dependencies.** Pinned job-shop instances and a separate synthetic defect model with named batch IDs, timing and certificate of matched fault draws.

**Go/no-go.** Proceed once a small instance replays two feasible schedules and compares escaped defects within a predefined tardiness budget. Defer real quality-effect claims until measured defect and rework records are available.

## 22 · Collaborative maps and spatial memory

**Which part of a map needs another observation?**

Start with changes in one neighborhood and scale to an atlas of regions updated by contributors with different coverage. Separate change in the world from change in its record.

Infer feature persistence, coverage gaps and source dependence from timestamped edits and independent simulated audits. Revisit, reconcile or defer. Prefer accurate coverage per survey-hour.

Compare oldest-first, recent-edit density and uncertainty sampling. Predict future edits in held-out regions. Separately score feature error against an independently audited or simulated map.

Publish a map of uncertainty and observation age. Repeated imports can create spurious consensus. A later edit informs a model of editing, while physical accuracy needs independent checks.

**Data dependencies.** Pinned OpenStreetMap extract and history interval, import markers and a permitted independent audit or generated truth layer for the same features.

**Go/no-go.** Proceed once duplication by common imports can be identified and a region-disjoint split plus audit baseline can be replayed. Defer physical accuracy claims where only edit history is available.

## 23 · Auctions and preference discovery

**How many bundle valuations must a market ask for?**

Start with three indivisible goods and two bidders. Grow to exchange networks with substitutes and complements. Limit what the clearing process knows about private valuations.

Infer values and complementarities from partial package bids. Query another bundle, refine an allocation or close. Prefer high simulated surplus under a strict question budget.

Enumerate the exact optimum in small instances. Compare random, highest-uncertainty and regret-directed elicitation. Measure welfare gap and queries to a fixed tolerance on unseen valuation families.

Release partial bid histories with full values sealed for scoring. Test truthful and strategic response models separately. Accurate value inference does not establish incentive compatibility.

**Data dependencies.** Pinned valuation generators or auction-test instances with full values sealed, explicit query semantics and an independent exact allocation oracle.

**Go/no-go.** Proceed once small allocations can be enumerated and matched-query baselines agree with the oracle on known cases. Defer incentive claims until strategic responses receive a separate model and test.

## 24 · Cumulative culture and technology

**Which social learning rules preserve an invention?**

Begin with one artifact passed down a chain. Expand to overlapping generations, tool families, communication networks and changing environments. Separate copying a design from understanding its function.

Learners infer component effects and demonstrator reliability from partial designs and payoffs. Copy, modify, combine or teach. Prefer effective artifacts within a learning budget.

Hold demonstrations per learner constant. Compare prestige bias, payoff-biased copying and individual search. Score retained improvements, independent rediscoveries and performance after an environmental shift.

Publish artifact genealogies with controlled losses of transmission. Remove access to demonstrator identity and measure when many copies of one innovation crowd out independent experiments.

**Data dependencies.** Versioned artifact component graph, payoff function, transmission mechanism and independent lineage seeds with explicit lineage IDs.

**Go/no-go.** Proceed once a known discovery and loss both replay and copying and search receive equal demonstration budgets. Defer empirical cultural claims until comparable transmission records and a defensible independent unit exist.

## 25 · Migration and community science

**Did the birds move, or did the observers?**

Expand from repeated visits at one site to regional passage and continental flyways. Give observation effort its own dynamics alongside seasonal occupancy.

Infer presence, arrival date and detectability from complete checklists, effort and season. Revisit, sample another cell or wait. Prefer calibrated range estimates at fixed travel effort.

Compare an effort-aware occupancy model, opportunistic counts and adaptive sampling. Hold out regions and seasons. Score checklist prediction on observations and arrival error under known simulated migration.

Publish an effort-sensitive atlas using permitted, aggregated observations. Keep detection separate from absence. Test robustness when most observers visit the same accessible sites.

**Data dependencies.** Permitted complete checklists with effort, place and timing covariates plus a synthetic migration benchmark with sealed arrivals. Apply sensitive-location and redistribution restrictions.

**Go/no-go.** Proceed once repeated-visit units and region-season split support an effort-aware baseline with independent arrivals in simulation. Defer real arrival estimates when effort and occupancy cannot be identified separately.

## 26 · Visual search and scene construction

**Which glance reveals the structure of a scene?**

Build from a masked array to objects in scenes and sequential tasks. Replace static binary occupancy with uncertain scene structure, partial visibility and a moving field of view.

Infer object identity, location and task context from local image patches. Fixate, zoom, revisit or report. Balance accurate recognition against viewing time and movement cost.

Compare saliency, center bias and greedy information gain with equal pixel budgets. Score recognition versus glimpses on unseen scenes. Use human fixations separately to test predicted gaze distributions.

Publish scan paths with per-glimpse posterior changes. Prior active vision work is substantial. The contribution is a controlled comparison of task success and human gaze under identical visibility constraints.

**Data dependencies.** Pinned images, task labels, permitted held-out scene IDs and exact visibility masks. Use a distinct fixation file for a gaze comparison.

**Go/no-go.** Proceed once compared policies see the same pixel budget and no unobserved pixel enters agent features. Defer claims about human gaze when fixation tasks or image sets differ.

## 27 · Motor learning and tool use

**Did the tool change, or did the movement drift?**

Start with a cursor rotated relative to a hand, then tools with multiple contexts and delayed feedback. Separate fast strategic aiming from slow adaptation.

Infer mapping, context switches and sensory reliability from cursor errors and reported aim when available. Aim, sample a calibration movement or continue. Prefer accuracy with limited effort.

Compare a two-rate state-space model and a contextual learner on held-out rotation sequences. Score trial-wise errors, aftereffects and recovery. Fit behavior before testing active calibration in simulation.

Publish a perturbation suite where identical errors arise from different causes. Report model recovery because multiple hidden learning mechanisms can produce similar adaptation curves.

**Data dependencies.** Trial-level cursor, target, perturbation and feedback timing records with participant-level splits. Identify which trials supply aim reports and aftereffects.

**Go/no-go.** Proceed once two-rate and contextual baselines reproduce known synthetic recovery curves and a preregistered recovery criterion distinguishes proposed latent mechanisms. Defer mechanism interpretation if identification fails.

## 28 · Ancient inscriptions and damaged texts

**Which missing mark would resolve an attribution?**

Begin with one fragment and candidate readings. Add scribal conventions, dates, regions and potentially related copies. Move from filling gaps to choosing which evidence a scholar should inspect.

Infer text, provenance and damage from visible characters and metadata. Reveal a masked span, consult a parallel or abstain. Prefer calibrated restorations with few inspections.

Mask preserved characters and split related inscriptions together. Compare character n-grams, a contextual restorer and entropy-based reveals. Score held-out character log loss and date error by query count.

Release a fragment browser showing incompatible readings and their support. Artificial masks supply ground truth only on preserved material. Genuine losses remain unresolved without independent evidence.

**Data dependencies.** Pinned licensed corpus with transcription states, linkage across fragments and parallels, and edition metadata. Mark which text was preserved before artificial masking.

**Go/no-go.** Proceed once related witnesses remain within one split and preserved characters supply evaluable query outcomes. Defer conclusions about authentic losses where independent evidence is absent.

## 29 · Team sport and collective anticipation

**Can local views explain a team’s next pass?**

Move from three-player passing patterns to full football possessions and changing formations. Model teammates and opponents with different observations of the same play.

Estimate intended runs, open passing lanes and team intent from short movement histories under synthetic viewing masks. Pass, carry or delay. Trade possession retention against progress.

Compare nearest-player, geometry-only and trajectory-based predictors at matched visibility. Score next-receiver log loss and calibration on held-out matches. Evaluate alternative actions only in a simulator.

Release a synchronized field replay showing what each simulated player could see. Use sample data for the prototype. Tracking coordinates do not reveal gaze or establish a player’s mental state.

**Data dependencies.** Pinned, permitted Metrica tracking and event files aligned by clock, with match and possession IDs and separately documented synthetic visibility masks.

**Go/no-go.** Proceed once the alignment is checked at pass events and matches stay disjoint while predictors share visibility. Defer judgments about unobserved intent or action effects without a separately validated source.

## 30 · The city as coupled infrastructure

**What happens when the bus fleet and the grid plan together?**

Connect the transit and community-energy projects through an electric bus depot. Add supply deliveries only after the first coupling works. Scale from one corridor to a city with several operators.

Separate dispatch, charging and district agents infer queues, demand and available capacity on different clocks. Exchange forecasts, shift simulated charging or revise departures. Keep service and capacity constraints explicit.

Replay matched travel and weather shocks. Compare separate policies, routed beliefs and a centralized scheduler at matched information and compute. Score missed trips, peak load, waiting time and distributional impacts.

Release a co-simulation with timestamped messages and unit checks. Delay or remove each link. If independent controllers match coordination, report that result before adding another city system.

**Data dependencies.** Versioned transit 09 and community energy 12 outputs, linked depot capacity and charger parameters, plus shock traces synchronized by a shared clock and unit dictionary.

**Go/no-go.** Proceed after both component gates pass and a two-system replay closes energy and schedule constraints with equal information and compute. Defer delivery or citywide couplings until this replay demonstrates an advantage or a diagnosed failure mode.
