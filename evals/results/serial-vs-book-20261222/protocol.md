# Matching protocol, fixed before any letter exists
1. Findings come from each run's findings ledger (structural findings only; severity kept aside).
2. A Fable 5.2 agent that has not seen the changes rewrites every finding as a plot-free craft statement plus where in the book it applies. Another check removes names.
3. The changes' `abstract` text is used for the controlled test. Findings and changes from all three books are pooled, given random ids, and scored without book labels: 2 = a revision of this kind would directly answer the finding; 1 = it would partly answer it; 0 = no.
4. Hit rate = share of changes with at least one finding scoring 2. True pairing uses each book's findings with its own changes; the control uses the other two books' findings, corrected for how many findings each book has by sampling equal numbers.
5. Second, a concrete match on the true pairs, using the full finding and the concrete change. Same scale, with the quote that supports it.
6. A Must-Fix finding with no concrete match of 1 or 2 is 'left alone by the author'. It is not called a false alarm.
