# Economy stress test

Use the same initial state and horizon for baseline and proposed prices. Compare low, typical and high earning rates from actual play or labeled assumptions. Record currency, price rule, starting level, time to next upgrade, affordable levels, remaining balance and where the free path stalls.

Run the optional [offline calculator](../scripts/balance.py) from RobloxForge with Python 3. It models positive integer base prices, nondecreasing geometric growth and per-level flooring. Example:

```sh
python scripts/balance.py --base 10 --growth 1.25 --owned 0 --wallet 37 --cap 10
```

Expect three levels costing 10 + 12 + 15, zero remaining and a next price of 19. Repeat at 36 and 38. Vary one parameter at a time. The model uses exact decimal ratios. Compare rounding with the game's Luau implementation near integer boundaries.

For offline income, clamp elapsed server time to zero through the configured cap before applying the earning rate and efficiency. Test backward clocks and repeated claims. For randomness prefer exact odds or report seed and iteration count. Keep forecast results separate from observed revenue.

Adapted by DevForge. See [sources and licenses](../PROVENANCE.md#balance).
