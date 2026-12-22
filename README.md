# Traffic Light Control with Reinforcement Learning

**When is it worth interrupting a green light?** Every change costs four seconds of service. Wait too long and the other queue grows. This Python lab lets you replay the same arrivals with six different answers to that question.

![Mean wait, longest waits and the Q-learning training curve](results/comparison.svg)

[Run the dashboard](#replay-a-junction) · [Read the benchmark](#which-controller-worked-best) · [Explore the raw trials](results/trials.csv)

## Replay a junction

Use Python 3.11 with Tkinter for the dashboard. Everything runs on the standard library. Three trained tables are included. From the repository directory run

```bash
python simulator.py
```

1. Keep **Reversal**, **Q-wait** and seed **10000**. Press **Start**. At 150 seconds, the heavier demand shifts from north–south to east–west.
2. Press **Pause** and **Step 1s** to inspect a signal change. The selected action applies to a five-second interval. The dashboard shows both Q estimates when the learner has a choice.
3. Change the controller to **Fixed** or **Queue**. The clock resets and the arrivals stay identical for the same scenario and seed.
4. The mint line tracks the total queue. The gold line shows fixed-time control on the same trace. Lines overlap when the results match.

The animation replays computed one-second snapshots. Cars are illustrative, with up to eight queue positions visible per lane. The counters include everyone. Speed changes playback only.

## Which controller worked best?

For each of five scenarios, all six controllers faced the same 20 test traces. Each trace started empty and ran for 300 seconds. The table averages 100 episodes per controller, giving each episode equal weight.

| Controller | Wait per arrival (s) ↓ | Longest wait (s) ↓ | Passed ↑ | Left waiting ↓ | Switches |
|---|---:|---:|---:|---:|---:|
| Random | 23.96 | 80.08 | 301.90 | 35.37 | 15.40 |
| Fixed | 21.63 | 64.80 | 312.96 | 24.31 | 8.00 |
| Queue | 14.49 | **44.65** | 325.20 | 12.07 | 17.00 |
| Q-wait | **12.47** | 50.54 | 328.19 | 9.08 | 12.87 |
| Q-queue | 12.68 | 51.36 | **328.29** | **8.98** | 12.90 |
| Q-combined | 12.76 | 53.39 | 327.90 | 9.37 | 12.48 |

**Q-wait reduced mean wait by about 42% versus Fixed** in this simulation. Queue had the lowest average of the episode maxima. Under unbalanced demand, for example, Q-wait cut mean wait from 12.27 to 9.83 seconds compared with Queue, but the average longest wait rose from 37.30 to 52.45 seconds. A driver on a quiet approach can experience a very different result from the average driver.

[Scenario breakdown](results/summary.csv) · [Comparison script](main.py) · [Reproduction test](test_results.py)

## What happens each second?

The [generator](arrivals.py) draws independent Poisson counts per approach. Rates are vehicles per second in north, south, east, west order.

| Scenario | Demand |
|---|---|
| Balanced | 0.30 on every approach |
| Unbalanced | 0.54, 0.47, 0.13, 0.10 |
| Rush hour | 0.15 on each approach, rising to 0.46 during the middle half |
| Surge | 0.15 everywhere except east, which rises to 0.90 from 40% to 60% of the episode |
| Reversal | Unbalanced rates with the two direction pairs exchanged halfway through |

The [environment](environment.py) adds arrivals to FIFO queues, serves up to one vehicle per green approach and charges every remaining vehicle one second of waiting. A car arriving on an empty green approach can pass immediately.

Green lasts between 10 and 60 seconds. Switching takes three seconds of yellow and one second of all red. Neither serves traffic. The controller acts every five seconds, so the environment can force a change between decisions at the maximum. Fixed requests a switch at the first eligible decision at or after 30 seconds of green. Queue switches when the opposing pair has more cars. Random samples legal actions.

## How the learner makes a choice

The [Q table](agent.py) groups the current pair and opposing pair separately into queue bins of 0, 1–3, 4–7, 8–12, 13–20 and 21+. It includes elapsed green in five-second buckets capped at 30 seconds, a maximum-green flag and remaining clearance. Rotating the junction preserves this representation. Grouping loses information about individual lanes and exact queue lengths.

Each update moves the chosen value 15% toward the immediate reward plus 90% of the best legal next value. At the episode boundary only the immediate reward counts. Unseen values start at zero. Greedy ties favor the first legal action.

| Training log | Reward per decision |
|---|---|
| [Q-wait](results/wait.csv) | Negative vehicle-seconds accumulated over the interval |
| [Q-queue](results/queue.csv) | Negative queue size at the end of the interval |
| [Q-combined](results/combined.csv) | Q-wait reward minus 10 per switch and the sum of the four oldest queued vehicles’ waiting seconds above 30, one per nonempty approach |

The [trainer](training.py) cycles through all five scenarios for 1,500 episodes per reward, with arrival seeds 0–1499 and exploration decreasing from 100% to 5%. Evaluation uses seeds 10000–10019, frozen tables and a common negative waiting cost for all controllers. The reward columns in the three training logs use different units.

## Reproduce the experiment

```bash
python arrivals.py
python environment.py
python -m unittest -v
python main.py
python visualize.py
python -m unittest -v
```

The first two commands print sample counts and a short demo. The tests include a replay of all 600 saved trials. The next two scripts replace the trained JSON tables, CSVs and SVG. The final test checks the regenerated results. All these commands work without a display.

**Reading the metrics.** Wait per arrival divides all vehicle-seconds by arrivals. A vehicle still queued at 300 seconds contributes only the time observed so far. Longest wait includes those unfinished trips. Queue and peak refer to total waiting vehicles across all four approaches. Gap is the difference between the highest and lowest lane mean waits among lanes with arrivals.

**Scope.** This is a single-junction teaching model with straight movements, unlimited queue storage and simplified service. It omits turns, pedestrians, downstream congestion and real vehicle dynamics. Timings are illustrative. Results describe one training run per reward and do not establish real-world performance or safe signal timings.
