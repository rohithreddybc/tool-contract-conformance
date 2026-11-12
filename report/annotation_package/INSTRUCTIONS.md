# Annotation instructions

Thank you for doing this. It is the only independent check on one step of our analysis, and
it cannot be produced by the person who wrote that step.

## What we are asking

Below are 40 evaluator functions, taken verbatim from two benchmarks. Each one decides
whether a task passed or failed.

For each function, list **the state fields whose value could change that function's verdict.**

That is the whole task. A field belongs on the list if changing it could flip the function's
answer; it does not belong if the function merely mentions it, or reads it for some purpose
that cannot affect the outcome.

## Three rules that matter

1. **Work from the function source alone.** Everything you need is in the file beside each
   function.
2. **Please do not read `analysis/score_at_risk.py`.** That is the code this annotation
   checks. If you read it first, the comparison measures agreement with it rather than an
   independent reading, and the result becomes worthless.
3. **Please do not read `FINDINGS-VERIFIED.md` or the findings table.** Knowing which fields
   our defects touch would point you at the answer we are hoping for, which is exactly what
   this is meant to rule out.

## How to record your answer

Edit `annotations.json`. Each entry has an empty `fields` list; put the field names in it.
Field names as they appear in the source (`data_refueling_gb`, `available_seats`,
`recurring`). If a function's verdict depends on no state at all -- for example it reads only
the transcript -- leave the list empty and write why in `note`.

If a function is ambiguous, say so in `note` rather than guessing. "This is ambiguous" is a
real finding about our instrument and we would rather have it than a clean number.

## What happens to it

We compare your list against the extractor's, function by function, and report every
disagreement in the paper -- both the fields it missed and the fields it collected that you
did not. We do not compute an agreement coefficient. Disagreements are reported, not
repaired: we will not tune the extractor to match you after the fact.

Roughly 40 functions. We estimate about three hours.
