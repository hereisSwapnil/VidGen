# VidGen

VidGen is an agent skill for making English narrated 3D videos with a local Python renderer and Kokoro. Start with [the skill](vidgen/SKILL.md). The skill directory is portable. The repository adds [agent instructions](AGENTS.md) and a [packaging command](build.py).

## Start here

Run commands from the repository root. Use Python 3.11+ and uv. Rendering needs a standalone OpenGL 3.3 context. Full videos also need FFmpeg and ffprobe with H.264 and AAC support. See [installation and production](vidgen/README.md) for platform details.

| Task | Command |
| --- | --- |
| Set up just the asset tools | `python3 vidgen/setup_runtime.py --render-only` |
| Set up the full production pipeline | `python3 vidgen/setup_runtime.py` |
| Check the full installation | `python3 vidgen/run.py doctor` |
| List assets or get a single recipe | `python3 vidgen/run.py assets` or `python3 vidgen/run.py assets driver` |
| Check a script's length, beats and direction before voice | `python3 vidgen/run.py story projects/<slug>` |
| Run the offline tests | `python3 vidgen/run.py test` |
| Test and refresh the dashboard | `python3 vidgen/run.py library` |
| Test, refresh and package the skill | `python3 build.py` |

## Where things live

- **Shared source** lives in [vidgen/](vidgen/). See the [asset extension guide](vidgen/docs/asset-library.md) for reusable characters, vehicles, props and environments.
- **Direction** is documented in the [direction guide](vidgen/docs/direction.md) (shot helpers, coverage, acting), the [story kit](vidgen/docs/story-kit.md) (sets, props, companions, vehicles, effects, lights) and the [scene API](vidgen/engine/SCENE_API.md). Story craft is in [long-form stories](vidgen/references/story-longform.md).
- **Dashboard** lives at `vidgen/Asset Library.html`. Setup creates it if missing. Double-click the file to browse offline. The portable ZIP includes this ready-to-open copy. A source checkout keeps the generator and template in Git.
- **Local projects** live in `projects/<slug>/`. Each holds its own scripts, media, reviews and release files. The bundled [scarf example](vidgen/examples/scarf/) is small source material for the example command. The [long-form example](vidgen/examples/longform/plan.md) is a 100 second story with a brief, a directed story.json and a plan.
- **Local runtime** lives in `runtime/render/` and `runtime/voice/`. Install it on each machine. Avoid copying virtual environments between machines.
- **Distribution** is the generated `VidGen.zip`. Share it for an installable skill with the dashboard included. The model weights, projects, caches, old development material and installed dependencies stay local.

## Audio assets

The same offline dashboard plays voice samples, effects, ambience and original music. Agents can [cast voices and choose sounds](vidgen/docs/audio.md) directly from the shared inventory. New voice samples require full setup once. The resulting short WAVs ship with the skill.

## Prompts for an agent

> Read vidgen/SKILL.md. Add a shuttle driver and a reusable blue delivery van. Check existing assets first, test both additions, refresh the dashboard and package the skill.

> Read vidgen/SKILL.md. Make a 30-second English short in projects/delivery. Use the shared cast and show me the script, hardest shot and ending before the final render.

