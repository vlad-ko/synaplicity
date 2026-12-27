# Synaplicity

*A memory engine for what if.*

The camera says 21:02. A witness says the van left at about 20:58. Someone suggests that the camera ran four minutes fast.

That would put the frame at 20:58. How much of that answer survives if the witness withdraws the statement?

Synaplicity is a storage project for keeping the possibilities open while the evidence changes. A reviewer should be able to recover what was known at the time and see which conclusions depend on a disputed detail. The camera reading stays on file. So does the reason anyone considered moving it.

## Check the example

Run the [witness exercise](docs/witness.md) with Python 3.9 or later. It uses the standard library. Set the interview aside. The adjusted time survives under the four-minute assumption. The comparison with the interview no longer has two sides.

This repository contains research and examples. The exercise runs on its own. There is no database release to install.

## What belongs here

Two applications can disagree about what a record means and still use the same storage operations. An investigator can compare clock settings. An incident responder can ask which alerts had arrived when the team chose to roll back a release.

[Unspoken Geometry](https://github.com/vlad-ko/unspoken-geometry) is the first dialogue use case. It supplies the words and decides how to draw a disputed connection. Synaplicity has to remember which sources the reader cited and when they became available. A store that needs to know what a speaker is would fail the camera test.

- [Storage design](docs/design.md) covers competing values, revisions and replay.
- [Research decisions](docs/research.md) explains which ideas we took from the papers and how to test them.
- [Review and impact](docs/queries.md) describes the proposed interface for people and software.
- [Dialogue fixtures](docs/fixtures.md) revisits the porch light and the Friday booking. It includes instructions for the separate research branches.
- [Contributing](CONTRIBUTING.md) explains how to document an example.

The original [porch light proposal](https://github.com/vlad-ko/synaplicity/pull/1) asked whether recall could change through use. That question remains open. A document does not become an independent source because somebody read it twice.
