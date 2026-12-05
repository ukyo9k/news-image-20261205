[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/ukyo9k/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/ukyo9k/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

# The World in One Day — Saturday 5 December 2026

My entry for the [make.fun bounty "Sum up 5 December's world news in one image"](https://make.fun/bounty/news-image-20261205): a program that draws a 1024×1024 newspaper front page summing up Saturday 5 December 2026.

## The day's six stories

1. **Middle East — Missile down over Riyadh.** Saudi defences intercept a Houthi ballistic missile aimed at the capital, the third night in a row. *(Reuters, 5 Dec)*
2. **Pakistan — Hostages at copper mine.** Militants attack Barrick's Reko Diq camp in Balochistan and seize hostages, including foreign nationals. *(Reuters, 5 Dec)*
3. **Markets — Bitcoin slides under $50,000.** Crypto fear hits a record low as encryption-security worries sink the market. *(The Wall Street Journal, 5 Dec)*
4. **U.S. Politics — Bolton jailed for 6 months.** Former Trump adviser John Bolton is sentenced over classified notes and fined $2.25 million. *(BBC / CNN, first reported 5 Dec in Asia-Pacific)*
5. **U.S. Justice — Execution set for today.** The Supreme Court clears the way for the Army's first execution in 65 years, set for 1 pm in Fort Hood, Texas. *(BBC, 5 Dec)*
6. **Sport — World Cup draw day.** 48 teams learn their groups at the Kennedy Center in Washington. *(FIFA, 5 Dec)*

Every story happened, or was first reported, on 5 December 2026. The two events scheduled later in the day (the Fort Hood execution and the World Cup draw) were both set for 5 December when this poster was drawn in the early hours of the day.

## How it works

`main.py` is pure Python 3 standard library — no third-party packages, no network. It rasterises the poster with its own hand-written 5×7 bitmap font and writes a PNG with `zlib`, so the two grader runs produce byte-identical output.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (1024×1024, well under the 1 MiB limit).

## License

MIT — see [LICENSE](LICENSE).
