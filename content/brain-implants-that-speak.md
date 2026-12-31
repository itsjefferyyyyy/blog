---
title: How a brain implant can turn intended speech into words
summary: Brain implants are helping people with paralysis communicate again. Here is how they work, how good they are, and why they are not mind readers.
topic: neurotechnology
cover_image: /covers/neuron.jpg
cover_alt: A nerve cell with many branches
---

In 2023, a 45-year-old man with ALS had four small sensors placed in his brain. ALS damages the nerve cells that control muscles, and it had left his speech so slurred that people who didn't know him could not understand it.

Twenty-five days after the operation, he tried to say sentences shown on a screen. A computer turned his brain activity into text. With a 50-word vocabulary, it got more than 99 percent of the words right on the first day.

The device is a *brain-computer interface*, or BCI. It can sound like mind reading. What it does is more specific than that, and easier to understand.

## Listening to the instructions for speech

Speaking takes fast, precise movements of the lips, tongue, jaw and voice box. A region near the surface of the brain, the motor cortex, helps to plan and send those instructions.

In ALS, the path from the brain to the muscles breaks down. The brain can still produce the instructions, even when the muscles can no longer carry them out properly. A speech BCI picks them up before they get lost.

It works in three steps:

1. **Record.** Tiny electrodes detect the electrical activity of nearby brain cells. The man in this study, run by UC Davis, had 256 of them.
2. **Find the sounds.** Every 80 milliseconds, software estimates which speech sound he is trying to make. These sounds are called phonemes. The word "cat" has three.
3. **Build the sentence.** Language models turn the string of sounds into likely words and sentences, a little like the autocorrect on a phone.

A computer voice, designed to sound like his own before the illness, then reads the sentence aloud.

## How good is it?

Progress has been quick. Two studies give a sense of it:

| | Stanford, published 2023 | UC Davis, published 2024 |
| --- | --- | --- |
| Vocabulary | 125,000 words | 125,000 words |
| Words wrong | 23.8% | 2.5% |
| Speed | 62 words per minute | about 32 words per minute |

These were different people using different setups, so this is not a direct race. Still, going from about one word in four wrong to one in forty is a big change for the person using it. The UC Davis participant used his system for more than 248 hours of conversation over about eight months.

Speed is still a limit. Natural English conversation runs at about 160 words per minute.

## From text to voice

Text has another drawback: it arrives late. Conversation depends on timing, tone and being able to interrupt.

In 2025, the UC Davis team described a system that skips the text and turns brain signals straight into sound. The processing takes about 10 milliseconds, so the man could hear his synthetic voice as he tried to speak.

It is not yet easy to understand. When listeners wrote down what they heard without any hints, they typically got around 44 percent of the words wrong. For his own unaided speech, the figure was about 96 percent.

## Can it read private thoughts?

Most of these systems decode *attempted* speech, where the person is actively trying to talk. In 2025, a Stanford-led team asked what happens when someone only imagines saying the words.

They found that this inner speech produces a similar but weaker signal in the motor cortex. With a 50-word vocabulary, the system could decode it with between 14 and 33 percent of words wrong, depending on the person. In some tasks, such as silently counting, it even picked up traces of inner speech that nobody had asked for.

When participants were given open-ended things to think about, though, the output was mostly gibberish. These devices also need surgery, and training with a willing participant. Nobody can point one at a stranger.

The researchers took the privacy question seriously all the same, and tested two safeguards. One trains the system to treat inner speech as silence. The other works like a password: decoding starts only after the person imagines a specific phrase. They chose "chitty chitty bang bang", and the system recognised it correctly 98.75 percent of the time.

## What comes next

This is still experimental medicine. The studies above involved between one and four people each. The implants need brain surgery, and nobody yet knows how well the results will hold for a wider group.

Companies are now running trials of their own. In September 2026, Paradromics reported that the first long-term user of its implant, a woman in her 60s with motor neuron disease, had used it to communicate in real time. The first sentence she chose was: "Okay, I have a lot to say." The company has not published accuracy or speed figures for her in a scientific journal, so it is too early to compare it with the studies above.

A BCI doesn't pull hidden thoughts out of someone's head. At its best, it carries a message the last part of the way, for people who know exactly what they want to say.

## Sources

- Willett et al., [A high-performance speech neuroprosthesis](https://www.nature.com/articles/s41586-023-06377-x.pdf), *Nature*, 2023, and [Stanford Medicine's summary](https://med.stanford.edu/news/all-news/2023/08/brain-implant-speech-als.html)
- Card et al., [An Accurate and Rapidly Calibrating Speech Neuroprosthesis](https://pmc.ncbi.nlm.nih.gov/articles/PMC11328962/), *New England Journal of Medicine*, 2024
- Wairagkar et al., [An instantaneous voice-synthesis neuroprosthesis](https://pmc.ncbi.nlm.nih.gov/articles/PMC12369848/), *Nature*, 2025
- Kunz et al., [Inner speech in motor cortex and implications for speech neuroprostheses](https://pmc.ncbi.nlm.nih.gov/articles/PMC12360486/), *Cell*, 2025
- MassDevice, [Paradromics' first study participant uses BCI for real-time speech](https://www.massdevice.com/paradromics-first-study-participant-uses-bci-for-real-time-speech/), 2026
