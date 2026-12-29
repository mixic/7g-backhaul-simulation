# Cross-kernel comparison

- Left: `validation/round2/results`
- Right: `results/native-6.8.0-155-generic/round2`
- Observation keys: 5800
- Differing keys: 343
- Missing keys: 0

## Verdicts by case

| Prediction | Case | Left | Right | Agree |
|---|---|---|---|---|
| P13 | P13a | CONFIRMED | CONFIRMED | yes |
| P13 | P13b | CONFIRMED | CONFIRMED | yes |
| P13 | P13c | CONFIRMED | CONFIRMED | yes |
| P13 | P13d | CONFIRMED | CONFIRMED | yes |
| P13 | P13e | CONFIRMED | CONFIRMED | yes |
| P13 | P13f | CONFIRMED | CONFIRMED | yes |
| P13 | P13g | CONFIRMED | CONFIRMED | yes |
| P13 | P13h_esp | CONFIRMED | CONFIRMED | yes |
| P13 | P13h_ipip | CONFIRMED | CONFIRMED | yes |
| P13 | P13h_wg | CONFIRMED | CONFIRMED | yes |
| P14 | P14a | CONFIRMED | CONFIRMED | yes |
| P14 | P14b | CONFIRMED | CONFIRMED | yes |
| P14 | P14c | CONFIRMED | CONFIRMED | yes |
| P14 | P14d | CONFIRMED | CONFIRMED | yes |
| P15 | P15a | CONFIRMED | CONFIRMED | yes |
| P15 | P15b | CONFIRMED | CONFIRMED | yes |
| P16 | P16a | CONFIRMED | CONFIRMED | yes |
| P16 | P16b | CONFIRMED | CONFIRMED | yes |
| P16 | P16c | CONFIRMED | CONFIRMED | yes |
| P16 | P16d | REFUTED | REFUTED | yes |

## Observation differences

| Scenario | Policy | Seed | Metric | Left | Right | Unit |
|---|---|---|---|---:|---:|---|
| P14 | P14a | 0 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 1 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 10 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 11 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 12 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 13 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 14 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 15 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 16 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 17 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 18 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 19 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 2 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 3 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 4 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 5 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 6 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 7 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 8 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14a | 9 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 0 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 1 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 10 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 11 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 12 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 13 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 14 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 15 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 16 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 17 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 18 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 19 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 2 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 3 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 4 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 5 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 6 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 7 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 8 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14b | 9 | ct_esp_entries_after | 1.0 | 0.0 | count |
| P14 | P14c | 0 | outer_sport_client2 | 36731.0 | 25481.0 | count |
| P14 | P14c | 1 | outer_sport_client2 | 64367.0 | 35816.0 | count |
| P14 | P14c | 10 | outer_sport_client2 | 1496.0 | 16095.0 | count |
| P14 | P14c | 11 | outer_sport_client2 | 56363.0 | 34324.0 | count |
| P14 | P14c | 12 | outer_sport_client2 | 50791.0 | 30739.0 | count |
| P14 | P14c | 13 | outer_sport_client2 | 48414.0 | 36083.0 | count |
| P14 | P14c | 14 | outer_sport_client2 | 5867.0 | 51623.0 | count |
| P14 | P14c | 15 | outer_sport_client2 | 44066.0 | 45992.0 | count |
| P14 | P14c | 16 | outer_sport_client2 | 47860.0 | 20233.0 | count |
| P14 | P14c | 17 | outer_sport_client2 | 64424.0 | 52918.0 | count |
| P14 | P14c | 18 | outer_sport_client2 | 23027.0 | 8259.0 | count |
| P14 | P14c | 19 | outer_sport_client2 | 14041.0 | 64090.0 | count |
| P14 | P14c | 2 | outer_sport_client2 | 23474.0 | 8916.0 | count |
| P14 | P14c | 3 | outer_sport_client2 | 6324.0 | 1257.0 | count |
| P14 | P14c | 4 | outer_sport_client2 | 19789.0 | 54154.0 | count |
| P14 | P14c | 5 | outer_sport_client2 | 13848.0 | 9403.0 | count |
| P14 | P14c | 6 | outer_sport_client2 | 32679.0 | 5961.0 | count |
| P14 | P14c | 7 | outer_sport_client2 | 33798.0 | 19630.0 | count |
| P14 | P14c | 8 | outer_sport_client2 | 52525.0 | 44654.0 | count |
| P14 | P14c | 9 | outer_sport_client2 | 25982.0 | 38617.0 | count |
| P15 | P15_EtoF | 0 | delivered_datagrams | 450.0 | 452.0 | count |
| P15 | P15_EtoF | 0 | delivery_percent | 90.0 | 90.4 | percent |
| P15 | P15_EtoF | 0 | reassembled_payloads | 450.0 | 452.0 | count |
| P15 | P15_EtoF | 1 | delivered_datagrams | 454.0 | 453.0 | count |
| P15 | P15_EtoF | 1 | delivery_percent | 90.8 | 90.6 | percent |
| P15 | P15_EtoF | 1 | reassembled_payloads | 454.0 | 453.0 | count |
| P15 | P15_EtoF | 10 | delivered_datagrams | 456.0 | 453.0 | count |
| P15 | P15_EtoF | 10 | delivery_percent | 91.2 | 90.6 | percent |
| P15 | P15_EtoF | 10 | reassembled_payloads | 456.0 | 453.0 | count |
| P15 | P15_EtoF | 11 | delivered_datagrams | 443.0 | 456.0 | count |
| P15 | P15_EtoF | 11 | delivery_percent | 88.6 | 91.2 | percent |
| P15 | P15_EtoF | 11 | reassembled_payloads | 443.0 | 456.0 | count |
| P15 | P15_EtoF | 12 | delivered_datagrams | 458.0 | 455.0 | count |
| P15 | P15_EtoF | 12 | delivery_percent | 91.6 | 91.0 | percent |
| P15 | P15_EtoF | 12 | reassembled_payloads | 458.0 | 455.0 | count |
| P15 | P15_EtoF | 13 | delivered_datagrams | 459.0 | 444.0 | count |
| P15 | P15_EtoF | 13 | delivery_percent | 91.8 | 88.8 | percent |
| P15 | P15_EtoF | 13 | reassembled_payloads | 459.0 | 444.0 | count |
| P15 | P15_EtoF | 14 | delivered_datagrams | 444.0 | 447.0 | count |
| P15 | P15_EtoF | 14 | delivery_percent | 88.8 | 89.4 | percent |
| P15 | P15_EtoF | 14 | reassembled_payloads | 444.0 | 447.0 | count |
| P15 | P15_EtoF | 15 | delivered_datagrams | 447.0 | 452.0 | count |
| P15 | P15_EtoF | 15 | delivery_percent | 89.4 | 90.4 | percent |
| P15 | P15_EtoF | 15 | reassembled_payloads | 447.0 | 452.0 | count |
| P15 | P15_EtoF | 16 | delivered_datagrams | 451.0 | 456.0 | count |
| P15 | P15_EtoF | 16 | delivery_percent | 90.2 | 91.2 | percent |
| P15 | P15_EtoF | 16 | reassembled_payloads | 451.0 | 456.0 | count |
| P15 | P15_EtoF | 17 | delivered_datagrams | 447.0 | 443.0 | count |
| P15 | P15_EtoF | 17 | delivery_percent | 89.4 | 88.6 | percent |
| P15 | P15_EtoF | 17 | reassembled_payloads | 447.0 | 443.0 | count |
| P15 | P15_EtoF | 18 | delivered_datagrams | 446.0 | 447.0 | count |
| P15 | P15_EtoF | 18 | delivery_percent | 89.2 | 89.4 | percent |
| P15 | P15_EtoF | 18 | reassembled_payloads | 446.0 | 447.0 | count |
| P15 | P15_EtoF | 19 | delivered_datagrams | 457.0 | 442.0 | count |
| P15 | P15_EtoF | 19 | delivery_percent | 91.4 | 88.4 | percent |
| P15 | P15_EtoF | 19 | reassembled_payloads | 457.0 | 442.0 | count |
| P15 | P15_EtoF | 2 | delivered_datagrams | 439.0 | 454.0 | count |
| P15 | P15_EtoF | 2 | delivery_percent | 87.8 | 90.8 | percent |
| P15 | P15_EtoF | 2 | reassembled_payloads | 439.0 | 454.0 | count |
| P15 | P15_EtoF | 3 | delivered_datagrams | 451.0 | 454.0 | count |
| P15 | P15_EtoF | 3 | delivery_percent | 90.2 | 90.8 | percent |
| P15 | P15_EtoF | 3 | reassembled_payloads | 451.0 | 454.0 | count |
| P15 | P15_EtoF | 4 | delivered_datagrams | 441.0 | 440.0 | count |
| P15 | P15_EtoF | 4 | delivery_percent | 88.2 | 88.0 | percent |
| P15 | P15_EtoF | 4 | reassembled_payloads | 441.0 | 440.0 | count |
| P15 | P15_EtoF | 5 | delivered_datagrams | 450.0 | 458.0 | count |
| P15 | P15_EtoF | 5 | delivery_percent | 90.0 | 91.6 | percent |
| P15 | P15_EtoF | 5 | reassembled_payloads | 450.0 | 458.0 | count |
| P15 | P15_EtoF | 6 | delivered_datagrams | 446.0 | 453.0 | count |
| P15 | P15_EtoF | 6 | delivery_percent | 89.2 | 90.6 | percent |
| P15 | P15_EtoF | 6 | reassembled_payloads | 446.0 | 453.0 | count |
| P15 | P15_EtoF | 7 | delivered_datagrams | 442.0 | 445.0 | count |
| P15 | P15_EtoF | 7 | delivery_percent | 88.4 | 89.0 | percent |
| P15 | P15_EtoF | 7 | reassembled_payloads | 442.0 | 445.0 | count |
| P15 | P15_EtoF | 8 | delivered_datagrams | 464.0 | 450.0 | count |
| P15 | P15_EtoF | 8 | delivery_percent | 92.8 | 90.0 | percent |
| P15 | P15_EtoF | 8 | reassembled_payloads | 464.0 | 450.0 | count |
| P15 | P15_EtoF | 9 | delivered_datagrams | 458.0 | 443.0 | count |
| P15 | P15_EtoF | 9 | delivery_percent | 91.6 | 88.6 | percent |
| P15 | P15_EtoF | 9 | reassembled_payloads | 458.0 | 443.0 | count |
| P15 | P15_FtoE | 0 | delivered_datagrams | 452.0 | 457.0 | count |
| P15 | P15_FtoE | 0 | delivery_percent | 90.4 | 91.4 | percent |
| P15 | P15_FtoE | 0 | reassembled_payloads | 452.0 | 457.0 | count |
| P15 | P15_FtoE | 1 | delivered_datagrams | 452.0 | 451.0 | count |
| P15 | P15_FtoE | 1 | delivery_percent | 90.4 | 90.2 | percent |
| P15 | P15_FtoE | 1 | reassembled_payloads | 452.0 | 451.0 | count |
| P15 | P15_FtoE | 10 | delivered_datagrams | 451.0 | 457.0 | count |
| P15 | P15_FtoE | 10 | delivery_percent | 90.2 | 91.4 | percent |
| P15 | P15_FtoE | 10 | reassembled_payloads | 451.0 | 457.0 | count |
| P15 | P15_FtoE | 11 | delivered_datagrams | 457.0 | 451.0 | count |
| P15 | P15_FtoE | 11 | delivery_percent | 91.4 | 90.2 | percent |
| P15 | P15_FtoE | 11 | reassembled_payloads | 457.0 | 451.0 | count |
| P15 | P15_FtoE | 12 | delivered_datagrams | 444.0 | 452.0 | count |
| P15 | P15_FtoE | 12 | delivery_percent | 88.8 | 90.4 | percent |
| P15 | P15_FtoE | 12 | reassembled_payloads | 444.0 | 452.0 | count |
| P15 | P15_FtoE | 13 | delivered_datagrams | 456.0 | 454.0 | count |
| P15 | P15_FtoE | 13 | delivery_percent | 91.2 | 90.8 | percent |
| P15 | P15_FtoE | 13 | reassembled_payloads | 456.0 | 454.0 | count |
| P15 | P15_FtoE | 14 | delivered_datagrams | 457.0 | 459.0 | count |
| P15 | P15_FtoE | 14 | delivery_percent | 91.4 | 91.8 | percent |
| P15 | P15_FtoE | 14 | reassembled_payloads | 457.0 | 459.0 | count |
| P15 | P15_FtoE | 15 | delivered_datagrams | 442.0 | 438.0 | count |
| P15 | P15_FtoE | 15 | delivery_percent | 88.4 | 87.6 | percent |
| P15 | P15_FtoE | 15 | reassembled_payloads | 442.0 | 438.0 | count |
| P15 | P15_FtoE | 16 | delivered_datagrams | 455.0 | 453.0 | count |
| P15 | P15_FtoE | 16 | delivery_percent | 91.0 | 90.6 | percent |
| P15 | P15_FtoE | 16 | reassembled_payloads | 455.0 | 453.0 | count |
| P15 | P15_FtoE | 17 | delivered_datagrams | 449.0 | 454.0 | count |
| P15 | P15_FtoE | 17 | delivery_percent | 89.8 | 90.8 | percent |
| P15 | P15_FtoE | 17 | reassembled_payloads | 449.0 | 454.0 | count |
| P15 | P15_FtoE | 18 | delivered_datagrams | 448.0 | 443.0 | count |
| P15 | P15_FtoE | 18 | delivery_percent | 89.6 | 88.6 | percent |
| P15 | P15_FtoE | 18 | reassembled_payloads | 448.0 | 443.0 | count |
| P15 | P15_FtoE | 19 | delivered_datagrams | 465.0 | 455.0 | count |
| P15 | P15_FtoE | 19 | delivery_percent | 93.0 | 91.0 | percent |
| P15 | P15_FtoE | 19 | reassembled_payloads | 465.0 | 455.0 | count |
| P15 | P15_FtoE | 2 | delivered_datagrams | 447.0 | 455.0 | count |
| P15 | P15_FtoE | 2 | delivery_percent | 89.4 | 91.0 | percent |
| P15 | P15_FtoE | 2 | reassembled_payloads | 447.0 | 455.0 | count |
| P15 | P15_FtoE | 3 | delivered_datagrams | 444.0 | 446.0 | count |
| P15 | P15_FtoE | 3 | delivery_percent | 88.8 | 89.2 | percent |
| P15 | P15_FtoE | 3 | reassembled_payloads | 444.0 | 446.0 | count |
| P15 | P15_FtoE | 4 | delivered_datagrams | 452.0 | 447.0 | count |
| P15 | P15_FtoE | 4 | delivery_percent | 90.4 | 89.4 | percent |
| P15 | P15_FtoE | 4 | reassembled_payloads | 452.0 | 447.0 | count |
| P15 | P15_FtoE | 5 | delivered_datagrams | 443.0 | 456.0 | count |
| P15 | P15_FtoE | 5 | delivery_percent | 88.6 | 91.2 | percent |
| P15 | P15_FtoE | 5 | reassembled_payloads | 443.0 | 456.0 | count |
| P15 | P15_FtoE | 6 | delivered_datagrams | 451.0 | 453.0 | count |
| P15 | P15_FtoE | 6 | delivery_percent | 90.2 | 90.6 | percent |
| P15 | P15_FtoE | 6 | reassembled_payloads | 451.0 | 453.0 | count |
| P15 | P15_FtoE | 7 | delivered_datagrams | 459.0 | 455.0 | count |
| P15 | P15_FtoE | 7 | delivery_percent | 91.8 | 91.0 | percent |
| P15 | P15_FtoE | 7 | reassembled_payloads | 459.0 | 455.0 | count |
| P15 | P15_FtoE | 8 | delivered_datagrams | 457.0 | 458.0 | count |
| P15 | P15_FtoE | 8 | delivery_percent | 91.4 | 91.6 | percent |
| P15 | P15_FtoE | 8 | reassembled_payloads | 457.0 | 458.0 | count |
| P16 | P16a | 0 | delivered_datagrams | 521.0 | 529.0 | count |
| P16 | P16a | 0 | reference_accepted | 521.0 | 529.0 | count |
| P16 | P16a | 0 | reorder_depth | 1998.0 | 1999.0 | count |
| P16 | P16a | 0 | seq_error_delta | 1479.0 | 1471.0 | count |
| P16 | P16a | 1 | delivered_datagrams | 523.0 | 525.0 | count |
| P16 | P16a | 1 | reference_accepted | 523.0 | 525.0 | count |
| P16 | P16a | 1 | reorder_depth | 1997.0 | 1999.0 | count |
| P16 | P16a | 1 | seq_error_delta | 1477.0 | 1475.0 | count |
| P16 | P16a | 10 | delivered_datagrams | 495.0 | 541.0 | count |
| P16 | P16a | 10 | reference_accepted | 495.0 | 541.0 | count |
| P16 | P16a | 10 | reorder_depth | 1997.0 | 1993.0 | count |
| P16 | P16a | 10 | seq_error_delta | 1505.0 | 1459.0 | count |
| P16 | P16a | 11 | delivered_datagrams | 476.0 | 531.0 | count |
| P16 | P16a | 11 | reference_accepted | 476.0 | 531.0 | count |
| P16 | P16a | 11 | reorder_depth | 1999.0 | 1998.0 | count |
| P16 | P16a | 11 | seq_error_delta | 1524.0 | 1469.0 | count |
| P16 | P16a | 12 | delivered_datagrams | 533.0 | 507.0 | count |
| P16 | P16a | 12 | reference_accepted | 533.0 | 507.0 | count |
| P16 | P16a | 12 | reorder_depth | 1996.0 | 1999.0 | count |
| P16 | P16a | 12 | seq_error_delta | 1467.0 | 1493.0 | count |
| P16 | P16a | 13 | delivered_datagrams | 515.0 | 536.0 | count |
| P16 | P16a | 13 | reference_accepted | 515.0 | 536.0 | count |
| P16 | P16a | 13 | reorder_depth | 1996.0 | 1994.0 | count |
| P16 | P16a | 13 | seq_error_delta | 1485.0 | 1464.0 | count |
| P16 | P16a | 14 | delivered_datagrams | 523.0 | 513.0 | count |
| P16 | P16a | 14 | reference_accepted | 523.0 | 513.0 | count |
| P16 | P16a | 14 | reorder_depth | 1994.0 | 1997.0 | count |
| P16 | P16a | 14 | seq_error_delta | 1477.0 | 1487.0 | count |
| P16 | P16a | 15 | delivered_datagrams | 531.0 | 543.0 | count |
| P16 | P16a | 15 | reference_accepted | 531.0 | 543.0 | count |
| P16 | P16a | 15 | reorder_depth | 1999.0 | 1998.0 | count |
| P16 | P16a | 15 | seq_error_delta | 1469.0 | 1457.0 | count |
| P16 | P16a | 16 | delivered_datagrams | 528.0 | 562.0 | count |
| P16 | P16a | 16 | reference_accepted | 528.0 | 562.0 | count |
| P16 | P16a | 16 | reorder_depth | 1998.0 | 1996.0 | count |
| P16 | P16a | 16 | seq_error_delta | 1472.0 | 1438.0 | count |
| P16 | P16a | 17 | delivered_datagrams | 534.0 | 552.0 | count |
| P16 | P16a | 17 | reference_accepted | 534.0 | 552.0 | count |
| P16 | P16a | 17 | seq_error_delta | 1466.0 | 1448.0 | count |
| P16 | P16a | 18 | reorder_depth | 1994.0 | 1998.0 | count |
| P16 | P16a | 19 | delivered_datagrams | 522.0 | 558.0 | count |
| P16 | P16a | 19 | reference_accepted | 522.0 | 558.0 | count |
| P16 | P16a | 19 | reorder_depth | 1993.0 | 1994.0 | count |
| P16 | P16a | 19 | seq_error_delta | 1478.0 | 1442.0 | count |
| P16 | P16a | 2 | delivered_datagrams | 528.0 | 490.0 | count |
| P16 | P16a | 2 | reference_accepted | 528.0 | 490.0 | count |
| P16 | P16a | 2 | reorder_depth | 1995.0 | 1998.0 | count |
| P16 | P16a | 2 | seq_error_delta | 1472.0 | 1510.0 | count |
| P16 | P16a | 3 | delivered_datagrams | 565.0 | 552.0 | count |
| P16 | P16a | 3 | reference_accepted | 565.0 | 552.0 | count |
| P16 | P16a | 3 | reorder_depth | 1996.0 | 1993.0 | count |
| P16 | P16a | 3 | seq_error_delta | 1435.0 | 1448.0 | count |
| P16 | P16a | 4 | delivered_datagrams | 520.0 | 549.0 | count |
| P16 | P16a | 4 | reference_accepted | 520.0 | 549.0 | count |
| P16 | P16a | 4 | reorder_depth | 1999.0 | 1998.0 | count |
| P16 | P16a | 4 | seq_error_delta | 1480.0 | 1451.0 | count |
| P16 | P16a | 5 | delivered_datagrams | 555.0 | 512.0 | count |
| P16 | P16a | 5 | reference_accepted | 555.0 | 512.0 | count |
| P16 | P16a | 5 | reorder_depth | 1999.0 | 1986.0 | count |
| P16 | P16a | 5 | seq_error_delta | 1445.0 | 1488.0 | count |
| P16 | P16a | 6 | delivered_datagrams | 532.0 | 519.0 | count |
| P16 | P16a | 6 | reference_accepted | 532.0 | 519.0 | count |
| P16 | P16a | 6 | reorder_depth | 1998.0 | 1999.0 | count |
| P16 | P16a | 6 | seq_error_delta | 1468.0 | 1481.0 | count |
| P16 | P16a | 7 | delivered_datagrams | 559.0 | 560.0 | count |
| P16 | P16a | 7 | reference_accepted | 559.0 | 560.0 | count |
| P16 | P16a | 7 | reorder_depth | 1996.0 | 1987.0 | count |
| P16 | P16a | 7 | seq_error_delta | 1441.0 | 1440.0 | count |
| P16 | P16a | 8 | delivered_datagrams | 519.0 | 510.0 | count |
| P16 | P16a | 8 | reference_accepted | 519.0 | 510.0 | count |
| P16 | P16a | 8 | reorder_depth | 1992.0 | 1998.0 | count |
| P16 | P16a | 8 | seq_error_delta | 1481.0 | 1490.0 | count |
| P16 | P16a | 9 | delivered_datagrams | 534.0 | 523.0 | count |
| P16 | P16a | 9 | reference_accepted | 534.0 | 523.0 | count |
| P16 | P16a | 9 | reorder_depth | 1999.0 | 1997.0 | count |
| P16 | P16a | 9 | seq_error_delta | 1466.0 | 1477.0 | count |
| P16 | P16c | 0 | reorder_depth | 1999.0 | 1991.0 | count |
| P16 | P16c | 1 | reorder_depth | 1986.0 | 1998.0 | count |
| P16 | P16c | 10 | reorder_depth | 1996.0 | 1993.0 | count |
| P16 | P16c | 11 | reorder_depth | 1995.0 | 1992.0 | count |
| P16 | P16c | 12 | reorder_depth | 1997.0 | 1996.0 | count |
| P16 | P16c | 13 | reorder_depth | 1986.0 | 1996.0 | count |
| P16 | P16c | 14 | reorder_depth | 1995.0 | 1997.0 | count |
| P16 | P16c | 16 | reorder_depth | 1997.0 | 1974.0 | count |
| P16 | P16c | 17 | reorder_depth | 1997.0 | 1987.0 | count |
| P16 | P16c | 18 | reorder_depth | 1999.0 | 1997.0 | count |
| P16 | P16c | 19 | reorder_depth | 1997.0 | 1999.0 | count |
| P16 | P16c | 3 | reorder_depth | 1997.0 | 1996.0 | count |
| P16 | P16c | 4 | reorder_depth | 1987.0 | 1997.0 | count |
| P16 | P16c | 5 | reorder_depth | 1999.0 | 1981.0 | count |
| P16 | P16c | 6 | reorder_depth | 1985.0 | 1998.0 | count |
| P16 | P16c | 8 | reorder_depth | 1997.0 | 1996.0 | count |
| P16 | P16d | 0 | delivered_datagrams | 687.0 | 684.0 | count |
| P16 | P16d | 0 | reference_accepted | 687.0 | 684.0 | count |
| P16 | P16d | 0 | reorder_depth | 1999.0 | 1989.0 | count |
| P16 | P16d | 0 | seq_error_delta | 1313.0 | 1316.0 | count |
| P16 | P16d | 1 | delivered_datagrams | 673.0 | 711.0 | count |
| P16 | P16d | 1 | reference_accepted | 673.0 | 711.0 | count |
| P16 | P16d | 1 | reorder_depth | 1996.0 | 1986.0 | count |
| P16 | P16d | 1 | seq_error_delta | 1327.0 | 1289.0 | count |
| P16 | P16d | 10 | delivered_datagrams | 696.0 | 677.0 | count |
| P16 | P16d | 10 | reference_accepted | 696.0 | 677.0 | count |
| P16 | P16d | 10 | seq_error_delta | 1304.0 | 1323.0 | count |
| P16 | P16d | 11 | delivered_datagrams | 714.0 | 649.0 | count |
| P16 | P16d | 11 | reference_accepted | 714.0 | 649.0 | count |
| P16 | P16d | 11 | reorder_depth | 1995.0 | 1999.0 | count |
| P16 | P16d | 11 | seq_error_delta | 1286.0 | 1351.0 | count |
| P16 | P16d | 12 | delivered_datagrams | 701.0 | 708.0 | count |
| P16 | P16d | 12 | reference_accepted | 701.0 | 708.0 | count |
| P16 | P16d | 12 | reorder_depth | 1996.0 | 1999.0 | count |
| P16 | P16d | 12 | seq_error_delta | 1299.0 | 1292.0 | count |
| P16 | P16d | 13 | delivered_datagrams | 714.0 | 686.0 | count |
| P16 | P16d | 13 | reference_accepted | 714.0 | 686.0 | count |
| P16 | P16d | 13 | reorder_depth | 1998.0 | 1994.0 | count |
| P16 | P16d | 13 | seq_error_delta | 1286.0 | 1314.0 | count |
| P16 | P16d | 14 | delivered_datagrams | 697.0 | 708.0 | count |
| P16 | P16d | 14 | reference_accepted | 697.0 | 708.0 | count |
| P16 | P16d | 14 | reorder_depth | 1998.0 | 1999.0 | count |
| P16 | P16d | 14 | seq_error_delta | 1303.0 | 1292.0 | count |
| P16 | P16d | 15 | delivered_datagrams | 675.0 | 719.0 | count |
| P16 | P16d | 15 | reference_accepted | 675.0 | 719.0 | count |
| P16 | P16d | 15 | reorder_depth | 1996.0 | 1999.0 | count |
| P16 | P16d | 15 | seq_error_delta | 1325.0 | 1281.0 | count |
| P16 | P16d | 16 | delivered_datagrams | 717.0 | 729.0 | count |
| P16 | P16d | 16 | reference_accepted | 717.0 | 729.0 | count |
| P16 | P16d | 16 | seq_error_delta | 1283.0 | 1271.0 | count |
| P16 | P16d | 17 | delivered_datagrams | 690.0 | 675.0 | count |
| P16 | P16d | 17 | reference_accepted | 690.0 | 675.0 | count |
| P16 | P16d | 17 | reorder_depth | 1999.0 | 1993.0 | count |
| P16 | P16d | 17 | seq_error_delta | 1310.0 | 1325.0 | count |
| P16 | P16d | 18 | delivered_datagrams | 700.0 | 707.0 | count |
| P16 | P16d | 18 | reference_accepted | 700.0 | 707.0 | count |
| P16 | P16d | 18 | seq_error_delta | 1300.0 | 1293.0 | count |
| P16 | P16d | 19 | delivered_datagrams | 687.0 | 706.0 | count |
| P16 | P16d | 19 | reference_accepted | 687.0 | 706.0 | count |
| P16 | P16d | 19 | seq_error_delta | 1313.0 | 1294.0 | count |
| P16 | P16d | 2 | delivered_datagrams | 677.0 | 687.0 | count |
| P16 | P16d | 2 | reference_accepted | 677.0 | 687.0 | count |
| P16 | P16d | 2 | seq_error_delta | 1323.0 | 1313.0 | count |
| P16 | P16d | 3 | delivered_datagrams | 696.0 | 712.0 | count |
| P16 | P16d | 3 | reference_accepted | 696.0 | 712.0 | count |
| P16 | P16d | 3 | reorder_depth | 1993.0 | 1997.0 | count |
| P16 | P16d | 3 | seq_error_delta | 1304.0 | 1288.0 | count |
| P16 | P16d | 4 | delivered_datagrams | 712.0 | 693.0 | count |
| P16 | P16d | 4 | reference_accepted | 712.0 | 693.0 | count |
| P16 | P16d | 4 | reorder_depth | 1997.0 | 1998.0 | count |
| P16 | P16d | 4 | seq_error_delta | 1288.0 | 1307.0 | count |
| P16 | P16d | 5 | delivered_datagrams | 707.0 | 719.0 | count |
| P16 | P16d | 5 | reference_accepted | 707.0 | 719.0 | count |
| P16 | P16d | 5 | reorder_depth | 1997.0 | 1983.0 | count |
| P16 | P16d | 5 | seq_error_delta | 1293.0 | 1281.0 | count |
| P16 | P16d | 6 | delivered_datagrams | 697.0 | 732.0 | count |
| P16 | P16d | 6 | reference_accepted | 697.0 | 732.0 | count |
| P16 | P16d | 6 | reorder_depth | 1995.0 | 1998.0 | count |
| P16 | P16d | 6 | seq_error_delta | 1303.0 | 1268.0 | count |
| P16 | P16d | 7 | delivered_datagrams | 678.0 | 668.0 | count |
| P16 | P16d | 7 | reference_accepted | 678.0 | 668.0 | count |
| P16 | P16d | 7 | seq_error_delta | 1322.0 | 1332.0 | count |
| P16 | P16d | 8 | delivered_datagrams | 676.0 | 721.0 | count |
| P16 | P16d | 8 | reference_accepted | 676.0 | 721.0 | count |
| P16 | P16d | 8 | reorder_depth | 1994.0 | 1997.0 | count |
| P16 | P16d | 8 | seq_error_delta | 1324.0 | 1279.0 | count |
| P16 | P16d | 9 | delivered_datagrams | 681.0 | 687.0 | count |
| P16 | P16d | 9 | reference_accepted | 681.0 | 687.0 | count |
| P16 | P16d | 9 | reorder_depth | 1998.0 | 1992.0 | count |
| P16 | P16d | 9 | seq_error_delta | 1319.0 | 1313.0 | count |

A verdict disagreement is a finding for the human to interpret, not a harness failure by itself. The frozen predictions are not edited.
