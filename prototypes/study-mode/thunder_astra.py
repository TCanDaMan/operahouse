"""Render a stage thunder run and suspended iron sheet. Run with Python and NumPy."""
# Written by GPT-6.3 Astra (gpt-6.3-astra, high effort), 2026-12-31, at Tyler's wish. It simulates six heavy balls tumbling over
# wooden planks and shaking a sheet of iron, in a large hall. Nothing in it is recorded. thunder.sh puts the result on the page.
import wave

import numpy as np


RATE = 32000
N = 10 * RATE
rng = np.random.default_rng(87314)
uniform = rng.uniform
time = np.arange(N) / RATE


def modes(hz, life, gain, bend=0, flutter=0):
    """Impulse response of a group of bending modes. Life is an e-folding time."""
    t = time[:int(5 * max(life) * RATE)]
    # A deflected sheet briefly stiffens, then relaxes.
    phase = t + bend * .063 * (1 - np.exp(-t / .063))
    phase += flutter * np.sin(70 * t) * np.sin(45 * t)
    vibration = np.zeros_like(t)
    for f, tau, amp in zip(hz, life, gain):
        vibration += amp * np.sin(2 * np.pi * f * phase) * np.exp(-t / tau)
    return vibration


def contact(mass, hard):
    """Make one contact at a different position on the run."""
    f = np.array([31, 39, 47, 54, 64, 77, 91, 109, 132, 171, 214, 286])
    f = f * uniform(.89, 1.12, f.size) / mass
    amp = uniform(-1, 1, f.size) / (1 + (f / 145)**1.7)
    body = modes(f, uniform(.052, .12, f.size), amp, uniform(.01, .12))
    f = np.geomspace(126, 2750, 22) * uniform(.88, 1.12, 22) / mass
    amp = uniform(-1, 1, f.size) / (1 + (f / (760 * hard))**1.6)
    board = modes(f, .021 * (200 / f)**.54, amp)
    body[:len(board)] += .82 * hard * board
    return body


def iron():
    f = np.geomspace(37, 3100, 83) * uniform(.92, 1.08, 83)
    amp = uniform(-1, 1, f.size) / (1 + (f / 610)**1.3)
    life = uniform(.052, .124, f.size) * (180 / f)**.26
    return modes(f, life, amp, uniform(.08, .2), .00048)


def strike(track, when, kernel, force):
    start = int(when * RATE) % N
    end = min(N - start, len(kernel))
    track[start:start + end] += force * kernel[:end]
    track[:len(kernel) - end] += force * kernel[end:]


def shudder(plates):
    # A shaken sheet snaps back and forth in a slowing series of buckles.
    motion = np.zeros(N)
    for when in uniform(0, 10, 29):
        gap = uniform(.009, .021)
        force = uniform(.4, 1.2)
        for _ in range(rng.integers(6, 16)):
            strike(motion, when, plates[rng.integers(len(plates))], force)
            when += gap * uniform(.65, 1.35)
            gap *= 1.075
            force *= -.91
    return motion / motion.std()


def run():
    timber, sheet = np.zeros(N), np.zeros(N)
    plates = [iron() for _ in range(12)]
    for mass in [.71, .84, .92, 1.03, 1.15, 1.26]:
        blows = [contact(mass, uniform(.6, 1.3)) for _ in range(17)]
        grit = [b[:1800] * np.exp(-time[:1800] / .011) for b in blows]
        # Each ball accelerates across a plank and drops onto the next one.
        s = uniform(0, 10)
        spans = uniform(.09, .38, rng.integers(34, 53))
        for span in spans * (10 / spans.sum()):
            power = uniform(.38, 1.22) * mass
            t = s
            while t < s + span:
                speed = .65 + (t - s) / span
                force = power * speed * uniform(.025, .27)
                strike(timber, t, grit[rng.integers(len(grit))], force)
                t += uniform(.003, .016) / speed
            s += span
            for delay, scale in [(0, 1), (.043, .46), (.071, .2)]:
                strike(timber, s + delay * uniform(.73, 1.25),
                       blows[rng.integers(len(blows))], power * scale)
            if uniform() < .5:
                strike(sheet, s + uniform(.01, .053),
                       plates[rng.integers(len(plates))], power)
    return timber / timber.std() + .58 * sheet / sheet.std() + .49 * shudder(plates)


def hall():
    """Circular convolution preserves the tails of reflections over the repeat."""
    room = np.zeros(N)
    for ms in [18, 27, 34, 49, 59, 77, 93]:
        room[int(ms * RATE / 1000)] = uniform(.16, .31) * rng.choice([-1, 1])
    # Diffuse reverberation follows the early reflections. Treble dies first.
    freq = np.fft.rfftfreq(N, 1 / RATE)
    response = np.fft.rfft(room)
    for rt, cutoff, level in [(2.4, 420, .87), (1.45, 2450, .46)]:
        t = time[:int(rt * RATE)]
        tail = rng.normal(size=t.size) * np.exp(-6.91 * t / rt)
        tail *= np.clip((t - .048) / .13, 0, 1)
        tail *= level / np.linalg.norm(tail)
        response += np.fft.rfft(tail, N) / (1 + 1j * freq / cutoff)
    response += 1
    response *= (1j * freq / (27 + 1j * freq))**2 / (1 + 1j * freq / 1700)
    return response


def level(sound):
    # Center every averaging window on the loop so the gain also wraps.
    near = np.minimum(time, 10 - time)

    def smooth(values, window):
        kernel = np.fft.rfft(window / window.sum())
        return np.fft.irfft(np.fft.rfft(values) * kernel)

    power = smooth(sound**2, np.exp(-.5 * (near / .039)**2))
    sound = sound / power**.37
    # Ease the strongest flurries and dips measured over 50 ms.
    quick = smooth(sound**2, near < .025) / sound.var()
    correction = np.log(np.clip(quick, .77, 1.3) / quick)
    gain = smooth(correction, np.exp(-.5 * (near / .015)**2))
    return sound * np.exp(gain)


def render():
    source = run()
    room = hall()
    # Harder knocks as the machine rolls into the third bar.
    loud = .5 - .5 * np.tanh(8 * np.sin(np.pi * time / 5))
    high = 1 - 1 / (1 + 1j * np.fft.rfftfreq(N, 1 / RATE) / 330)
    source += (.25 * loud - .05) * np.fft.irfft(np.fft.rfft(source) * high)
    roll = level(np.fft.irfft(np.fft.rfft(source) * room))
    roll *= 10**(.193 * loud)

    # Blend the lead-in into the same audio that precedes the loop point.
    start = level(np.fft.irfft(np.fft.rfft(run()) * room))[:RATE]
    t = time[:RATE]
    mix = np.clip((t - .72) / .26, 0, 1) * np.pi / 2
    intro = start * np.cos(mix) + roll[-RATE:] * np.sin(mix)
    intro *= np.sin(np.minimum(t / .3, 1) * np.pi / 2)**2
    out = np.concatenate((intro, roll, roll[:RATE // 2]))
    pcm = np.rint(out * (32768 * 10**(-6 / 20) / abs(out).max())).astype('<i2')
    with wave.open('thunder.wav', 'wb') as wav:
        wav.setparams((1, 2, RATE, 0, 'NONE', ''))
        wav.writeframes(pcm.tobytes())


if __name__ == '__main__':
    render()
