# Included components

VidGen integrates [NoCodeHack Animation Engine](https://github.com/nocodehack/animation-engine/tree/6f317821e63c1afcaac873d3973aebe5cab3b87d) at revision 6f317821e63c1afcaac873d3973aebe5cab3b87d. See [Apache 2.0 license](ENGINE-LICENSE) and [upstream notice](ENGINE-NOTICE). Keep these files with redistributions. Changes for VidGen include local Kokoro orchestration, removal of the hosted voice module and upstream CLI, stem output in engine/audio, and adapted documentation. The renderer, geometry, poses, motion, lighting, shaders and checks come from the engine.

Fredoka retains [its license](../engine/fonts/OFL.txt). Inter Bold retains [its license](../fonts/OFL-Inter.txt). The production helpers and editorial materials derive from the creator's ai-video-production workspace. VidGen omits raw third-party footage, private auditions, model weights and dependency environments. Record rights for each additional project asset before distribution. Obtain Kokoro weights through the [model repository](https://huggingface.co/hexgrad/Kokoro-82M).

The short voice previews are VidGen sample lines synthesized with Kokoro. The winter waltz and Foley come from the integrated engine. VidGen adds the Lantern glow score, weather beds and shared preview generation.

The [explainer packs](../docs/topic-packs.md) add original procedural models, animation, sound design, instrumental scores and demonstration scenes. Public-address previews use original lines synthesized with the same Kokoro adapter.
