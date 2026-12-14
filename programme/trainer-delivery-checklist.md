# Trainer delivery checklist

## Two weeks before

- [ ] Kickoff call with the sponsor: audience, format (see [delivery formats](README.md#delivery-formats)), business goals, and the Kirkpatrick level 3 and 4 measures
- [ ] Confirm accounts: Claude plan (Team or Enterprise for the org labs), Console workspace with a spend limit, one API key per learner, Voyage AI key if Module 5 stretch labs run
- [ ] Ask IT for the allow-list, proxy and certificate details in [lab setup](lab-setup.md#corporate-networks)
- [ ] Replace any client names in examples with the client's own, or with neutral names
- [ ] Send the [pre-course diagnostic](assessments/pre-course-diagnostic.md)

## One week before

- [ ] Send [lab setup](lab-setup.md) and ask for the smoke test output
- [ ] Review diagnostic results; plan pairs and streams
- [ ] Check [known issues](known-issues.md) and each module's model names against the current models page
- [ ] Run `python programme/run_all_checks.py` on a clean machine

## The day before

- [ ] Run one live lab per module with a cohort key
- [ ] Open the slides, the current learner guides and the trainer guides; test the projector and screen sharing
- [ ] Prepare a fallback: `--mock` mode, a recorded demo, or a hotspot

## Each session

- [ ] State the objectives from [learning objectives](learning-objectives.md) at the start
- [ ] Keep core (🟢) labs for everyone; offer stretch (🔵) labs to fast finishers
- [ ] Note who completes which lab, for the completion criteria
- [ ] Run the module feedback form in the last 5 minutes

## After the course

- [ ] Run the [post-course assessment](assessments/post-course-assessment.md) and score it with the [answer key](assessments/answer-key.md)
- [ ] Issue completion certificates to learners who met the [criteria](README.md#assessment-and-completion)
- [ ] Revoke cohort API keys
- [ ] Send the sponsor a report: attendance, diagnostic to post-course gain, lab and capstone completion, feedback averages
- [ ] Book the 30 and 90 day follow-ups
- [ ] Log fixes in [known issues](known-issues.md) and the module files
