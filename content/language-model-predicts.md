---
title: What a language model actually predicts
summary: Not facts and not whole sentences. A language model answers one small question, over and over again.
topic: ai
cover_image: /covers/distribution.jpg
cover_alt: A bar chart with one bar standing out above the others
---
## One small question

Ask a chatbot something and you get full paragraphs back. Underneath, the model does something much smaller. It looks at the text so far and asks: **what comes next?**

The answer is not a word. It is a list of chances, one for every piece of text the model knows. These pieces are called tokens. A token can be a word, part of a word or a comma.

After "The cat sat on the", the token "mat" might get a high chance, "sofa" a lower one and "seventeen" almost none. One token is picked, added to the text, and the question is asked again.

## Why answers differ

If the model always took the top token, the same question would tend to give the same answer. Usually it rolls weighted dice instead. A setting called temperature decides how adventurous the dice are.

$$
p_i = \frac{e^{z_i / T}}{\sum_j e^{z_j / T}}
$$

Each token has a score $z_i$. A low temperature $T$ makes the favourite even stronger. A high one gives the outsiders a chance.

```python
import math


def chances(scores, temperature=1.0):
    weights = [math.exp(s / temperature) for s in scores]
    return [w / sum(weights) for w in weights]


chances([2.0, 1.0, 0.1])  # about 66%, 24%, 10%
chances([2.0, 1.0, 0.1], 0.5)  # about 86%, 12%, 2%
```

## What this explains

Predicting well takes more than grammar. To continue a story about a dropped glass, it helps to have picked up that glass breaks.

It also explains a weakness. The model is built to find a likely continuation, and likely is not the same as true. When it has little to go on, a confident wrong answer can still look like a good next token.
