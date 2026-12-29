# Cross-kernel comparison

- Left: `validation/round3/results`
- Right: `results/native-6.8.0-155-generic/round3`
- Observation keys: 1460
- Differing keys: 82
- Missing keys: 0

## Verdicts by case

| Prediction | Case | Left | Right | Agree |
|---|---|---|---|---|
| P17a | P17a | CONFIRMED | CONFIRMED | yes |
| P17b | P17b | CONFIRMED | CONFIRMED | yes |
| P17c | P17c | CONFIRMED | CONFIRMED | yes |
| P17d | P17d | CONFIRMED | CONFIRMED | yes |
| P17e | P17e | CONFIRMED | CONFIRMED | yes |
| P17f | P17f | CONFIRMED | CONFIRMED | yes |

## Observation differences

| Scenario | Policy | Seed | Metric | Left | Right | Unit |
|---|---|---|---|---:|---:|---|
| P17a | P17a | 0 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 1 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 10 | reorder_depth | 92.0 | 91.0 | count |
| P17a | P17a | 11 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 12 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 13 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 14 | reorder_depth | 92.0 | 91.0 | count |
| P17a | P17a | 15 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 16 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 17 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 18 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 19 | reorder_depth | 92.0 | 91.0 | count |
| P17a | P17a | 2 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 3 | reorder_depth | 92.0 | 91.0 | count |
| P17a | P17a | 4 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 5 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 6 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 7 | reorder_depth | 92.0 | 91.0 | count |
| P17a | P17a | 8 | reorder_depth | 92.0 | 90.0 | count |
| P17a | P17a | 9 | reorder_depth | 91.0 | 90.0 | count |
| P17d | P17d | 0 | captured_packets | 296.0 | 320.0 | count |
| P17d | P17d | 0 | max_seq | 322.0 | 325.0 | count |
| P17d | P17d | 0 | target_seq | 66.0 | 69.0 | count |
| P17d | P17d | 1 | captured_packets | 319.0 | 320.0 | count |
| P17d | P17d | 1 | max_seq | 324.0 | 325.0 | count |
| P17d | P17d | 1 | target_seq | 68.0 | 69.0 | count |
| P17d | P17d | 10 | captured_packets | 256.0 | 320.0 | count |
| P17d | P17d | 10 | max_seq | 323.0 | 325.0 | count |
| P17d | P17d | 10 | target_seq | 67.0 | 69.0 | count |
| P17d | P17d | 11 | captured_packets | 281.0 | 320.0 | count |
| P17d | P17d | 11 | max_seq | 321.0 | 325.0 | count |
| P17d | P17d | 11 | target_seq | 65.0 | 69.0 | count |
| P17d | P17d | 12 | captured_packets | 273.0 | 320.0 | count |
| P17d | P17d | 13 | captured_packets | 258.0 | 320.0 | count |
| P17d | P17d | 14 | captured_packets | 275.0 | 320.0 | count |
| P17d | P17d | 14 | max_seq | 321.0 | 325.0 | count |
| P17d | P17d | 14 | target_seq | 65.0 | 69.0 | count |
| P17d | P17d | 15 | captured_packets | 313.0 | 320.0 | count |
| P17d | P17d | 15 | max_seq | 324.0 | 325.0 | count |
| P17d | P17d | 15 | target_seq | 68.0 | 69.0 | count |
| P17d | P17d | 16 | captured_packets | 265.0 | 320.0 | count |
| P17d | P17d | 16 | max_seq | 322.0 | 325.0 | count |
| P17d | P17d | 16 | target_seq | 66.0 | 69.0 | count |
| P17d | P17d | 17 | captured_packets | 255.0 | 320.0 | count |
| P17d | P17d | 17 | max_seq | 322.0 | 325.0 | count |
| P17d | P17d | 17 | target_seq | 66.0 | 69.0 | count |
| P17d | P17d | 18 | captured_packets | 317.0 | 320.0 | count |
| P17d | P17d | 2 | captured_packets | 249.0 | 320.0 | count |
| P17d | P17d | 2 | max_seq | 314.0 | 325.0 | count |
| P17d | P17d | 2 | target_seq | 58.0 | 69.0 | count |
| P17d | P17d | 4 | captured_packets | 251.0 | 320.0 | count |
| P17d | P17d | 4 | max_seq | 319.0 | 325.0 | count |
| P17d | P17d | 4 | target_seq | 63.0 | 69.0 | count |
| P17d | P17d | 5 | captured_packets | 282.0 | 320.0 | count |
| P17d | P17d | 5 | max_seq | 322.0 | 325.0 | count |
| P17d | P17d | 5 | target_seq | 66.0 | 69.0 | count |
| P17d | P17d | 8 | captured_packets | 295.0 | 320.0 | count |
| P17d | P17d | 8 | max_seq | 323.0 | 325.0 | count |
| P17d | P17d | 8 | target_seq | 67.0 | 69.0 | count |
| P17e | P17e | 0 | captured_packets | 253.0 | 320.0 | count |
| P17e | P17e | 0 | max_seq | 321.0 | 325.0 | count |
| P17e | P17e | 0 | target_seq | 66.0 | 70.0 | count |
| P17e | P17e | 1 | captured_packets | 269.0 | 320.0 | count |
| P17e | P17e | 1 | max_seq | 323.0 | 325.0 | count |
| P17e | P17e | 1 | target_seq | 68.0 | 70.0 | count |
| P17e | P17e | 10 | captured_packets | 245.0 | 320.0 | count |
| P17e | P17e | 10 | max_seq | 323.0 | 325.0 | count |
| P17e | P17e | 10 | target_seq | 68.0 | 70.0 | count |
| P17e | P17e | 12 | captured_packets | 300.0 | 320.0 | count |
| P17e | P17e | 14 | captured_packets | 294.0 | 320.0 | count |
| P17e | P17e | 14 | max_seq | 323.0 | 325.0 | count |
| P17e | P17e | 14 | target_seq | 68.0 | 70.0 | count |
| P17e | P17e | 2 | captured_packets | 319.0 | 320.0 | count |
| P17e | P17e | 2 | max_seq | 324.0 | 325.0 | count |
| P17e | P17e | 2 | target_seq | 69.0 | 70.0 | count |
| P17e | P17e | 6 | captured_packets | 310.0 | 320.0 | count |
| P17e | P17e | 7 | captured_packets | 302.0 | 320.0 | count |
| P17e | P17e | 7 | max_seq | 323.0 | 325.0 | count |
| P17e | P17e | 7 | target_seq | 68.0 | 70.0 | count |
| P17e | P17e | 8 | captured_packets | 272.0 | 320.0 | count |
| P17e | P17e | 8 | max_seq | 323.0 | 325.0 | count |
| P17e | P17e | 8 | target_seq | 68.0 | 70.0 | count |

A verdict disagreement is a finding for the human to interpret, not a harness failure by itself. The frozen predictions are not edited.
