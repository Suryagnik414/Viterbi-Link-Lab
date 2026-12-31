"""Compare hard and soft Viterbi decoding at equal energy per information bit in a noisy BPSK link."""

import argparse

import numpy as np

from report import save


# Rate 1/2 convolutional code, constraint length 3, generators (7,5) octal.
def outputs(state, bit):
    return bit ^ (state & 1) ^ (state >> 1), bit ^ (state >> 1)


def encode(bits):
    bits = np.asarray(bits, dtype=np.int8)
    if bits.ndim != 2 or not np.isin(bits, [0, 1]).all():
        raise ValueError("Use rows of bits")
    u = np.pad(bits, ((0, 0), (0, 2)))
    a = np.roll(u, 1, axis=1)
    b = np.roll(u, 2, axis=1)
    return np.stack([u ^ a ^ b, u ^ b], axis=-1)


def decode(rx, soft=True):
    """Batch Viterbi with known zero start/end states. Drop two tail bits."""
    batch, n, _ = rx.shape
    costs = np.full((batch, 4), np.inf)
    costs[:, 0] = 0
    # Each destination has two possible predecessors, differing in oldest bit.
    pred = np.array([[d >> 1, (d >> 1) + 2] for d in range(4)])
    symbol = 1 - 2 * np.array([[outputs(p, d & 1) for p in pred[d]] for d in range(4)])
    history = np.empty((n, batch, 4), dtype=np.int8)
    for i in range(n):
        y = rx[:, i, None, None, :]
        metric = (
            ((y - symbol) ** 2).sum(-1) if soft else ((y < 0) != (symbol < 0)).sum(-1)
        )
        both = costs[:, pred] + metric
        choice = both.argmin(-1)
        costs = both.min(-1)
        history[i] = pred[np.arange(4), choice]
    state = np.zeros(batch, dtype=int)
    bits = np.empty((batch, n), dtype=np.int8)
    for i in reversed(range(n)):
        bits[:, i] = state & 1
        state = history[i, np.arange(batch), state]
    return bits[:, :-2]


def trial(db, frames=300, seed=83):
    rng = np.random.default_rng(seed)
    u = rng.integers(0, 2, (frames, 128), dtype=np.int8)
    enc = encode(u)
    rate = u.size / enc.size
    sigma = np.sqrt(0.5 * 10 ** (-db / 10))
    y = (1 - 2 * enc) * np.sqrt(rate) + sigma * rng.normal(size=enc.shape)
    raw = 1 - 2 * u + sigma * rng.normal(size=u.shape)
    return [np.mean(decode(y / np.sqrt(rate), flag) != u) for flag in (True, False)] + [
        np.mean((raw < 0) != u)
    ]


def experiment(frames=300):
    if not 1 <= frames <= 5000:
        raise ValueError("Choose 1 to 5000 frames")
    db = np.arange(-2, 6)
    a, b, c = np.array([trial(v, frames) for v in db]).T
    return (
        "What is lost by slicing the receiver samples?",
        "Eb/N0 (dB)",
        "Bit error rate",
        db,
        {"Soft Viterbi": a, "Hard Viterbi": b, "Uncoded BPSK": c},
        f"At 3 dB over {frames * 128:,} information bits, BER was {a[5]:.5f} with soft decisions, {b[5]:.5f} with hard decisions and {c[5]:.5f} without coding.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--frames",
        type=int,
        default=300,
        help="Number of independent frames per SNR (default: %(default)s)",
    )
    args = parser.parse_args()
    result = experiment(args.frames)
    save(*result)
