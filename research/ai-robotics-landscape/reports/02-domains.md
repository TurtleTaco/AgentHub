# The 14 application domains

_Plain-language cards. Counts are multi-label: a company can sit in up to 3 domains._

## How the domains group

- **The Shared Stack** (General-purpose / cross-domain): No single worksite; buyers are robot makers and integrators across industries; value comes from reusable bodies, brains, chips and data. _Largest pool (775 firms, $51.5B): sell data, simulation and cross-robot models to robot builders._
- **Production Lines** (Manufacturing, Logistics & warehousing, Science & lab automation, Recycling & environment): Indoor, repeatable lines and cells; enterprise operators buy on payback; robots mostly separated from people, handling varied items at speed. _Best near-term fit: sim-to-real grasping and RL for high-mix manipulation; payback proofs drive sales._
- **Field & Road Machines** (Transport & mobility, Agriculture & forestry, Construction & mining, Energy, utilities & infrastructure): Outdoor, semi-structured roads, fields and sites; asset-heavy fleet owners buy retrofit autonomy; navigation and perception beat dexterity; regulators gate scale. _Edge-case simulation and rare-event data for perception and navigation; safety validation is the product._
- **Robots Among People** (Healthcare, Commercial services & retail, Home & consumer): Unstructured spaces shared with patients, customers and families; hospitals, shops and households buy; safety, trust and price decide. _Long-tail dexterity and human-aware behavior; needs diverse home and ward data, teleop fleets, privacy safeguards._
- **Frontier & Battlefield** (Defense & public safety, Ocean & space): Remote, harsh or contested settings with jammed or no comms; governments, navies and space agencies buy; few people nearby. _Simulation is essential since real data is scarce; RL for autonomy without GPS or links; dual-use scrutiny._

## General-purpose / cross-domain

**Early pilots** · 775 companies · $51.5B private capital

- **What:** Build general robot bodies, shared AI 'brains', chips, parts, data and software that robots in many industries can reuse.
- **Why now:** Foundation models trained on video and teleoperation let one AI control many robots; cheap Chinese hardware lowers costs.
- **Sub-segments:** General-purpose humanoid robots · Cross-robot AI brains · Training data and simulation · Chips, hands and components · Fleet and developer tools
- **Hard problems:**
  - Reliability far below factory standards outside demos and controlled pilots
  - Scarce real-world robot training data; no internet-scale equivalent yet
  - Unproven unit economics: humanoids cost ~$100K with unclear payback
  - Safety certification for mobile robots working beside people
- **Leaders:** NVIDIA, Skild AI, Physical Intelligence, Figure AI, Unitree Robotics, Scale AI
- **Gap:** Services to deploy, maintain and finance general-purpose robots at customer sites; only ~28 firms, $221M raised.

## Manufacturing

**Scaling** · 442 companies · $33.3B private capital

- **What:** Robot arms, humanoids, AI vision and software that weld, assemble, machine, inspect and pack goods in factories.
- **Why now:** Labor shortages and reshoring push automation; AI now handles varied, small-batch work old robots couldn't.
- **Sub-segments:** Automotive and battery plants · Electronics and AI-server assembly · Welding, machining and fabrication · Aerospace and defense production · Food and textile handling
- **Hard problems:**
  - Programming and integration often cost more than the robot itself
  - Handling flexible parts like cables, fabric and food
  - Humanoids still slower and less flexible than human line workers
  - High-mix, low-volume plants can't justify custom automation cells
- **Leaders:** FANUC Corporation, ABB Robotics, Agile Robots SE, Figure AI, Hadrian, Path Robotics
- **Gap:** Food, textile and apparel factories: under 40 firms and ~$220M raised despite huge manual workforces.

## Logistics & warehousing

**Scaling** · 299 companies · $11.2B private capital

- **What:** Robots store, pick, pack, sort and move goods inside warehouses and yards, and load and unload trucks.
- **Why now:** E-commerce volumes, warehouse labor shortages, and AI that grasps unfamiliar items make automation pay back faster.
- **Sub-segments:** Goods-to-person mobile robots · Automated storage and retrieval · AI piece picking and packing · Truck unloading and palletizing · Autonomous forklifts and yard trucks
- **Hard problems:**
  - Reliably picking millions of varied, soft or shiny items at human speed
  - Unloading jumbled trailers of mixed boxes without human help
  - Fitting robots into legacy warehouse software and buildings cheaply
  - Justifying payback for mid-size warehouses with big seasonal peaks
- **Leaders:** Amazon, Symbotic Inc., AutoStore, Geek+, Locus Robotics, Exotec
- **Gap:** Affordable, rentable automation for small and mid-size warehouses, which mostly still run on manual labor.

## Transport & mobility

**Scaling** · 299 companies · $17.6B private capital

- **What:** AI driving systems let cars, robotaxis, trucks, delivery robots, drones, aircraft and ships move people and goods with little human control.
- **Why now:** Driverless robotaxis now carry hundreds of thousands of paid rides weekly; end-to-end AI driving cuts development costs.
- **Sub-segments:** Robotaxis and shuttles · Driver assistance for private cars · Autonomous freight trucking · Last-mile delivery robots and drones · Autonomous aircraft and ships
- **Hard problems:**
  - Proving safety in rare edge cases to regulators and the public
  - Cutting vehicle hardware and remote-support costs to reach profitability
  - Patchwork city, state and national rules slowing expansion across markets
  - Certifying self-flying aircraft and long-range drones with aviation regulators
- **Leaders:** Waymo LLC, Baidu Apollo Go, Pony.ai, Tesla, Inc., Aurora Innovation, Zipline International Inc.
- **Gap:** Robots to clean, charge and inspect growing robotaxi fleets; depot work is still done by hand.

## Agriculture & forestry

**Scaling** · 151 companies · $3.6B private capital

- **What:** Self-driving tractors, weeding and spraying robots, drones, harvest robots and smart collars do field, orchard, greenhouse and livestock work.
- **Why now:** Seasonal labor shortages, herbicide resistance and cheaper vision AI; Deere and others now sell retrofit autonomy kits.
- **Sub-segments:** Autonomous tractors and field machines · Precision weeding and spraying · Orchard, vineyard and berry robots · Greenhouse and indoor farm automation · Livestock and dairy automation
- **Hard problems:**
  - Robotic picking of delicate fruit remains too slow and costly
  - Short seasons leave expensive machines idle most of the year
  - Thin farm margins and dealer-led buying slow new-vendor adoption
  - Reliable perception in dust, mud, glare and varied crop conditions
- **Leaders:** Deere & Company, DJI Agriculture, CNH Industrial N.V., Carbon Robotics, Halter, XAG Co., Ltd.
- **Gap:** Forestry and aquaculture: labor-heavy, dangerous work with only a handful of funded robotics startups.

## Construction & mining

**Scaling** · 139 companies · $11.7B private capital

- **What:** Robots and autonomy kits dig, haul, drill, survey, lay bricks, print buildings and install solar panels on job sites and mines.
- **Why now:** Worker shortages, critical-minerals demand, the AI data-center and solar build-out, and retrofit autonomy kits.
- **Sub-segments:** Autonomous earthmoving equipment · Mine haulage and drilling autonomy · Layout, survey and site capture · Solar and data-center build robots · 3D printing and robotic prefab
- **Hard problems:**
  - Every construction site differs and changes daily, unlike fixed mine routes
  - Safety rules and liability for driverless machines near workers
  - Fragmented contractors buy per project, slowing fleet-wide technology adoption
  - Dexterous finishing trades like drywall, electrical and plumbing remain manual
- **Leaders:** Caterpillar Inc., Komatsu Ltd., Sandvik AB, Epiroc AB, Bedrock Robotics, ICON
- **Gap:** Interior finishing trades: huge labor need, yet just 15 startups sharing $115M of funding.

## Energy, utilities & infrastructure

**Scaling** · 147 companies · $2.2B private capital

- **What:** Drones and legged or crawling robots inspect, clean and increasingly repair power plants, grids, wind and solar farms, pipes and data centers.
- **Why now:** AI data-center demand strains grids, utilities plan record upgrades, and experienced field technicians are retiring.
- **Sub-segments:** Oil, gas & process plants · Power grid & utilities · Wind & solar upkeep · Data center operations · Water, rail & bridges
- **Hard problems:**
  - Moving from inspection-only to robots that actually repair and maintain
  - Safety certification for explosive, high-voltage and nuclear environments
  - Long-range drone flights still limited by beyond-line-of-sight rules
  - Fitting robot data into utilities' slow, conservative asset-management workflows
- **Leaders:** Gecko Robotics, ANYbotics, Percepto, Boston Dynamics, Aerones, Watney
- **Gap:** Water, sewer, rail and bridge upkeep: aging public assets with under twenty robotics players and almost no venture funding.

## Healthcare

**Mature** · 305 companies · $5.8B private capital

- **What:** Robots help surgeons operate more precisely, restore movement through exoskeletons and bionic limbs, deliver hospital supplies and keep seniors company.
- **Why now:** Medtronic and J&J now challenge Intuitive in the U.S., while nurse shortages and aging populations push automation.
- **Sub-segments:** General & orthopedic surgery · Catheter & micro-surgery · Rehab, prosthetics & exoskeletons · Hospital logistics & pharmacy · Eldercare companions
- **Hard problems:**
  - High system prices and long payback for smaller hospitals
  - Proving better patient outcomes, not just precision, to win reimbursement
  - Regulatory path for autonomous, not just surgeon-controlled, procedures
  - Hospital robots navigating crowded wards and connecting to clinical IT
- **Leaders:** Intuitive Surgical, Inc., Stryker Corporation, Medtronic plc, Shanghai MicroPort MedBot, Ottobock SE & Co. KGaA, Cornerstone Robotics
- **Gap:** Hands-on care robots that lift, bathe or toilet patients; eldercare startups mostly build companions instead.

## Science & lab automation

**Early pilots** · 60 companies · $2.6B private capital

- **What:** Robots and AI plan and run lab experiments around the clock to discover drugs and materials, and automate cell-therapy manufacturing.
- **Why now:** AI models now propose experiments faster than humans can test them; robotic labs supply the missing real-world data.
- **Sub-segments:** Drug discovery biology labs · Chemistry & materials discovery · Cell therapy biomanufacturing · Cloud labs & orchestration software
- **Hard problems:**
  - Lab instruments from different vendors rarely work together smoothly
  - Unproven whether AI-run labs make discoveries customers will pay for
  - Delicate, varied bench tasks still need skilled human hands
  - Strict drug-manufacturing rules make approving new automation slow and costly
- **Leaders:** Lila Sciences, Periodic Labs, Insilico Medicine, Cellares, Automata, Tecan Group AG
- **Gap:** Affordable plug-in autonomy for ordinary academic and small-biotech labs; most money funds giant purpose-built AI science factories.

## Home & consumer

**Scaling** · 158 companies · $3.1B private capital

- **What:** Robots vacuum floors, mow lawns, clean pools, keep people company, teach kids, and increasingly attempt general chores like laundry and tidying.
- **Why now:** Robot foundation models and cheap Chinese hardware make chore robots plausible; home humanoids now take preorders.
- **Sub-segments:** Floor & window cleaning · Lawn, yard & pool · Home humanoids & chore robots · Companions & robot pets · Education & toy robots
- **Hard problems:**
  - Folding laundry and tidying clutter remain unreliable in messy, varied homes
  - Chore robots cost about $20,000; mass market needs a fraction
  - Cameras and remote human operators inside homes raise privacy concerns
  - Safety around children, pets and frail elderly people is unproven
- **Leaders:** Dreame Technology, Roborock, Ecovacs Robotics, Positec Technology, 1X Technologies, Sunday
- **Gap:** Affordable single-task robots for laundry, dishes and decluttering, priced between premium vacuums and $20,000 humanoids.

## Commercial services & retail

**Scaling** · 259 companies · $13.5B private capital

- **What:** Robots cook, serve, clean floors, restock shelves, patrol buildings and mow grounds for restaurants, hotels, stores and property managers.
- **Why now:** Rising wages and staff shortages, cheap Chinese hardware, and AI models that handle messy real-world tasks.
- **Sub-segments:** Restaurant kitchen automation · Serving & delivery robots · Commercial floor cleaning · Security patrol robots · Retail shelf restocking
- **Hard problems:**
  - Robots still struggle with varied, delicate hands-on tasks like cooking and restocking
  - Thin restaurant and retail margins make payback periods hard to justify
  - Working safely around crowds, children and cluttered public spaces
  - Every site differs, so installation, upkeep and staff retraining stay costly
- **Leaders:** Pudu Robotics, KEENON Robotics, Brain Corp, Miso Robotics, Galbot, Telexistence Inc.
- **Gap:** One robot handling many store jobs (cleaning, restocking, delivery) instead of a separate machine for each.

## Defense & public safety

**Scaling** · 312 companies · $20.6B private capital

- **What:** Drones, robot boats and ground vehicles that scout, strike, intercept enemy drones and support police, fire and rescue crews.
- **Why now:** Ukraine proved cheap drones decisive; NATO rearmament and Pentagon mass-drone buying are funding startups fast.
- **Sub-segments:** Strike drones & loitering munitions · Reconnaissance drones · Counter-drone defense · Naval surface & undersea drones · Police & emergency drones
- **Hard problems:**
  - Operating when GPS and radio links are jammed
  - Mass-producing cheap drones fast enough while unit costs keep falling
  - Keeping humans accountable for lethal decisions made by autonomous systems
  - Turning quick pilot orders into stable multi-year production contracts
- **Leaders:** Anduril Industries, Shield, Helsing SE, Saronic Technologies, Skydio, Inc., AeroVironment, Inc.
- **Gap:** Demining and explosive clearance: only five companies and almost no funding despite huge post-war demand.

## Ocean & space

**Early pilots** · 107 companies · $2.7B private capital

- **What:** Uncrewed boats and subsea drones map oceans and inspect assets; robotic spacecraft service satellites in orbit and explore the Moon.
- **Why now:** Defense budgets, cheap launch and NASA lunar contracts now pay for autonomy replacing costly crewed ships and missions.
- **Sub-segments:** Ocean survey & data · Subsea inspection & repair · Hull cleaning & upkeep · On-orbit servicing & transport · Lunar & planetary surface
- **Hard problems:**
  - Underwater communication and navigation without GPS or radio remain severely limited.
  - Docking with satellites never designed to be grabbed or refueled.
  - Few paying commercial buyers beyond governments, navies and oil-and-gas operators.
  - Surviving months unattended: biofouling, corrosion, radiation, lunar dust and night.
- **Leaders:** Saildrone, Inc., True Anomaly, Astroscale Holdings Inc., Starfish Space, Ocean Infinity, Intuitive Machines
- **Gap:** Robots that repair rather than inspect: subsea intervention, hull upkeep and orbital labor draw under 5% of domain funding.

## Recycling & environment

**Scaling** · 44 companies · $564M private capital

- **What:** AI cameras and robots sort recyclables, dismantle batteries and electronics, collect litter, replant degraded land and hunt pests.
- **Why now:** Packaging producer-pay laws, recycled-content mandates, sorter labor shortages and EV battery retirements make automated sorting pay.
- **Sub-segments:** Recycling & waste sorting · Battery & e-waste disassembly · Litter & waterway cleanup · Carbon removal & land restoration · Chemical-free pest control
- **Hard problems:**
  - Grasping messy, dirty, deformed items reliably at high conveyor speeds.
  - Thin margins: commodity prices for recovered materials swing wildly.
  - Every battery pack and laptop model comes apart differently.
  - Small cleanup and remediation markets lack clear paying buyers.
- **Leaders:** AMP, TOMRA Systems ASA, Sortera Technologies, Greyparrot, Bulk Handling Systems, R3 Robotics
- **Gap:** Automated disassembly of EV batteries and electronics is nascent: seven companies, about $70M, against a fast-growing end-of-life wave.
