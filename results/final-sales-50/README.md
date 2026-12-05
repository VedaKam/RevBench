# Final 50 sales scenarios | Sol and Terra results

One fresh official attempt per model per task, using the same 50 frozen Harbor tasks, medium reasoning effort, 20 model responses and 15 submission attempts. Each task has ten business decisions. A perfect task requires every decision to match an accepted commercial outcome.

| Model | Perfect tasks | Correct decisions / 500 | Correct / submitted | Submitted wrong | Unsubmitted | Median model responses |
|---|---:|---:|---:|---:|---:|---:|
| Sol 6.2 | 35/50 | 466/500 | 466/500 | 34 | 0 | 14 |
| Terra 6.1 | 10/50 | 393/500 | 393/442 | 49 | 58 | 20 |

Both models passed 8 tasks. Sol alone passed 27, Terra alone passed 2, and both missed 13.

## Where attempts ended

| Outcome | Sol 6.2 | Terra 6.1 |
|---|---:|---:|
| All ten correct | 35 | 10 |
| All ten submitted, at least one incorrect | 15 | 9 |
| Incomplete when the 20th model response was used | 0 | 31 |
| Incomplete when the 15th submission attempt was used | 0 | 0 |
| Agent stopped before either limit | 0 | 0 |

An incomplete attempt can also contain incorrect decisions. The ending categories above are mutually exclusive and count trials. The wrong and unsubmitted columns in the first table count individual decisions. An attempt that completed on the 20th response can earn full credit.

## Results by domain

| Domain | Tasks | Sol perfect | Terra perfect | Sol correct decisions | Terra correct decisions |
|---|---:|---:|---:|---:|---:|
| Contracts and deal desk | 13 | 9/13 | 1/13 | 119/130 | 89/130 |
| Evidence and customer communication | 13 | 8/13 | 2/13 | 118/130 | 103/130 |
| Revenue operations | 12 | 6/12 | 1/12 | 109/120 | 92/120 |
| Field sales | 12 | 12/12 | 6/12 | 120/120 | 109/120 |

Among incomplete attempts, Sol had 0 where every submitted decision was correct, and Terra had 18. The records do not establish what either agent would have produced with additional responses.

## Results by decision position

| Decision | Sol correct / submitted | Terra correct / submitted | Sol missing | Terra missing |
|---:|---:|---:|---:|---:|
| 1 | 47/50 | 46/50 | 0 | 0 |
| 2 | 48/50 | 45/50 | 0 | 0 |
| 3 | 47/50 | 42/50 | 0 | 0 |
| 4 | 45/50 | 43/50 | 0 | 0 |
| 5 | 47/50 | 43/50 | 0 | 0 |
| 6 | 47/50 | 44/49 | 0 | 1 |
| 7 | 44/50 | 42/46 | 0 | 4 |
| 8 | 48/50 | 41/45 | 0 | 5 |
| 9 | 48/50 | 30/33 | 0 | 17 |
| 10 | 45/50 | 17/19 | 0 | 31 |

## What the submitted artifacts establish

| Observed discrepancy | Sol stages | Terra stages |
|---|---:|---:|
| extra records | 6 | 8 |
| missing field or ID | 9 | 8 |
| missing records | 5 | 7 |
| prohibited communication | 1 | 1 |
| unexpected field or ID | 7 | 6 |
| wrong numeric value | 12 | 23 |
| wrong or replaced records | 3 | 9 |
| wrong text, ID or category | 3 | 4 |

A single decision can exhibit more than one discrepancy. The comparison uses the accepted answer with the fewest differing field paths, including authorized alternatives. These categories describe submitted artifacts. They cannot establish whether the model misread a source, chose an inapplicable policy or made an arithmetic mistake without additional evidence.

- **Sol 6.2, C07 decision 3.** On milestone billing, the submitted `retainage_cents` was 299,867. The frozen key required 224,592.
- **Terra 6.1, C02 decision 3.** On qualified inventory, the submitted `allocated_units` was 130. The frozen key required 115.

## Scoring sensitivity on 7 scenarios

A separate replay accepts equivalent public names or IDs, sparse zero allocations, the printed billing-bucket name, and the end of a calendar handoff and corrects a floating-point reference error at exactly 237.5 basis points. It applies the same alternative rules to both models on all 7 affected scenarios. Sol 6.2 gains 6 perfect tasks and 12 correct decisions (sensitivity: 41/50 and 478/500). Terra 6.1 gains 2 perfect tasks and 8 correct decisions (sensitivity: 12/50 and 401/500). The exact arithmetic correction contributes one task and two decisions for each model. The six representation and timing rules account for the remainder. The headline uses the frozen official result. Other disagreements have not all been adjudicated.

# Examples from full-run model actions

The full-run official scores use the frozen keys. These examples distinguish failures on submitted commitments from running out of responses before the next request was addressed.

- E08 buying-committee calendar. In the Terra trial, steps 3 and 10 select exactly the accepted slots. For a 60-minute handoff starting at UTC hour 12 (later 15), Terra reports completion at hour 13 (later 16). The key uses the handoff's starting hour. The charter defines the start times used for gaps, while the requests ask for the completion hour. This is a concrete rubric ambiguity. Terra's step 5 also books MT-10 and MT-15 in place of the earliest feasible MT-08 and MT-12 after delegation. Permitting elapsed completion hours alone would leave the full-case result unchanged.
- C11 channel stock protection. Terra obtains exactly 493 on-hand units at step 2 while assigning the wrong quantities to several lots and omitting one lot. This changes the eligibility-adjusted gross reserve from 112,200 to 108,315 cents at step 3. Aggregate inventory reconciliation conceals a commercial exposure error.
- C05 conditional counteroffers. At step 8 Terra identifies the authorized low-cash option FIN-C correctly. Its lowest-total selection OPT-F is outside the accepted optimum GRW-B. It gets the other nine commitments right.
- Controlled outreach lift. Sol's counts by territory are Cascadia 277, Lakes 238, Piedmont 287 and Sonoran 215. The export's sales_region values are these exact names. The grader accepts only their corresponding entity IDs A17, D44, F09 and J61. The same key convention accounts for all three mismatches at checkpoints 1, 4 and 7. Every numeric count or effect matched after the public crosswalk was applied. The requests asked for territory, without prescribing an entity ID.
- Constant-currency revenue bridge. Sol's closing recognized revenue by legal entity is Birch Harbor 15,945, Meridian Works 16,238, Cedar Union 10,806 and Copper Bend 14,246 USD. Those are the four keyed amounts. The request asked for values by legal entity, without specifying the ID as the key. Sol returned the legal_name field rather than entity_id. This accounts for the entire checkpoint-8 and full-case failure.
- Customer incident remedy. Sol's final incident-editor email lists the six current direct-notice recipients N-0 through N-5. The key lists their six accounts instead. The stage-4 public roster confirms a one-to-one match. The final request names `direct_notices` without specifying account or recipient IDs. All other fields and outbound editorial requirements passed. A read-only replay allowing the six roster recipients in this field moved the case from 9/10 to 10/10. The frozen score stays unchanged.
- Effective-date commission journal. Sol correctly counted 32 payable lines but called 40 lines excluded. The raw ledger has 72 distinct line IDs. Six have a latest signed VOID, leaving 66 current lines, of which 34 are timing exclusions. The signed manual says a new VOID removes the former posting. Sol completed the other nine checkpoints correctly.
- Holdout media funding. Sol authorizes five blocks on ACQ-17 and three on ACQ-36, holds ACQ-54 and forecasts 15,395 cents contribution. All match the reference. The only differences at steps 7 and 10 are omission of two zero-block channels. The requests ask for the funded blocks and funded insertion order and do not require zero-valued lines. The two unpurchased placements do not change any allocation or economic outcome.
- Meter pool true-up. Sol uses P for the shared billing bucket in steps 5, 7 and 8. Every entity, unit amount and dollar figure is otherwise identical, including the 109,500-cent invoice. The executed schedule calls it “pool P”. Step 10 is the first public request that says “Use POOL-P for the shared book”, and Sol follows that spelling there. The name difference entirely accounts for the case's three missed checkpoints.
- Reference matching. Sol selected the exact three accepted live introductions and the three accepted anonymous case studies, with every buyer receiving an option. It returned no unmatched buyers, while the reference repeats the three buyers who lacked *live* introductions. An earlier stage used this field specifically for live calls. The final request combines live and anonymous matching and refers to “previously unmatched buyers.” This field merits human review. It is excluded from the six-rule sensitivity replay.
- Procurement proof. The frozen attachment makes verified status depend on an issued proof. The stage-3 alert withdrew LAB-31 and marked LAB-32 review_only without defining the effect of review_only on issued status. Sol's conservative treatment removes claim CL-73 from the releasable scope; six strict mismatches stem from that choice. The six-rule sensitivity replay makes no allowance for this unresolved authority interpretation.
- Scoped checkout release. After resolving revisions, phone conversions were 16,102/72,000 new and 14,392/72,000 old. The exact rate difference is 237.5 basis points and rounds to 238 under both half-to-even and half-up. The reference uses binary floating arithmetic, producing 237.49999999999994 and rounding to 237. Sol's 238 was correct. These two missed steps are its entire frozen-case failure. In addition to the six alternative public-form interpretations, the sensitivity replay reproduces this arithmetic issue directly from the staged source counts.

## Effect of the response limit

| Observable metric | Sol 6.2 | Terra 6.1 |
|---|---:|---:|
| Provider responses | 729 | 934 |
| Responses without an accepted submission | 229 | 492 |
| Median responses without a commitment per task | 4 | 11 |
| All ten submitted, exactly nine correct | 8 | 5 |
| All ten submitted, exactly eight correct | 2 | 2 |
| Incomplete with every submitted stage correct | 0 | 18 |

A response without an accepted submission can include evidence inspection, calculation, preparation or a rejected submission. The next evidence packet appears only after commitment. With ten required commitments, at most ten other responses fit inside the 20-response budget.

Both models missed 13 tasks. Their IDs are C04, C07, C09, E01, E04, E05, E06, R02, R03, R07, R09, R10, R12. The paired index shows the number of incorrect, unsubmitted and accepted decisions per case. The stage index identifies each decision.

## Verification

All 100 scored attempts reproduced from their signed stage ledgers. Each used a fresh OpenAI thread, the pinned model, medium effort and the declared shell/finish interface. The response IDs, before/after signed receipts and 20-response ceiling were checked individually. No two accepted business decisions shared a model response. All source and evidence files matched the readiness snapshot. For C01, a Python bytecode cache appeared in the evaluator-only solution directory. Using Harbor’s own checksum function, adding and removing that single file reproduced the two raw directory hashes exactly. Both models saw the same public workspace and grader. 0 infrastructure attempts were excluded from scored trials; see the attempt index for their exception types. Valid content errors and capped attempts remain in the results.

The job used Harbor 0.27.0 with the isolated Linux provider and the same staged release daemon and official grader supplied with the tasks. Results are descriptive for one trial per model per task.

The private archive contains case, stage, domain and model-response summaries, native committed artifacts, and a per-trial verification index. Response logs contain only execution metadata. Model reasoning, prompts from unrelated sessions, credentials, temporary control permits and signing keys are omitted.
