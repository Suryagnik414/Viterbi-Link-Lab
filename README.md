# Soft and hard Viterbi decoding

**Channel coding** · Python · Numerical simulation

## Is a hard bit decision throwing away useful information?

At 3 dB over 38,400 information bits, BER was 0.00409 with soft decisions, 0.03398 with hard decisions and 0.02193 without coding.

![Soft and hard Viterbi decoding simulation results](results/plot.svg)

[Plot data](results/samples.csv) · [Implementation](lab.py) · [4 automated tests](test_lab.py)

## How the experiment works

Terminate 128 information bits with two zeros. The four-state encoder produces two coded bits per step. Compare squared-distance and Hamming branch metrics on exactly the same noisy samples. Scale the transmitted BPSK amplitude by √(128/260) so both links spend the same energy per information bit, including termination.

## Reproduce the result

Use Python 3.11 or 3.12 in a virtual environment. From the repository root, run the following commands.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python lab.py
```

The driver writes the plot, CSV and summary to `results/`. Each run replaces the preceding outputs. To restore the figure above, run `python lab.py` with no arguments.

## Change one parameter

Increase the sample size to check whether the curves stabilize at high SNR.

```sh
python lab.py --frames 1000
```

**Comparison run**  
At 3 dB over 128,000 information bits, BER was 0.00392 with soft decisions, 0.03348 with hard decisions and 0.02304 without coding.

## Design question

**How can hard decoding lose to uncoded BPSK?**  
Redundancy reduces the energy of each transmitted symbol. A hard decision discards reliability information that could offset this loss.

## Limits

This is forward error correction on a memoryless Gaussian channel with ideal timing and carrier recovery. Seeds are shared across SNR points. A zero observed error count only bounds the measurement resolution.

---

[Browse the ECE collection](https://github.com/Suryagnik414#ece-lab-collection) · [Suryagnik Roy](https://suryagnik414.github.io/)
