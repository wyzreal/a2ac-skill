# A2AC Skill

A reusable Agent Skill for testing compact agent-to-agent messages without losing meaning. It includes the experimental A2AC-M v2.4.2 profile, an offline validator, and regression tests.

## Use in a Codex project

Copy the `a2ac/` folder into the project's `.agents/skills/` directory. When the session exposes the skill, invoke `$a2ac`. Otherwise, point Codex to `.agents/skills/a2ac/SKILL.md`.

Run the offline checks from the repository root:

```sh
python3 -B -m unittest discover -s a2ac/scripts -p 'test_*.py' -q
python3 -B a2ac/scripts/check_frame.py < frame.txt
```

JSON remains the default. Compact messaging is experimental, requires compatible endpoints, and does not authorize any action. The FIS1 note uses a synthetic fixture; it does not include the FIS codebase or data. Reduced wire bytes are not evidence of lower model token use.
