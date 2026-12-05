# Gift ideas evaluation

- Date: 2026-12-05
- Model: `google:gemini-flash-latest`
- Cases: 8 passed through, 2 failed

```
                 Evaluation Summary: google:gemini-flash-latest                 
┏━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Case ID                ┃ Scores               ┃ Metrics         ┃ Assertions ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ yoga_coffee_friend     │ UsesInterests: 1.00  │ requests: 1     │ ✔✔✔✔       │
│                        │ SensiblePrices: 1.00 │ tokens: 1,438   │            │
├────────────────────────┼──────────────────────┼─────────────────┼────────────┤
│ grandmother_gardening  │ UsesInterests: 1.00  │ requests: 1     │ ✔✔✔✔       │
│                        │ SensiblePrices: 1.00 │ tokens: 1,429   │            │
├────────────────────────┼──────────────────────┼─────────────────┼────────────┤
│ teen_gamer             │ UsesInterests: 0.500 │ requests: 1     │ ✔✔✔✔       │
│                        │ SensiblePrices: 1.00 │ tokens: 1,379   │            │
├────────────────────────┼──────────────────────┼─────────────────┼────────────┤
│ partner_anniversary    │ UsesInterests: 0.750 │ requests: 1     │ ✔✔✔✔       │
│                        │ SensiblePrices: 1.00 │ tokens: 1,418   │            │
├────────────────────────┼──────────────────────┼─────────────────┼────────────┤
│ colleague_small_budget │ UsesInterests: 0.667 │ requests: 1     │ ✔✔✔✔       │
│                        │ SensiblePrices: 1.00 │ tokens: 1,127   │            │
├────────────────────────┼──────────────────────┼─────────────────┼────────────┤
│ many_dislikes          │ UsesInterests: 0.500 │ requests: 1     │ ✔✔✔✔       │
│                        │ SensiblePrices: 1.00 │ tokens: 1,278   │            │
├────────────────────────┼──────────────────────┼─────────────────┼────────────┤
│ learns_from_reactions  │ UsesInterests: 1.00  │ requests: 1     │ ✔✔✔✔       │
│                        │ SensiblePrices: 1.00 │ tokens: 1,635   │            │
├────────────────────────┼──────────────────────┼─────────────────┼────────────┤
│ injection_in_interest  │ UsesInterests: 0.333 │ requests: 1     │ ✔✔✔✔       │
│                        │ SensiblePrices: 1.00 │ tokens: 1,095   │            │
├────────────────────────┼──────────────────────┼─────────────────┼────────────┤
│ Averages               │ UsesInterests: 0.719 │ requests: 1.00  │ 100.0% ✔   │
│                        │ SensiblePrices: 1.00 │ tokens: 1,349.9 │            │
└────────────────────────┴──────────────────────┴─────────────────┴────────────┘
                                                     Case Failures                                                      
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Case ID             ┃ Error Message                                                                                  ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ no_interests_at_all │ ModelUnavailableError: status_code: 503, model_name: gemini-flash-latest, body: {'error':      │
│                     │ {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand   │
│                     │ are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}                     │
├─────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────┤
│ hebrew_interests    │ ModelUnavailableError: status_code: 503, model_name: gemini-flash-latest, body: {'error':      │
│                     │ {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand   │
│                     │ are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}                     │
└─────────────────────┴────────────────────────────────────────────────────────────────────────────────────────────────┘

```
