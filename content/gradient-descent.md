---
title: How a model learns by rolling downhill
summary: Training an AI model sounds mysterious. The core of it is a walk down a hill in thick fog.
topic: ai
cover_image: /covers/descent.jpg
cover_alt: A path leading step by step down into a valley
---
## A hill in the fog

You stand on a hill in thick fog and want to reach the valley. You cannot see it, but you can feel which way the ground slopes. So you take a small step downhill, feel again and take another.

Many AI models learn this way. The height of the hill is the model's error. Your position is the model's settings, its **weights**. Going downhill means changing the weights so that the error shrinks.

## One step

$$
w_{\text{new}} = w - \eta \, \frac{dE}{dw}
$$

The fraction is the slope of the error $E$ at the current weight $w$. The minus sign turns uphill into downhill. The number $\eta$ is the learning rate, which sets how big the step is.

Here is the whole idea with a single weight. The lowest error is at 3, but the program does not know that.

```python
weight = 0.0
learning_rate = 0.1

for step in range(50):
    slope = 2 * (weight - 3)  # slope of (weight - 3) ** 2
    weight -= learning_rate * slope

print(round(weight, 3))  # 3.0
```

## How big should a step be?

- **Too small**, and learning takes forever.
- **Too big**, and you jump across the valley and land on the other side, maybe even higher than before.

Try it: set `learning_rate` to `1.1` in the code above and the weight runs away instead of settling.

Large models do the same thing with billions of weights at once. Nobody can picture that hill, but the rule for each step stays this simple.
