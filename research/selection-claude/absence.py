"""The predicted failure, made small. 'Healthy unless an alert is active.' Here a missing record counts as evidence. python3 absence.py"""
alerts=[dict(known=10)]                                     # one alert, learned on day 10
healthy=lambda day:not any(a['known']<=day for a in alerts) # the exact answer on a given day
ever=not alerts                                             # the summary from E1: pretend every record is visible at once
print('summary says healthy can ever be true:',ever); print('exact answer on day 5:',healthy(5)); assert healthy(5) and not ever # the summary would have thrown the right answer away
could=True; cannot=bool(alerts)                             # the repair: keep two summaries, what could ever hold and what could ever fail
print('with both directions kept: could be healthy',could,', could be unhealthy',cannot); assert could and cannot
