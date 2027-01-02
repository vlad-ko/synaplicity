# R12 · Who can put an answer in dispute?

January 1, 2027. Exploratory replay on [#84](https://github.com/vlad-ko/synaplicity/pull/84) at 80a7e1a21450702243bdcaf5ac015237e8dcf058. Six hand-built examples. Expectations were added after inspecting output. This is a regression probe, not a frozen benchmark or a reproduction of #84's large runs.

Run `PYTHONPATH=/path/to/pr84/research/sofar python3 probe.py` with python-sat installed. The external modules are unchanged. Results below count four questions in one synthetic scenario. An audit service is late, then sends one rule and declares completion. The first two rows send identical rules with different declared read sets.

| Declaration | Provisional before | Changed after |
|---|---|---|
| Broad read set with veto | all four | old |
| Only old and new with veto | old | old |
| Eligibility and old with veto | renewal, invoice, old | renewal, invoice, old |
| Same clash despite no veto | none | renewal, invoice, old |
| Declared day quantity, no veto | renewal, invoice | renewal, invoice |
| Undeclared day quantity, no veto | none | renewal, invoice |

Changed here means a must became dependent on who is right. The evidence for delivery survives. A settled grade can describe a stable dispute. It need not mean yes.

The two out-of-contract rows deliberately violate the premise of the original tests. Reader uses declarations to anticipate late information and accepts incoming events without checking the declared envelope. A host needs to enforce that envelope or revoke prior guarantees. Conflicting numeric bounds can put an answer into dispute without an explicit clash. This is why a veto flag alone is insufficient.

Recommendation to test: authorize specific constraints by issuer, relation, subject and revision. Keep reads separate from what a service may challenge. Retain out-of-scope reports for review and flag affected guarantees rather than silently absorbing or discarding them. Re-evaluate dependent answers, preserve unrelated ones. These controls are proposals. The test changed declared reads, without implementing independent veto scopes. A narrower read set is valid only if the actual service can honor it.
