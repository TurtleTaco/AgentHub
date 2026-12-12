# White space for a data + foundation-model + RL + simulation + robotics team

_Goal: avoid head-to-head fights; build for the world after robots are deployed at scale._

> Become the neutral referee for millions of deployed robots: prove each AI update is safe, score every task, reconstruct every incident, and recycle that evidence into retraining and insurance.

_Lenses: trust = trust & assurance, infra = model infrastructure, data = data economy, fleet = fleet aftermath, native = robot-native economy, frontier = under-served domains._

## Themes

- **Robot safety evidence:** New EU rules from Dec 2026 make robot updates and incidents legal evidence questions; insurers and certifiers need a neutral supplier.
- **Learning from deployed fleets:** Demo data plateaus; deployed fleets generate failures and fixes daily. Scoring and learning from them is the team's core skill.
- **Robot data economy:** Robot data now trades and increasingly comes from homes, yet nobody prices it by usefulness or protects privacy without hurting models.
- **Robot afterlife economy:** Millions of robots leased now will be returned, resold and scrapped in the 2030s; grading and teardown have almost no players.
- **Neglected field frontiers:** Forestry, fish farms and nuclear sites have under 15 robot firms each; messy physics favors simulation and trial-and-error learning over hand-coding.

## Avoid head-to-head

- **Generalist robot brains:** 80 vision-language-action model firms raised $16.7B; Skild AI, Physical Intelligence (π) lead.
- **Hosted fine-tuning and RL services:** RL and post-training node: 23 firms, $16.4B; PI API, microagi and Dream Labs sell fine-tuning.
- **Teleop and first-person data factories:** Teleop (52 firms, $18.4B) and human-video data (54 firms, $19.2B); Scale AI, Generalist AI dominate.
- **Annotation and labeling services:** 30 firms, $16.7B raised; Scale AI, Labelbox, Encord and Sama compete on price and scale.
- **World models and neural simulators:** 73 firms, $16.4B combined; World Labs, Runway, Waymo and Wayve lead generative world simulation.
- **Scenario simulation and pre-deployment validation:** Vehicle simulation: 37 firms, $10.3B; validation: 52 firms, $6.1B; Applied Intuition and Foretellix lead.
- **Fleet plumbing: updates, orchestration, teleop:** Orchestration 84 firms, teleoperation 83, monitoring 37; Formant, Viam, Brain Corp, Miru already serve fleets.
- **Robot log, replay and debug tools:** Data infrastructure: 30 firms, $831M; Nominal, Foxglove, Sift and Rerun own engineer tooling. Integrate instead.

## Ranked opportunities

| # | Opportunity | Theme | Horizon | Crowding (0-5) | Lenses |
|---:|---|---|---|---:|---:|
| 1 | Safety proof for every robot AI update | Robot safety evidence | Now (2026-27) | 3 | 4 |
| 2 | Neutral judges that score robot work | Learning from deployed fleets | Now (2026-27) | 2 | 3 |
| 3 | Robot black box and incident forensics | Robot safety evidence | Now (2026-27) | 3 | 3 |
| 4 | Fleet learning from takeovers and failures | Learning from deployed fleets | Now (2026-27) | 4 | 3 |
| 5 | Price robot data by measured usefulness | Robot data economy | Next (2028-30) | 2 | 2 |
| 6 | Attack-test and harden robot AI models | Robot safety evidence | Now (2026-27) | 3 | 1 |
| 7 | Privacy and consent layer for robot data | Robot data economy | Now (2026-27) | 3 | 2 |
| 8 | Robot disassembly of motors and actuators | Robot afterlife economy | Next (2028-30) | 2 | 1 |
| 9 | Used-robot grading and resale value index | Robot afterlife economy | Next (2028-30) | 2 | 1 |
| 10 | Learned crane control for forestry machines | Neglected field frontiers | Now (2026-27) | 3 | 1 |
| 11 | Underwater repair autonomy for fish farms | Neglected field frontiers | Now (2026-27) | 3 | 1 |
| 12 | Learned autonomy for nuclear waste and fusion | Neglected field frontiers | Later (2031+) | 3 | 1 |

### 1. Safety proof for every robot AI update

Shows exactly what each retraining changed in a robot's behavior, whether it got worse, and packages that proof for EU certifiers and insurers.

- From 20 Jan 2027, EU rules require certifier review of self-learning safety functions and five-year update logs.
- Weekly retraining makes full recertification uneconomic: certify the operating range once, then verify each change.
- Update plumbing is crowded (Viam, Miru); scenario testers rerun test suites but cannot say what changed.
- Waymo's 3,067-vehicle software recall shows one bad update reaches a whole fleet at once.

- **First product:** Behavior-diff report: replay fleet logs against the new model, flag regressions per hazard, auto-draft the certifier dossier.
- **Buyers:** EU-bound humanoid and mobile-manipulator makers, robot fleet operators, EU certifiers, robot insurers
- **Team edge:** They build the fine-tuning, human-feedback training and distillation that cause regressions, so they know where to probe.
- **Found by lenses:** trust, infra, fleet, native
- **Nearest players:** Saphira AI (Saphira, Inc.), Applied Intuition, SafeWorld, NVIDIA, LatentWorlds AI, Copper Robotics Inc.
- **First 12 months:**
  - Co-write an update-evidence template with one EU certifier such as TÜV SÜD or Nemko
  - Ship behavior-diff checks on two open robot model families, e.g. GR00T and pi0
  - Sign three EU-bound robot makers before their first 2027 update cycle
  - Validate that replay predictions match real regressions on two partner fleets
- **Stop if:**
  - NVIDIA, Applied Intuition or TÜV SÜD/Accenture bundle update evidence for free
  - Certifiers reject simulation-replay evidence, or makers freeze models sold into the EU
  - Targeted checks miss regressions that full test reruns catch

### 2. Neutral judges that score robot work

Neutral AI models that score whether a robot finished a task or is about to fail, used for retraining, billing and safety.

- Reward models (scores that guide trial-and-error learning) are built in-house today; nobody sells one neutrally.
- Pay-per-task robot contracts and robot lenders like Cenotian need proof the work was actually done.
- The same scorer, distilled small, becomes an independent early-warning monitor beside any robot brain.
- Every scored task enlarges a cross-brand failure library that rivals cannot copy.

- **First product:** Progress-and-failure scoring API for packing and kitting, sold to fine-tuning platforms and for pay-per-task billing.
- **Buyers:** Robot fine-tuning platforms, robots-as-a-service operators, robot financiers and insurers, safety-controller vendors
- **Team edge:** Reward modeling, calibration and distillation are core skills; multi-robot data engineering builds the labeled training corpus.
- **Found by lenses:** infra, native, trust
- **Nearest players:** Most Robotic, XDOF, Google DeepMind (Gemini Robotics, Genie, MuJoCo), Deploy Robotics (Deploy), Konnex (Konnex World), FORT Robotics
- **First 12 months:**
  - Train progress and failure scorers on licensed multi-robot episodes with human-checked labels
  - Beat Gemini Robotics-ER on a public calibration benchmark across ten robot types
  - Plug into openpi, GR00T and LeRobot training stacks as a reward add-on
  - Two financiers use verdicts as payment milestones; hit 98% agreement with human auditors
- **Stop if:**
  - Gemini Robotics-ER or NVIDIA Cosmos match accuracy for free within 12 months
  - Buyers accept vendor dashboards; nobody pays for third-party verdicts
  - Distilled monitor false-stop rate stays above 1%, killing throughput

### 3. Robot black box and incident forensics

A tamper-proof recorder plus simulation replay that shows whether a robot accident was caused by the model, sensors, operator or surroundings.

- EU Product Liability Directive (Dec 2026) lets courts demand logs; missing logs mean presumed defect.
- Insurers now write humanoid cover (Tokio Marine HCC, Koop) but lack loss data to price it.
- Log tools (Foxglove, Heex) serve engineers; none give court-grade, chain-of-custody cause attribution.
- Pooled, anonymized incidents become a cross-brand loss database and recorder standard, like car telematics.

- **First product:** Recorder software kit binding each action to model version; insurers get risk scores, adjusters get reconstruction reports.
- **Buyers:** Robot insurers, loss adjusters, product-liability law firms, EU-bound robot makers, large fleet operators
- **Team edge:** Rebuilding incidents in simulation and rerunning the robot's model what-if style answers causation; log-viewer firms cannot.
- **Found by lenses:** trust, data, fleet
- **Nearest players:** Foxglove (Foxglove Technologies, Inc.), Heex Technologies, Alias Robotics, Alloy Robotics (Alloy), Koop Technologies (Koop Insurance), Valgo
- **First 12 months:**
  - Ship recorder for ROS 2, Unitree and AgiBot robots meeting EU log rules
  - Partner with Koop or Tokio Marine HCC: recorder installed for premium discount
  - Reconstruct 20-50 real incidents; publish an anonymized failure taxonomy
  - Propose an open robot event-recorder format to ISO and IEEE working groups
- **Stop if:**
  - Foxglove, Alloy or NVIDIA Halos ship court-grade logging within 12 months
  - Insurers keep pricing robot cover without telemetry or reconstruction by 2028
  - OEMs refuse anonymized incident sharing even with legal shielding

### 4. Fleet learning from takeovers and failures

Turns operator takeovers and failures in a customer's fleet into safety-checked retraining of whatever robot model they license, inside their own servers.

- Trial-and-error learning on deployment data halves failures (PI RECAP, AgiBot LWD), but labs keep it in-house.
- Crowded at the edges: PI API, microagi ($55M) and Dream Labs ($90M) already sell fine-tuning.
- Openings: reward models from takeovers, nightly updates in the buyer's own servers, owner-held model copies.
- Site success rate drives robots-as-a-service margins, and deployment experience compounds with fleet size.

- **First product:** On-premises takeover-to-reward pipeline with nightly safety-gated updates for GR00T, openpi and other open models.
- **Buyers:** Robots-as-a-service operators and integrators running 50+ manipulators on licensed or open models
- **Team edge:** Feedback-driven post-training (as in chatbot RLHF), reward modeling and simulation safety gates are what demo fine-tuners lack.
- **Found by lenses:** data, fleet, infra
- **Nearest players:** Physical Intelligence (π), microagi (MicroAGI), Enact, Neuracore, NVIDIA, General Instinct
- **First 12 months:**
  - Sign three operators with 50+ robots each, deploying on their own servers
  - Ship takeover miner and reward model on GR00T and openpi checkpoints
  - Cut takeovers per robot-hour 30% within 90 days versus vendor updates
  - Price per robot-month, with a share tied to measured improvement
- **Stop if:**
  - PI or NVIDIA ship self-serve on-premises learning from takeovers by 2027
  - Gains under 20% versus plain fine-tuning on the same corrections
  - Fewer than 30% of target fleets allow third-party model updates

### 5. Price robot data by measured usefulness

A neutral service that measures how much a robot dataset actually improves a buyer's model, so data can be priced fairly.

- Robot data now trades (Kinetic Blocks, Maniformer, Mecka) but is priced by hours, not usefulness.
- Buyers want proof of performance gains; research methods (CUPID, DataMIL) exist but nobody productizes them.
- EU Data Act licences push fleet logs to market; operators need a price to negotiate rights.
- Certified improvement ('lift') scores can become the market's pricing standard, like credit ratings.

- **First product:** Train the buyer's model with and without a dataset on sealed neutral servers; issue a certified lift score.
- **Buyers:** Robot data marketplaces and vendors, model labs and robot makers buying data, fleet operators
- **Team edge:** Valuation needs credible training runs at foundation-model scale plus provenance-tracked data pipelines; both are home turf.
- **Found by lenses:** data, native
- **Nearest players:** Kinetic Blocks (Kinetic Blocks AS), Maniformer (Shanghai Maniformer Embodied Intelligence Technology Co., Ltd.), Mecka AI (Mecka), Scale AI (Physical AI Data Engine), XDOF, Encord
- **First 12 months:**
  - Publish an open lift benchmark: five base robot models, fixed tasks, sim plus real
  - Attach lift scores to listings on Kinetic Blocks or Maniformer
  - Score purchases for two labs; show predicted versus realized gains
  - Pilot fleet-log licensing with three operators on a standard rights template
- **Stop if:**
  - Lift scores fail to transfer across buyer models (rank correlation under 0.5)
  - Third-party robot-data spend stays under $1B a year by 2029
  - Marketplaces or labs build lift scoring in-house

### 6. Attack-test and harden robot AI models

Finds ways to trick robot AI models with words, images or instructions into unsafe actions, then retrains them to resist.

- 2025-26 papers show prompts, stickers and instruction edits can steer robot models to targeted actions.
- Cyber vendors (VicOne, Alias Robotics) test networks and perception; nobody sells model-level hardening.
- DARPA says operational red-teaming for battlefield physical AI does not yet exist.
- Risk grows with every robot in public spaces; insurers will want robustness evidence.

- **First product:** Automated attack harness run on a customer's robot model in simulation, delivered with a hardening fine-tune.
- **Buyers:** Robot model labs, home-robot and humanoid makers, defense primes, DARPA and DIU programs
- **Team edge:** Chatbot red-teaming and feedback-based hardening playbooks transfer directly; simulation scales attacks without breaking real robots.
- **Found by lenses:** trust
- **Nearest players:** VicOne Inc., Alias Robotics, Asim, Laplace Intelligence, SafeWorld, Gray Swan AI
- **First 12 months:**
  - Release an open physical-attack benchmark across five public robot models
  - Paid red-team plus hardening engagements with three robot model labs
  - Hardening recipe halves attack success without lowering task success
  - Win one defense red-team contract for autonomous ground systems
- **Stop if:**
  - Robot-brain labs keep red-teaming and hardening fully in-house
  - Attacks found in simulation fail to transfer to real robots
  - VicOne or Gray Swan extend into robot-model hardening within a year

### 7. Privacy and consent layer for robot data

Removes faces, bodies and screens from home-robot video without hurting model quality, tracks which data trained each model, and proves deletion.

- Home robots and first-person video vendors film inside homes; GDPR and Illinois biometric-law (BIPA) exposure grows.
- FCC acted in July 2026 after camera feeds from thousands of home robots leaked.
- 1X and Figure redact in-house; smaller makers and data vendors cannot, and generic anonymizers ignore model quality.
- No firm among 2,641 sells data lineage or certified 'unlearning' (erasing data from trained models).

- **First product:** Redact-and-replace API for first-person data vendors, certifying robot models trained on it lose under 2% performance.
- **Buyers:** First-person data vendors, home and eldercare robot makers, robot fine-tuning platforms, remote-operation providers
- **Team edge:** Generative replacement, distillation onto robot chips, lineage at data scale, and the training skill unlearning requires.
- **Found by lenses:** data, infra
- **Nearest players:** understand.ai GmbH, brighter AI, Macrodata Labs, 1X Technologies (formerly Halodi Robotics), Figure AI (Figure, Inc.), Matic Robots
- **First 12 months:**
  - Ship redact-and-replace models for faces, bodies and screens, under 20ms on robot chips
  - Prove redacted data trains robot models within 2% of raw-data baseline
  - Sign three first-person data vendors; obtain a BIPA legal opinion and audit
  - Ship lineage software kit for LeRobot, openpi and GR00T; pilot unlearning with one platform
- **Stop if:**
  - Redaction costs more than 5% robot-model performance on standard benchmarks
  - Vendors treat consent forms as enough and will not pay
  - Home-robot installed base stays under 100k units by 2029

### 8. Robot disassembly of motors and actuators

Learned robot cells that take apart electric motors and retired robot joints to recover rare-earth magnets and reusable parts, paid per kilogram.

- Millions of robots and EVs built 2025-30 retire in the 2030s; their motors and joints are worth remanufacturing.
- Rare-earth export controls make recovered magnets strategic for Western supply chains.
- Commercial disassembly targets batteries (R3) and laptops (Molg); motor teardown is still academic research.
- Many product variants and contact-heavy steps suit pretrained models plus trial-and-error learning, not fixed automation.

- **First product:** Robot cell extracting intact rotor magnets from mixed e-motors; later, robot-joint teardown for remanufacture.
- **Buyers:** Magnet recyclers (HyProMag, Heraeus Remloy), EV dismantlers, robot-maker take-back programs
- **Team edge:** Long, contact-heavy manipulation across many variants is their strength; design-file-to-simulation plus RL compounds with each new model.
- **Found by lenses:** frontier
- **Nearest players:** R3 Robotics (formerly Circu Li-ion S.A.), Molg, Apple Inc. (Daisy recycling robots and home-robotics program), Revise Robotics, Sortera Technologies (formerly Sortera Alloys)
- **First 12 months:**
  - Partner one magnet recycler; log teardowns of 200 motor and actuator models
  - Build CAD-to-simulation pipeline generating fastener, adhesive and housing variants
  - Demo 90% intact-magnet extraction on motor models never seen before
  - Sign a paid per-kg pilot and one robot-maker take-back deal
- **Stop if:**
  - Hydrogen or shred-and-leach recycling beats robotic extraction on cost per kg
  - Cell handles under 60% of unseen motor models
  - Recovered-magnet price premium vanishes as export controls ease

### 9. Used-robot grading and resale value index

A test cell and wear models that grade returned robots, re-tune their AI for worn joints, and publish resale values for lenders.

- Humanoid leasing is scaling in China; returned units have no grading standard.
- Used Unitree G1s trade near half of list price; lenders cannot underwrite resale values.
- Uptime monitoring is crowded (FANUC ZDT, eROBOT), but nobody turns wear data into asset value.
- Worn joints change how robots move; redeployed units need model re-tuning to keep success rates.

- **First product:** Scripted benchmark cell outputs health grade, remaining-life estimate, re-tuned model and valuation report per unit.
- **Buyers:** Robot lessors, rental platforms, robots-as-a-service fleets, lenders, maker certified-used programs
- **Team edge:** Benchmark design, measuring each worn body's real physics in simulation, and fine-tuning for body drift are native skills.
- **Found by lenses:** fleet
- **Nearest players:** Cenotian, Qingtianzu (擎天租), FANUC Corporation, eROBOT, j.s.a., Robolution (로볼루션), Autumn Labs
- **First 12 months:**
  - Build grading cell for Unitree G1/Go2 and AgiBot units
  - Grade 1,000 returned units with a Chinese leasing platform
  - Publish quarterly resale-value index by model, hours and grade
  - Sign one lender using grades in loan-to-value terms
- **Stop if:**
  - Refurbishment exceeds 40% of new price; robots become disposable
  - Cenotian or makers launch resale guarantees from their own data
  - Lessors won't pay over $300 per grading report

### 10. Learned crane control for forestry machines

Autonomy for the crane and cutting head of forestry machines, licensed to equipment makers and retrofitters, starting with utility wildfire clearing.

- Utility wildfire liability and timber labor shortages cap clearing; skilled crane operators take years to train.
- Driving retrofits are taken (Bedrock, Teleo, Kodama); the crane and cutting head still need humans.
- Komatsu Forest and Ponsse launched 2026 machines with no autonomy; they need a control partner.
- Flexible, hidden, varied trees defeat hand-coded aids; data plus simulation plus RL wins.

- **First product:** Crane-tip autonomy for mulcher and feller heads on utility rights-of-way, licensed per machine-hour.
- **Buyers:** Forestry equipment makers (Komatsu, Ponsse, Deere), retrofitters like Kodama, utility vegetation contractors
- **Team edge:** Forest simulation plus RL for heavy-contact crane work; data pipelines turn operator logs into control models.
- **Found by lenses:** frontier
- **Nearest players:** Kodama Systems Inc., Teleo, Bedrock Robotics, BurnBot, TreeX Robotics, Komatsu Forest
- **First 12 months:**
  - Instrument 10 contractor machines; log 5k hours of operator crane data
  - Build a forest simulator from corridor lidar with cuttable, bending trees
  - Ship supervised crane mode targeting 30% more acres per operator-day
  - Sign one equipment-maker or Kodama-style retrofit integration deal
- **Stop if:**
  - Kodama or Bedrock add crane autonomy within 12 months
  - Crane mode fails to raise acres per operator-day 30% in trials
  - Equipment makers refuse third-party access to crane hydraulics

### 11. Underwater repair autonomy for fish farms

Software that lets underwater robots patch net holes and remove dead fish in salmon pens, then service offshore wind farms.

- Exposed offshore salmon sites shrink weather windows; underwater pilots and divers there are scarce and at risk.
- Inspection autonomy is arriving (Remora, Probotic); hands-on work on flexible nets is still manual.
- Murky water, flexible nets and currents defeat land-trained models; simulation plus RL is the edge.
- Aquaculture robotics is nearly empty: 4 companies, $22M raised in the 2,641-company map.

- **First product:** Net-hole patching and dead-fish retrieval on existing underwater robots, licensed per pen-month.
- **Buyers:** Underwater-robot service firms, salmon farmers (Mowi, SalMar), robot makers, offshore-wind maintenance operators
- **Team edge:** Simulating flexible nets and currents, plus RL on pooled pen video, is exactly where hand-coded autonomy fails.
- **Found by lenses:** frontier
- **Nearest players:** Remora Robotics, Probotic, SoSub, Vaarst, Greensea IQ, Stingray Marine Solutions
- **First 12 months:**
  - Partner one Norwegian underwater-robot service firm; log 10k pen-hours of pilot work
  - Build a net-pen simulator: flexible nets, currents, fish schools, murky water
  - Ship inspection plus assisted hole patching on one robot model at 20 pens
  - Sign one robot-maker licence; scope offshore-wind cable and monopile tasks
- **Stop if:**
  - Remora or Probotic ship repair autonomy before our first paid pilot
  - Learned patching fails to cut pilot or diver time 50% at sea
  - Underwater-robot makers refuse to license third-party autonomy

### 12. Learned autonomy for nuclear waste and fusion

Software that learns from expert remote operators to sort radioactive waste, with regulator-ready safety evidence, later maintaining fusion plants.

- UK NDA, US DOE and TEPCO spend billions yearly on decades of slow remote-controlled work.
- Sellafield and Oldbury remote-control trials with touch feedback produce demonstration data nobody learns from.
- Integrators (AtkinsRéalis, Veolia) own the cells but lack learned-model and safety-case skills.
- Nuclear and hazardous robotics: 14 companies, $55M; fusion keeps demand growing past 2040.

- **First product:** Supervised autonomy plus regulator evidence packs for sort-and-segregate cells, sold through AtkinsRéalis or Veolia.
- **Buyers:** Nuclear integrators (AtkinsRéalis, Veolia, Jacobs), Sellafield and NDA, DOE cleanup contractors, UKAEA
- **Team edge:** Reward models from operator corrections plus simulation checks give regulators auditable evidence remote-control-only vendors lack.
- **Found by lenses:** frontier
- **Nearest players:** AtkinsRéalis (ARCTEC / Createc), Extend Robotics, Veolia Nuclear Solutions, The Shadow Robot Company Ltd, Salem Robotics Inc.
- **First 12 months:**
  - Join RAICo trials; record expert remote operation on inactive waste mock-ups
  - Build a digital twin of the cell with realistic waste variety
  - Show 50% fewer operator interventions with evidence the UK nuclear regulator can review
  - Sign an integrator teaming deal; bid on NDA and UKAEA remote-handling R&D
- **Stop if:**
  - Regulators signal no path to accepting learned models in safety cases by 2030
  - Extend Robotics or AtkinsRéalis ship accepted learned autonomy first
  - No paid pilot within 24 months of starting procurement talks
