---
title: Why AI chatbots make things up
summary: A chatbot can be wrong and sound completely certain. Part of the reason is that we grade AI like a multiple-choice exam, where guessing pays.
topic: ai
cover_image: /covers/distribution.jpg
cover_alt: A bar chart with one bar standing out above the others
---

Ask a chatbot for a fact it doesn't know and you may get an answer anyway. It arrives in the same calm, fluent tone as a correct one. Researchers call these confident false statements *hallucinations*.

In a 2025 paper, researchers from OpenAI and Georgia Tech showed how easily this happens. They asked a chatbot model, DeepSeek-V3, for the birthday of one of the authors, Adam Tauman Kalai, and told it to answer only if it knew. In three attempts it gave three different dates. All were wrong.

Why not just say "I don't know"? The paper's answer has two parts: how these models learn, and how we test them.

## Learning from text means learning patterns

A language model is first trained on an enormous amount of text. Its basic task is to predict what comes next. From that simple exercise it picks up grammar, style and a surprising amount of knowledge.

This works well when there is a pattern to find. Spelling follows rules, and there are countless examples, so models rarely misspell common words. The capital of France appears so often that it is hard to get wrong.

A stranger's birthday is different. No rule lets you work it out from other facts. If it was mentioned once, or never, the model has very little to go on. It has still learned what an answer about a birthday looks like, so it can produce a perfectly shaped sentence with the wrong date in it.

The paper puts a number on this. If 20 percent of the birthdays in the training data appear only once, a model at this first stage should be expected to get at least 20 percent of birthday questions wrong.

## We reward the guess

Models then go through further training meant to make them more helpful and accurate. So why does the problem survive?

Think of an exam where a correct answer earns one point, and both a wrong answer and a blank earn zero. If you are unsure, you should always guess. You might be lucky, and it costs nothing.

The authors argue that many of the tests used to compare AI models work this way. A model that admits uncertainty scores worse than one that bluffs, so developers chasing high scores end up favouring the bluffer.

OpenAI's own figures show what this looks like. On a test of factual questions called SimpleQA, it compared two of its models:

| | gpt-5-thinking-mini | o4-mini |
| --- | --- | --- |
| Declined to answer | 52% | 1% |
| Correct | 22% | 24% |
| Wrong | 26% | 75% |

If you only look at correct answers, o4-mini wins. It was also wrong almost three times as often.

## Changing the rules of the exam

One fix the paper suggests is familiar from some school exams: take points away for wrong answers, and say so in the question. For example, tell the model to answer only if it is more than 90 percent confident. A correct answer earns 1 point, "I don't know" earns 0, and a mistake costs 9.

A few lines of Python show how that changes the best strategy:

```python
def expected_score(confidence, penalty):
    return confidence * 1 - (1 - confidence) * penalty

for confidence in (0.30, 0.95):
    for penalty in (0, 9):
        score = expected_score(confidence, penalty)
        print(f"{confidence:.0%} sure, penalty {penalty}: {score:+.2f}")
```

```text
30% sure, penalty 0: +0.30
30% sure, penalty 9: -6.00
95% sure, penalty 0: +0.95
95% sure, penalty 9: +0.50
```

Without a penalty, even a 30 percent guess beats staying silent. With one, guessing only pays when the model has good reason to be confident.

## Does searching the web solve it?

Many AI tools now look up documents before they answer. This helps, because the model no longer depends only on what it remembers. It is not a cure.

Stanford and Yale researchers tested legal research tools that work from real legal databases. The tools did better than a general-purpose chatbot, but in the 2024 version of the study they still hallucinated between 17 and 33 percent of the time. A tool can find the wrong document, or find the right one and misread it.

## What this means when you use one

- **Watch for one-off facts.** Dates, quotes, page numbers and details about little-known people carry more risk than widely discussed topics.
- **Open the source.** A link only helps if the page behind it says what the chatbot claims.
- **Give it permission not to know.** You can ask it to say when it is unsure. This is no guarantee, as the birthday example shows.
- **Don't read confidence as evidence.** A fluent tone tells you nothing about whether the answer is true.

The researchers don't see hallucinations as a mysterious glitch, or as unavoidable. A model can always decline to answer. Whether it does depends partly on whether we give it credit for being honest.

## Sources

- Kalai, Nachum, Vempala and Zhang, [Why Language Models Hallucinate](https://arxiv.org/abs/2509.04664), 2025
- OpenAI, [Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/), 2025
- Magesh et al., [Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools](https://arxiv.org/abs/2405.20362v1), 2024
