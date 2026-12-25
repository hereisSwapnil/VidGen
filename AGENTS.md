# Working on VidGen

Read [vidgen/SKILL.md](vidgen/SKILL.md) first. It routes film work, asset changes and dashboard requests. The commands below run from the repository root.

- For inventory, use `python3 vidgen/run.py assets --json` or `python3 vidgen/run.py assets driver`. Avoid reading the generated HTML as text.
- For voice casting, speech models, music, ambience or Foley, follow [audio assets](vidgen/docs/audio.md). Preserve the small shared voice samples in source. Ignore model downloads and episode audio. Run a real narration when changing adapters or speakers.
- For shared changes, follow [the asset guide](vidgen/docs/asset-library.md). Check existing keys, implement the asset, expose it, and run `python3 build.py`. This runs the tests, refreshes the offline library and replaces the local ZIP. Verify the new card, snippet and any model-specific behavior before handoff.
- If the render interpreter is missing, run `python3 vidgen/setup_runtime.py --render-only` for asset work. Full episodes use `python3 vidgen/setup_runtime.py` and `python3 vidgen/run.py doctor`. Reuse working environments.
- Keep production work under `projects/<slug>/`, beside the skill. Preserve existing takes, releases, user edits and review records. Use a fresh directory for experiments.
- Keep source, tests, templates, examples, dependency specifications and notices in Git. Runtime environments, generated HTML, ZIPs and project media are local. Never depend on files in a local archive or example project outside the skill.
- Use `python3 vidgen/run.py test` for a quick offline check. For changes to packaging, inspect the archive and verify it from an extracted copy. Review any new file types or top-level modules against the packaging rules in [build.py](build.py).

