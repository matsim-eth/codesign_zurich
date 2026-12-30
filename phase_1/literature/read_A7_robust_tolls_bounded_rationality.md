# A7. Robust tolls when travellers accept near-best routes

Status: done (30 Dec 2026). Read: one work in full, all 14 pages. Web searches: 1, for the data of one lead. The main
session checked the statements that the study uses: section *Checks by the main session (30 Dec 2026)*.

Work: Lou, Yin, Lawphongpanich 2010, Transportation Research Part B 44, 15–28.

How to read this record:

- A statement without a mark is the paper's, with its printed page. *My reading* marks an interpretation, *my
  derivation* a short proof, *my check* a computation.
- The symbols of the study (X_M, X_O, Π, F, G, BR_ε, O_ε, P_ε, P_{ε,δ}, ⊏) are those of `phase_1/scoping.tex`,
  section *Target*. The paper writes ε̄ for its tolerance. This record writes b, so that ε is always the study's.

## Question

- Does this work have several leader objectives, near-best answers and a comparison of worst outcomes together?
- What does it say about the size of the tolerance, the best policy, and the distance between best and worst case?

## Bibliographic data and evidence basis

- **Reference.** Y. Lou, Y. Yin, S. Lawphongpanich, *Robust congestion pricing under boundedly rational user
  equilibrium*, Transportation Research Part B: Methodological 44, 15–28, 2010, doi:10.1016/j.trb.2009.06.004.
- **Evidence basis.** Read in full from the publisher's PDF, all 14 pages, references included (30 Dec 2026). Every page
  was read as an image, and the formulas and tables used here on enlarged images. The PDF is kept outside git.

## Terms

- **Link** l: a road section with flow v_l and travel time t_l(v_l). **Path** r: a route without a cycle, with flow
  f_r and cost c_r.
- **OD pair** w: the trips from one origin to one destination, with fixed demand q_w and set of paths P_w.
- **Exact equilibrium** (paper: PRUE, perfectly rational user equilibrium): every used path is a cheapest one.
- **Near-rational equilibrium** (paper: BRUE, boundedly rational user equilibrium): every used path costs at most
  the cheapest one plus b.
- **System travel time** T(v) = Σ_l t_l(v_l) v_l: the time of all travellers together. **System optimum (SO)**: the
  flow with the least T.
- **Best case and worst case** of a toll: the least and the largest T over its near-rational equilibria.
- **MC toll** (marginal-cost toll): t′_l(v_l) v_l at the SO flow. With it, the SO is an exact equilibrium.

## Setting

| Item | In the paper | Location |
|---|---|---|
| Who decides first | a planner: a toll 0 ≤ τ_l ≤ τ_max on each link; the objective is T, without the tolls | p. 23 |
| Who reacts | the travellers: each one chooses a path; the demand is fixed | p. 16; Eq. 9, p. 17 |
| Cost of a path | its travel time plus its tolls, in one unit | p. 16; Eq. 15, p. 23 |
| Travel time of a link | continuous and increasing in v_l; t_l > 0 for v_l > 0 | p. 17 |
| Time and chance | static, no random quantity; the flow of one day is one element of the set of equilibria | p. 16 |

## Statements

### The tolerance b

1. **Definition by paths** (Definitions 2.1 and 2.2, p. 16; Eqs. 1–5, p. 17). A path flow f ≥ 0 with
   Σ_{r∈P_w} f_r = q_w ∀w is a near-rational equilibrium if

       ∀w ∀r ∈ P_w :   f_r > 0  ⟹  c_r(f) ≤ min_{s∈P_w} c_s(f) + b_w.

2. **Definition by links** (Eqs. 6–11, p. 17), stricter. Let x^w be the link flows of w. Eqs. 6–11 hold if and only
   if, ∀w, the links with x^w > 0 have no cycle, and every path of P_w on these links, used or not, costs at most
   min_{s∈P_w} c_s + b_w. The paper gives one direction (Lemma 2.1, p. 17; Eqs. 13–14, p. 18; p. 19). The other is my
   derivation: take π = the least cost from the origin, and μ = π minus the largest cost on the links with x^w > 0.
   All network results of the paper use this definition, which needs no list of paths (p. 20).
3. **Absolute, one number per OD pair** (p. 16): b_w bounds a difference of costs, in the unit of the travel time.
4. **The same for every toll**: Eq. 8 holds b_w, and the toll problem keeps Eq. 8 for all τ (p. 23).
5. **Its size in the tests**: b_w = αu_w, with u_w the travel time of w in the exact equilibrium without toll, and
   0 ≤ α ≤ 0.20 (p. 20). In the Sioux Falls network, the OD pairs with one origin share the largest value (p. 21).
6. **How to choose it** (p. 27): a stated preference survey, in which people choose between described options, can
   estimate α. The estimate can be wrong, so the paper tests one toll at other values of α. It recommends no value.
7. **Evidence**: for the behaviour, works of psychology, economics and transport (p. 15). For the size of b, none.

### The set of near-rational equilibria

| Property | Status in the paper | Location |
|---|---|---|
| Not empty | yes: it contains the exact equilibrium (existence taken as known); equality for b = 0 | pp. 17, 19 |
| Convex | no: with demand 6 and b = 15, two flows have an excess of 13 and 14, their mean 24 | Table 2.2, pp. 19–20 |
| By links ⟹ by paths | proved | Theorem 2.1, p. 18 |
| By paths ⟹ by links | false: an example with demand 3 and b = 4 | Table 2.1, pp. 18–19 |
| Closed and bounded | not mentioned; true (derivation 1) | – |

### Best case, worst case and robust toll

- **Best and worst case** (p. 20): min and max of T under Eqs. 6–11. These problems are non-convex, and the usual
  regularity condition of optimisation fails at every feasible point. A local solver ran from many starting points.
- **No guarantee**: the authors warn that their algorithms "do not guarantee local or global optimality" (p. 22).
  *My reading*: a printed worst case is a lower bound of the true one, and a printed best case an upper bound.
- **The robust toll**, RTP-1 (Eqs. 15–17, p. 23):

      min_{0 ≤ τ ≤ τ_max} ψ(τ),    ψ(τ) = max{T(v) : v is a near-rational equilibrium (by links) under τ}.

- **RTP-2** (p. 24): the same ψ, but only tolls under which the SO is an exact equilibrium. So its best case is the SO.
- **Existence**: the paper writes min and max, and does not say whether they are attained.
- **Method** (§3.2, pp. 24–25). A penalty replaces Eq. 15. Then a list of flows grows: find the best toll for the
  list, find the worst flow for this toll, add it, and stop when the list already covers it. If both problems are
  solved globally, a stop gives an optimum of the problem with the penalty. The authors call the method a heuristic.
- **Cost**: no run time is given. Each step used ten starting points for the toll, four for the worst flow (p. 25).

### Numbers of the paper

Nine-node network: 18 links, 4 OD pairs, total demand 100 (p. 20). α = 0.20; T of the SO is 2254 (Table 3.2, p. 25).

| Toll | Best case | Worst case | Worst over best case | *My check*: the worst case is at least |
|---|---|---|---|---|
| none | 2309 | 2793 | +21.0 % | 2793 |
| MC toll | 2254 | 2735 | +21.3 % | 2783 |
| RT1, found for RTP-1 | 2306 | 2509 | +8.8 % | **2779** |
| RT2, found for RTP-2 | 2254 | 2662 | +18.1 % | 2817 |

- The paper states a gain in the worst case of 10.2 % for RT1 and of 4.7 % for RT2 (p. 26). My check does not confirm
  it: against the printed 2793, RT1 gains at most 0.5 % and RT2 nothing.
- Without toll, the worst case is 9.2 % above the best one at α = 0.10. In Sioux Falls, it is at most 6.7 % (p. 21).
- RT1 against the MC toll: a better worst case for α ≥ 0.08, a worse one for smaller α (p. 27; Fig. 3.4, p. 26).
- The price of RT1: in the exact equilibrium (α = 0), T is 2375, against 2254 with the MC toll (my check; Fig. 3.4).

### Earlier works that the paper names

- *Near-best answers*: in transport, Mahmassani and Chang 1987 first; Szeto and Lo 2006 use a tolerance in a dynamic
  model (p. 15). In game theory, Chen, Friedman and Thisse 1997 (p. 16).
- *Worst case*: robust optimisation, Ben-Tal and Nemirovski 2002 (p. 23). *Robust tolls*: none; for a robust design of
  road networks, Yin and Lawphongpanich 2007 (p. 25).
- *Pessimistic rule*: none. The words *pessimistic* and *bilevel* do not occur (search in the text layer).

### My checks

1. **Three parallel links** (Fig. 3.2, p. 23): t₁ = 2v₁, t₂ = 5, t₃ = v₃ + 2, demand 2, b = 3. The MC toll raises the
   worst case from 8 to 10, as printed. The best case is 5 in both cases. No toll has a worst case below 8: under every
   toll, one of the flows (2, 0, 0), (0, 2, 0), (0, 0, 2) is a near-rational equilibrium, and their T is 8, 10, 8. So
   τ = 0 is a best toll. For b = 0 the order is the opposite: T = 5 with the MC toll, 5.33 without toll.
2. **Bridge network** (Tables 2.1 and 2.2, pp. 19–20): I calculated all entries again. They are right.
3. **Nine-node network** (Table 3.2, p. 25).
   - *Data.* The paper does not print them. I used t = T₀(1 + 0.15(v/C)⁴) with the usual values of this network, from
     memory. Their source, Hearn and Ramana 1998, is not read. (T₀, C), in the order of Table 2.3: (5, 12), (6, 18),
     (3, 35), (9, 35), (9, 20), (2, 11), (8, 26), (4, 11), (6, 33), (7, 32), (3, 25), (6, 24), (2, 19), (8, 39),
     (6, 43), (4, 36), (4, 26), (8, 30).
   - *Test of the data.* They give back the 18 MC tolls to 0.005, the flows of Table 2.3 for the SO, the exact
     equilibrium and the worst case to 0.05, and the value 2793. The links 5–6, 6–5, 7–8 and 8–7 carry no flow in the
     tables, so their data are not confirmed. The flows of this check do not use them.
   - *Method.* 247 or more local searches per toll, from random starting points. A separate script tested each flow
     against Eqs. 7–11 and 15. One flow with a larger T than the printed worst case is enough to disprove it.
   - *RT1, to repeat by hand.* 1 traveller on the path 1-5-9-7-3 and 9 on 1-6-8-3; 20 on 1-6-8-4; 25 on 2-5-7-3 and 5
     on 2-5-9-7-3; 24 on 2-5-9-8-4 and 16 on 2-6-8-4. With u = (24.92, 23.79, 24.27, 25.07), every path on the used
     links is within b_w. T = 2754, against 2509. This holds even if the times of the four other links are 28 % smaller.
   - *Best case.* Under RT1 the SO flow is a near-rational equilibrium: 2254, not 2306. Without toll: at most 2301.
   - *All links.* If the four other links may carry flow, with their usual data, the search finds 2931 without toll and
     3000 with RT1. So the printed 2793 is reached, but it need not be the largest T.

### My derivations

1. **Best and worst case are attained.** Let t be continuous. In both definitions, the set of near-rational equilibria
   is bounded. It is closed: a path or a link with flow in the limit has flow near the limit, and the inequality
   c_r ≤ min_s c_s + b_w passes to the limit. With τ → τ₀, the same argument gives lim sup ψ(τ) ≤ ψ(τ₀). A minimum of
   ψ would need the opposite inequality.
2. **A best toll need not exist.** Let a, m, d be nodes. Links: a–d with t = v, a–m with t = 1, and two links m–d with
   t = 1 and t = 4. Demand: 1 from a to d, 1 from m to d; b = 2 for both. Only the link m–d with t = 1 has a toll,
   s ∈ [0, 2]. Then

       ψ(s) = 2 + (1 − s)² for s < 1,    ψ(s) = 5 for s ≥ 1,    inf ψ = 2, not attained.

   At s = 1, the slow link comes within the tolerance of the travellers from m. A toll within δ of inf ψ always exists.
   Some times are constant, as t₂ in check 1; I have no example with strictly increasing times.
3. **RTP-1 is the target for one objective.** Let b_w > 0 ∀w, k = 1, h = 0, ε = 1, F = T and

       Π(τ, f) = − max_w (max_{r∈P_w: f_r>0} c_r(f, τ) − min_{s∈P_w} c_s(f, τ)) / b_w.

   The exact equilibrium gives max Π(τ, ·) = 0. So BR_1(τ) is the set of near-rational equilibria by paths, and P_1
   is the set of the best tolls for this definition. One assumption of the target fails: Π(τ, ·) is only upper
   semicontinuous. BR_1(τ) stays compact (derivation 1).

## What it has and lacks against the target

| Part of the target | In the paper | Location |
|---|---|---|
| A leader first, then the reaction | yes | RTP-1, p. 23 |
| One operator with a profit Π | no: many travellers, each with their own cost | p. 16 |
| BR_ε: answers within ε of the best one | yes, for each traveller: within b_w of the cheapest path | Def. 2.2, p. 16 |
| ε absolute and the same for all policies | yes, one number per OD pair | p. 16; Eq. 8, p. 17 |
| Worst outcome over all these answers | yes | Eq. 17, p. 23 |
| Several objectives, a front O_ε of worst outcomes | no: one number ψ(τ) | p. 23 |
| G at every near-best answer | no: only bounds on the tolls | Eq. 16, p. 23 |
| Policies compared as sets | no; one remark compares two tolls by best and worst case together | p. 26 |
| Tolerance δ between policies; a front of policies | no: one toll | p. 23 |
| Noise, expensive runs, Bayesian search | no: known functions, a local solver, tolls for nine nodes only | pp. 17, 25 |

## What it means for the study

- **For one objective without constraints, the rule is published in transport**: RTP-1 has the form of the target
  (derivation 3). Its Π comes from the costs of many travellers, not from the profit of a firm.
- **Size of ε.** b_w is a share α of a value without policy, fixed before the search and the same for all tolls. Record
  L5, *Answer*, (b), proposes this form: ε = max{2η, ρΠ_ref}. The paper supports the form, not a number.
- **Two values of ε.** The order of two policies can change with the tolerance: the MC toll is best for b = 0, and worse
  than no toll for b = 3 (check 1). So report the front for two values of ε, and O_ε of each policy of a front at both
  values. Our models give this without new runs. Always include the policy that changes nothing.
- **δ.** The paper has no such tolerance, and does not say that a best toll can be missing (derivation 2).
- **A missed worst answer makes a policy look better than it is.** The outer search takes the toll with the least
  computed worst case. So it favours tolls whose worst flow the inner search misses: for RT1, 2509 instead of 2779.
  - Our search has the same risk. It takes the ε-best responses from a finite list: 512 evenly spread strategies and
    the evaluated ones (`phase_1/pipeline/src/zrt/search/players.py`, lines 123–142, commit `150cd083c`).
  - *Proposal*: before the last runs (the reserve), compute O_ε of the policies of the front again, with a longer list
    of other strategies. If the largest F_i of a policy grows by δ_i or more for some i, use this list for all policies.

## Do not cite as printed

1. **Table 3.2, p. 25**: the worst cases with tolls (2735, 2509, 2662) and the best cases 2306 and 2309 (check 3). So
   these results are not confirmed: the gains of 10.2 % and 4.7 % (p. 26), and for RT1 the smaller distance between best
   and worst case and the limit α ≥ 0.08 (p. 27).
2. **p. 24**: strictly increasing link times do not make the SO unique. Two equal parallel links with t = 2 − e^{−10v}
   and demand 1 have two optima (my check). It is enough that each v t(v) is strictly convex.
3. **p. 19**: the set by links is not convex. This is true, but Table 2.2 does not show it: one of its flows has a
   cycle. An example (my check): (1/3, 0, 5/3) and (1, 1, 0) in check 1 with τ = 0. Their mean is not in the set.
4. **Theorem 2.1, p. 18** holds for the path flows that give the flows x^w of Eqs. 6–11. It can fail for other path
   flows with the same total v (my derivation). Example: two OD pairs, both with b = 2, share two parallel links with
   times 1 and 3. The first pair has an excess of 2 on its other links and takes the fast link; the second one takes the
   slow link. If they exchange the two links, v stays the same, and the first pair has an excess of 4.
5. **Slips.** The axis of Fig. 3.3 shows 0.50 and 0.51 for 0.05 and 0.15 (p. 26). Robust tolls are said to beat the MC
   toll from α = 0.05 on (p. 26), but at 0.05 the two are the same (p. 25). The starting points belong to Steps 1 and
   2, not 2 and 3 (p. 25). The entry Lopez and Still 2007 has the volume and the pages of Still 1999 (p. 28).

## Checks by the main session (30 Dec 2026)

- The paper, checked in the PDF: the definitions (p. 16); Theorem 2.1 and its proof (p. 18); Tables 2.1 and 2.2 (pp.
  19–20); the size of the tolerance (p. 20); Table 2.3 (p. 21); the warning on optimality (p. 22); the three links and
  RTP-1 (p. 23); RTP-2 and the method (p. 24); Table 3.2 and the starting points (p. 25); the gains (p. 26); the
  survey and the comparison with the MC toll (p. 27). Correct as recorded.
- Check 1 and derivations 1 to 3, repeated by hand. Correct.
- Check 3, repeated with separate code. The exact equilibrium has T = 2456 without toll, 2254 with the MC toll and
  2375 with RT1. Every flow behind the table *Numbers of the paper* and behind the values 2254, 2301, 2931 and 3000 of
  check 3 is a near-rational equilibrium by links, with the T of the record. The code takes the link data of check 3
  as given.
- The lesson on a missed worst answer, measured on five finished searches of the test game (sample size 0.1; 231
  policies, of which 92 feasible), with their own models and without a new run. The list of about 650 strategies was
  extended to about 17,000. For 150 of the 231 policies, and for 65 of the 92 feasible ones, the largest value of some
  objective F_i over the estimated ε-best responses grows by δ_i or more. It can also fall, because the longer list
  has strategies with a better estimated profit, up to 72 CHF more, against ε = 25 CHF. The estimates do not come
  closer to the true answer: the error of the models is larger than this change (median distance to the true value, 2
  to 13 δ_i with both lists).
- The same measurement on five searches with little noise (sample size 1; 213 policies, of which 96 feasible): 153 of
  the 213 policies, and 67 of the 96 feasible ones. So the noise of the runs is not the cause. An older version of the
  code made these five searches. Their models were fitted again, so only the comparison of the two lists counts.

## Leads not read

- **Mahmassani, Chang 1987**, *On boundedly rational user equilibrium in transportation systems*, Transportation
  Science 21(2), 89–99, doi:10.1287/trsc.21.2.89. The oldest work on the subject that the paper names (pp. 15–16).
- **Eikenbroek, Still, van Berkum, Kern 2018**, a lead of record A6 with an open copy. By its search result there, it
  asks when a best toll exists. Derivation 2 shows why this matters.

## Answer for the main agent

1. **The claim stands.** The paper has near-best answers and the worst outcome over them. It has one objective, no
   constraint on the outcome, no set order, no noise and no Bayesian search.
2. **It is the nearest earlier version in transport among the works read** (derivation 3). Cite RTP-1 (p. 23) where we
   say that the rule is published for one objective.
3. **Size of ε**: the paper takes a share α ≤ 0.20 of a value without policy, the same for all tolls (pp. 20, 23). It
   advises a survey and a test at other values (p. 27). There is no number to take over.
4. **δ is needed** also with one objective: a best toll need not exist (derivation 2). The paper has no such tolerance.
5. **Reports**: the front for two values of ε (check 1); best and worst F_i and G_j over BR_ε, as in the paper (p. 19).
6. **Do not cite the gains of its robust tolls.** For RT1 the paper prints a worst case of 2509. A flow that can be
   repeated by hand has T = 2754, and the search finds 2779 (check 3).
7. **Lesson for our search**: compute the worst outcomes of the final policies again, with a longer list of strategies.
8. **Open point**: the link data of check 3 come from memory. They agree with the paper's tables on the 14 links in use.
