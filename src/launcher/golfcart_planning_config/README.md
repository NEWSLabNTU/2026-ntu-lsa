# golfcart_planning_config

The golf cart's planning presets, and the parameter files they select. Autoware
keeps one config package per component (`autoware_planning_config`); this is
ours beside it, but **not a copy**: it holds only what differs. Every other
planning parameter is read from the installed `autoware_planning_config`.

| Path | Holds |
|---|---|
| `config/preset/<name>_preset.yaml` | launch-argument defaults, selected by `planning_preset:=<name>` |
| `config/slow_indoor/` | the parameter files the `slow_indoor` preset points at |

`golfcart_launch/launch/components/component_planning.launch.xml` includes the
preset before Autoware's planning launch, so a value set here wins and the rest
falls through to Autoware's default preset. `golfcart_launch`'s
`test_planning_preset.py` pins which values the presets change.
