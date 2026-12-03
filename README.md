# checkers-puiyi

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/zeus666-s/checkers-puiyi/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/zeus666-s/checkers-puiyi/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers (English draughts) engine for the [make.fun tiny-checkers bounty](https://make.fun/bounty/tiny-checkers-01-run-20261201),
in at most 4096 bytes of Python.

## Design

- Alpha-beta search with a fixed depth (no clock: the trial is replayed and
  must play the same moves).
- Evaluation: material (man 100, king 135) plus a rank-advance term.
- Forced-capture quiescence: at the horizon, capture sequences are extended
  until the position is quiet, so the search never stops mid-trade.
- Move generator: compulsory capture with free choice, multi-jump chains,
  crowning ends the move, no flying kings.
- Packed: the engine is zlib-compressed and base85-encoded inside main.py,
  unpacked and exec'd at start. main.py is the whole engine.

## Run

    MAKEFUN_ENV_URL=<env-url> python3.13 main.py

It speaks the env's routes: POST /game {} for the game in play, POST /move
{game, move} for a move, and exits when /game answers status "done".

## Licence

MIT (see LICENSE).
