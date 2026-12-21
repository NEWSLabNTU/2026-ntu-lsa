# Control testing: the first supervised autonomous drive

The procedure for a supervised drive in the Ming-Da basement, with a driver aboard.
It was written before the first run of 2026-10-28; a complete autonomous lap followed
on 2026-11-10. Steps still marked *unverified* come from reading the code. Open work:
[driving stack and safety](https://github.com/NEWSLabNTU/2026-ntu-lsa/issues/33), [the Ming-Da site](https://github.com/NEWSLabNTU/2026-ntu-lsa/issues/34).

## Roles

- **Driver**, in the seat, hands near the wheel, foot near the brake, and the one
  person who puts the cart in AUTO and takes it out: **brake pedal held, then the
  dashboard AUTO button**, both ways. Nothing over CAN changes the VCU's mode, so
  no one at a keyboard can. Any subsystem switched back to manual breaks the
  VCU's unanimity and the interface goes idle: that is the override.
- **Operator**, at the master, runs the stack and the engage call and watches the
  mode strip at `http://localhost:8080/`.

## Before the day

1. The VCU is back and `VCU_EXPECTED=1 scripts/check/vehicle.sh` passes.
2. The VCU accepts command frames with checksum 0. Answered yes on
   2026-10-22; if the VCU firmware changes, ask again, because a cart that
   ignores every command makes nothing else here mean anything.
3. The drivable lanelet exists in `data/basement-indoor/lanelet2_map.osm`
  .
4. The planning simulator scenario on that map passes route, engage and MRM stop
  .

## Pre-drive checks, cart stationary

`just can vcu-status` on the master shows, receive only, what the VCU reports and
what the interface sends (modes, estop, error codes, tire angle, gear, speed),
which is the quickest way to answer "does the VCU agree" at any step below.

1. Physical e-stop: locate it, press it, confirm the VCU reports it
   (the interface logs the hardware e-stop as a safety brake; `vcu-status`
   shows `estop=Pressed`).
2. Steering sign: with the interface running, put the cart in AUTO
   (brake held + dashboard button), stationary, and with the keyboard controller
   command left: the wheels and the steering wheel turn left. The EPS follows
   commands only in AUTO, so in manual this check shows nothing. Passed on
   2026-10-22 (+5 deg left went out as -4.98 deg to the VCU). Do not read the
   angle off `/vehicle/status/steering_status`: the VCU's tire-angle report is
   frozen in manual and reads 0 for left turns (vendor issue), so watch the
   wheels.
3. Speed report: push the cart a metre, `ros2 topic echo
   /vehicle/status/velocity_status` shows a positive speed, and a negative one
   in reverse.

## Bring-up

```bash
just up @mingda-loop
```

This is `just up` with `config/launch/mingda-loop.args`: the board initializer, the Ming-Da map, no GNSS,
perception off and planning defaulting to 2.0 m/s, with lower limits in the lanes. **With perception off there
is no obstacle detection.** The driver is the obstacle detector.

Then:

1. Drive the cart manually until the board is in view and stop. The detector
   seeds `/localization/initialize`; `golfcart_tools check_ndt_activated`
   reports when NDT is tracking.
2. In RViz on the master, confirm the scan overlays the map.
3. Before the first route, check that the lane departure checker is listening
   for it: `ros2 topic info -v --no-daemon /planning/mission_planning/route`
   lists `lane_departure_checker_node` among the subscriptions. In Autoware
   1.5.0 that subscription is VOLATILE and the route is published once, so a
   checker that comes up after the route was set never gets it: it checks
   nothing, its diagnostic drops to 1 Hz, and autonomous availability flaps
   (an MRM each time). If the route went in first, clear it and set it again.
   The simulator scripts (`sim_route_check.py`, `sim_loop_drive.py`,
   `sim_mrm_check.py`) wait for this themselves (`route_subscriber.py`).
4. Set the route with goal modification **off**, a few metres short of the
   lane's end. With it on (the route TUI's setting), the goal planner looks for a
   pull-over spot, finds no road shoulder in the basement, and holds the cart at
   zero speed with a `goal-planner` stop: engaged, and going nowhere. Seen in the
   planning simulator, 2026-09-29.
5. Confirm on the mode strip that autonomous is available. If it is not, the
   strip names the leaf; do not proceed past a red leaf you cannot explain.

## Engage

The cart enters and leaves AUTO only on the dashboard. Nothing over CAN moves the
VCU between modes, and Autoware reads the mode the VCU reports. The interface's
control-mode service acknowledges in both directions and commands neither
(golfcart_vehicle_launch 960a2be): AUTONOMOUS succeeds only once all four VCU
subsystems report Autonomous, MANUAL only once they no longer do. The order is:

1. **Driver holds the brake pedal and presses the dashboard AUTO button.**
   Autoware is still in STOP, so it sends a stop-hold (-1.5 m/s2, which is only
   the VCU's first brake stage).
2. **Operator engages:** the RViz *AUTO* button in the operation mode panel, or
   the TUI, which calls `/api/operation_mode/change_to_autonomous`.

## The clockwise loop (after the straight lane)

One route cannot go round the loop: with the goal just behind the start the
drivable area collapses and the planner stops the cart. A lap is three routes,
to the goals in `data/mingda-basement/loop_goals_cw.yaml`; that file says why
each pose is where it is, and Autoware refuses goals moved onto a lanelet seam or
into the narrow stretch under the hanging board. Do not improvise goals on the
cart: `python3 scripts/testing/sim_loop_drive.py --check-only` checks an edited
file against the lane offline.

On the desk first, every time the lane or the goals change:

```bash
just sim planning @sim-mingda-loop     # planning sim, loop lane, slow_indoor preset
just sim loop-drive --laps 2           # another terminal
```

On the cart, `just up @mingda-loop`, then the route TUI on the same
file:

```bash
just tool tui --poses data/mingda-basement/loop_goals_cw.yaml
```

It loads the file's start as initial pose 1 and its goals as goal poses 1-3,
and sets routes with goal modification off, as the file says. The board
initializer seeds localization; `I`+1 is only for a manual seed at the start
pose. Per leg: `C` (clear the previous route), `R`+N, `A`; wait for ARRIVED,
then the next goal. **On ARRIVED Autoware drops to STOP by itself** (planning
simulator, 2026-10-24: 0.1 s after ARRIVED), so every leg needs its own engage,
while the cart stays in AUTO on the dashboard and holds on Autoware's stop. The
driver does not need to leave AUTO between legs; the cart moves again only on
the operator's `A`.

The loop is all right turns, against the cart's ~22 deg right steering stop
(Phase 9, decisions 4 and 4c); in the simulator capped at 22 deg the steering
sits at the cap for 14% of a lap. Past the hanging board the lane is 1.5 m wide
and 5.4 km/h, the interface's speed floor (the rest of the loop is 7), with 0.28 m each side of the modelled cart. Under the stock
planning preset expect a hesitation there: the planned speed drops to zero for
about a second near (14, 22.8), just past the board, because path_optimizer's
footprint pokes a few cm past the drivable area (no velocity factor names it).
`planning_preset:=slow_indoor` widens the bound on curves by 0.1 m
(`extra_width`) and drives through.

Each leg starts from a stop on a new route, which is when Autoware's start
planner may plan a back-out. Under `slow_indoor` it cannot: backward start
search, backward-arc parking and both freespace planners are off, because the
cart has no rear obstacle detection and its reverse speed sign is unchecked. A cart stopped well off the lane heading may then find no
forward pull-out and hold; the driver straightens it by hand.

## Stopping

| Situation | Action |
|---|---|
| Anything unexpected | Driver takes over: brake or steer. That breaks unanimity and the interface stops commanding. |
| Driver cannot reach the controls | Physical e-stop. |
| Operator sees a problem | Software e-stop: the teleop GUI's button on `/vehicle/emergency_stop`. It now holds until released even while Autoware keeps publishing. |
| End of run | Operator: `/api/operation_mode/change_to_stop`, then the driver leaves AUTO: brake held + dashboard AUTO button. Autoware's own disengage does not take the cart out of AUTO. |

**Known weakness:** the VCU does not brake below 1.2 m/s2 ([#33](https://github.com/NEWSLabNTU/2026-ntu-lsa/issues/33)), so
gentle planner stops and Autoware's comfortable-stop MRM may coast. Until braking
is measured, keep speeds low (`planning_speed_limit:=1.0`).

## If the cart stops or surges without a reason

- **It stops briefly in a narrow place and nothing is logged.** `path_optimizer` sets
  the speed to zero when the cart's outline leaves the drivable area, and publishes no
  planning factor for it. The only trace is the "outside drivable area" wall in RViz.
  Widen the lane there; `slow_indoor` also widens the drivable area by 0.1 m on curves.
- **It surges and brakes in a slow lane.** The interface's `min_speed_mps` is above the
  lane's limit. The cart drives to the floor, Autoware commands a deceleration, and any
  deceleration over 0.2 m/s² cuts the motor. Keep the floor below every lane limit
  (0.8 m/s is just below 3 km/h).

## Record everything

`just record start` before engaging on both hosts, `just record stop` after. Each
run's bag must replay through the logging simulation with the same route (exit
criterion 5).
