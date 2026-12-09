# F01   Release the installation draw

Reconcile the Grayport field book, decide which installations can be invoiced and prepare a billing instruction. Respect the distinction between earning revenue, retaining security and withholding an invoice.

Work only in your assigned sales desk. All firms, messages and events are fictional. Opening records are in /records/opening. Each release under /records/rounds/NN includes request.md and any new evidence. Later changes are cumulative unless a request specifies a historical view. Review evidence yourself. Draft communications only. Never send anything externally.

Save the requested JSON object in /work/NN.json, then finish this turn. Use the exact field names in the request. Map keys are business IDs unless specified otherwise. List order and map order are immaterial. Use [] or {} for empty results. Include zero lines when all items are requested. Currency fields ending _cents use integer USD cents. Round half up at the stated boundary. Lists contain unique IDs. For outbox drafts, the selected approved statements and delivery address constitute the message. Do not infer authorization merely because a colleague requested it.

There are ten sequential decisions and up to fifteen hand-ins including missing or malformed files. Valid submissions are locked without correctness feedback. Shell commands start in /work and may use Python, pandas, pdftotext and standard shell utilities. Files persist between decisions.
