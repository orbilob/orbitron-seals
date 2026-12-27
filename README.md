# ORBITRON — the seals

**Not financial advice.** ORBITRON is one person's research project. Its trades are on paper: no real money, no orders at an exchange.

Every trade the bot opens is sealed here before anyone knows how it ends. When its day is over, the envelope is opened. You do not have to believe us. You can check.

🌐 The project: [orbilob.github.io/orbitron-public](https://orbilob.github.io/orbitron-public/)

## How a seal works

1. The bot opens a paper trade. Its record goes into an envelope together with 32 random bytes.
2. Only the envelope's SHA-256 is published: the **seal**. It gives away neither the side nor the price.
3. Two outside services, DigiCert and FreeTSA, sign the time at which the seal existed. It is their clock, not ours and not git's.
4. After the day on which the trade closed is over (UTC), the text itself is published. Change one character in it and the seal no longer fits.

The envelopes are numbered, and each one holds the seal of the one before. A trade that never gets opened stays as a number nobody explained. One that is taken out breaks every seal after it.

## The files

| File | What a line holds |
|---|---|
| `seals.jsonl` | the number, the seal before it, the seal, and our own clock |
| `witness.jsonl` | the number, the service, its time, and the file with its signed answer |
| `opened.jsonl` | the number, the exact text that was sealed, and how the trade ended |
| `witness/` | the signed answers, as the services sent them |

They appear with the first sealed trade, and lines are only ever added.

## Check it yourself

All the seals at once, with Python and nothing to install:

```bash
git clone https://github.com/orbilob/orbitron-seals.git && cd orbitron-seals && python3 check.py
```

The time of envelope 1, signed by FreeTSA. The certificate comes from them, not from us:

```bash
curl -sSo freetsa.pem https://freetsa.org/files/cacert.pem
```

```bash
openssl ts -verify -digest "$(python3 check.py --seal 1)" -in witness/000001.freetsa.tsr -CAfile freetsa.pem
```

`Verification: OK` means that this seal was signed by them. The moment is inside:

```bash
openssl ts -reply -in witness/000001.freetsa.tsr -text | grep "Time stamp"
```

The entry and the exit can be compared with the one-minute candles of the BTC/USD perpetual at Kraken Futures.

## What this does not prove

- That a real order would have been filled at the same price.
- That no other bot runs somewhere without us saying so.
- Anything about the trades before the first seal.
- Anything about trades opened by hand. They are not sealed, and not counted here.
- The outcome itself. It is not known when the envelope is sealed, so it is not inside. Compare it with the candles.
- That the project will make money. The past promises nothing.

Idea, direction and supervision: orbilob.
