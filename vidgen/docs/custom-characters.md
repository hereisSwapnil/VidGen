# Character construction and continuity

Adapted for VidGen from NoCodeHack's character workflow. This engine builds procedural geometry. A portrait can guide a design, but the agent still constructs the actor.

Keep a named record per character with narrative role, silhouette, proportions, skin, clothing, accent colors, hair, accessories, voice, emotional baseline, dominant hand, height next to the hero prop, entrance, exit and what changes. Draw front, three-quarter and profile poses under consistent light. Check the same actor at reading distance beside the rest of the cast.

~~~python
from engine.characters import CharacterSpec, pose
from engine.core import V, ease, lerp
from engine.animation import turn

lead = CharacterSpec("Ari", style="curl", skin="#aa6843", body="#215a78",
                     clothes="#f89b35", hair="#311c36", expression="neutral",
                     ratio=1.06, band=(1.02,1.10))

def pick_up(m,t,contact):
    reach = ease(contact-.42,contact,t)
    lift = ease(contact+.08,contact+.55,t)
    grip = V(.65,1.7+.54*lift,.3)
    hand = lerp(V(.46,1.38,.1),grip,reach)
    pose(m,t,lead,V(0,0,0),id="ari",hands=[None,hand],
         turn=turn(t,contact-.64,contact-.34,0,.43),
         nod=.09*reach,expression="smile" if lift>.6 else "determined")
    m.ball(grip,(.16,.16,.16),32)
~~~

Provide a supporting table or a second hand before pickup. Pass the same spec in Scene.cast. Use an ID for each person, including extras. For alternate costumes use dataclasses.replace on the baseline and compare with the same framing. Confirm bare skull proportions from the intended design. The test band describes that target. Fix the rig when measurements miss it.

Use knit, curl, swept or plain for customizable styling. Inspect engine/characters/presets.py for other costumes. Expression choices include neutral, smile, surprised, squint, determined, blink and sad. Different poses can share a costume. Up to 18 distinct spec and expression materials fit in one frame. Face changes are discrete. For smooth speech mouth shapes, extend the face shader and provide phoneme cues or choose narration with reaction acting.

A prop must move with the grip during a hold. In a seated pose, check hips against the seat and both heels against the floor. Test two-person crossing at full frame rate so heads and hands stay distinguishable. Preserve costume color, handedness, scale and prop ownership across shot boundaries.
