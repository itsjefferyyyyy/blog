---
title: Why 0.1 + 0.2 is not 0.3
summary: Your computer is not bad at maths. It just counts in a system where one tenth never ends.
topic: programming
cover_image: /covers/code.jpg
cover_alt: Coloured bars arranged like lines of code
---
## Try it

Open Python, or the console of your browser, and add two simple numbers.

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> 0.1 + 0.2 == 0.3
False
```

This is not a bug. It happens in most programming languages.

## A number that never ends

Write one third as a decimal: 0.3333… You have to stop somewhere, so what you wrote is slightly too small.

Computers have the same problem with one tenth. They count in twos, not in tens, and in that system one tenth goes on forever:

$$
0.1_{10} = 0.0001100110011\ldots_2
$$

The computer keeps the first 53 significant binary digits and rounds the rest. The stored value is a tiny bit more than 0.1. When you add two rounded numbers and round again, the error can become visible.

## What to do about it

Do not ask whether two such numbers are exactly equal. Ask whether they are close enough.

```python
import math

math.isclose(0.1 + 0.2, 0.3)  # True
```

For money, count in whole cents or use a decimal type.

```python
from decimal import Decimal

Decimal("0.1") + Decimal("0.2") == Decimal("0.3")  # True
```

The quotation marks matter. Without them, Python rounds 0.1 first and hands the rounded value to `Decimal`.
