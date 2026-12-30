# Baggage fees (Lesson 7.9b demo repository)

A tiny Python module that works out the excess baggage fee for one checked bag.
Sample code for training only; the numbers are not any airline's real fare rules.

## Rules

| Rule | Value |
|---|---|
| Free allowance | 23 kg per bag |
| Fee over the allowance | 15 per kg |
| Minimum charge for an overweight bag | 50 |

```python
from baggage_fees import excess_fee
excess_fee(30)   # 105.0
```

## Run the tests

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```
