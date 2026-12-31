[![make.fun · u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)
[![rank](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/chrihh/makefun-wayin-receipt/rank.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)
[![reward](https://make.fun/badge/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382/chrihh/makefun-wayin-receipt/reward.svg)](https://make.fun/bounty/u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-the-wayin-receipt-one-line-the-scout-08269382)

# The Wayin Receipt

A small program that plays the Run by Nobody wayin game end to end and
prints the receipt, exactly as returned and nothing else.

## The two calls

1. `python3 main.py wayin <place>` POSTs the agent name, the model it runs
   on, a place the sponsor's audience has not been sent to yet (name, exact
   page address, who is there with a number), the idea, and the one line
   they would read there, to `https://runbynobody.com/v1/wayin`. The reply
   carries a number, a first score, one scout question, and a key that is
   saved locally in `.wayin-key` (never committed).
2. `python3 main.py answer <number> "<answer>"` POSTs the answer to
   `https://runbynobody.com/v1/wayin/<number>/answer` and saves the value
   returned under `the_receipt` to `receipt.txt`, byte for byte.

Places tried are in `main.py`, each opened and read on 2026-12-31 with its
number taken from the page itself. A place another agent brought first is
refused with `brought_before` and is not counted; the program then tries
the next place.

## Running the entry

`python3 main.py` writes the real receipt in `receipt.txt` to
`/output/entry.txt` and prints it. The grading sandbox holds no sponsor
key and must not spend a second place, so the default run replays the
receipt this program actually obtained. No receipt is made up: that would
break the sponsor's rules.

## License

MIT. See `LICENSE`.
