# Baggage fees (Lesson 7.9b demo repository)

A tiny Python module that works out the excess baggage fee for one checked bag.
Sample code for training only; the numbers are not any airline's real fare rules.

## Rules

| Rule | Value |
|---|---|
| Free allowance | 23 kg per bag |
| Extra free allowance for frequent flyers | silver 5 kg, gold 10 kg |
| Fee over the allowance | 15 per kg |
| Minimum charge for an overweight bag | 50 |

```python
from baggage_fees import excess_fee
excess_fee(30)               # 105.0
excess_fee(30, tier="gold")  # 0.0 (gold allowance is 33 kg)
```

An unknown tier raises `ValueError`.

## Run the tests

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```
