# HSIM video editing: standing notes

## Editing sources (always use these)
Google Drive folder "Editing sources": https://drive.google.com/drive/folders/1F_mXke-sv1rgryH6o71MkQhQmH6yJH69
- Editing resources/ALL SOUND EFFECTS.../ALL SOUND EFFECTS: whooshes, shutter, camera flash, impacts, risers, paper, clicks, chimes, keyboard (mixkit + misc)
- Editing resources/Overlays.../Overlays: light leaks, film burns, paper/glitch transitions, particles, "professional tansition"
- Editing resources/motion pngs, motion bg, Mr. Grow PNGs, Rishi resources
- Read with the Google Drive connector (download_file_content saves binaries to tool-results).

## Brand
- HSIM logo colours: blue #0865AB to #0388CD, magenta #FD4F82 to purple #962A64, navy text #0E1C38.

## Editor preferences
- Vertical 1080x1920. Deliver one high-quality file under 100 MB.
- Ask questions before editing.
- No colour filters, sharpening or heavy zoom; keep faces clean, no text over faces.
- Keep the speaker's own recorded voice; never replace it with TTS without asking.
- Music must not get YouTube/Instagram claims: synthesize original music, no copyrighted songs.
- Remove the Gemini sparkle watermark from AI-generated clips.

## Installed skills: claude-video-skills (MIT, github.com/imtamiliniyan/claude-video-skills)
- In `.claude/skills/`: make-video (router), video-edit (9:16 talking head), video-edit-longform (16:9), motion-design-edit (faceless paper reel), reel-script (script writer).
- Their conventions: `CLAUDE.video-skills.md`, runbook `EXECUTION.md`, setup `SETUP.md`, style `MOTION-STYLE.md`.
- The HSIM rules above still win (brand colours, no filters, own voice, no-claim music).
- Each fresh container needs `npm install` in `.claude/skills/*/remotion`. Transcription keys (AssemblyAI/OpenAI) are not set; local faster-whisper (scratchpad/fw) works instead.
- Also installed: remotion-motion-graphics (MIT, github.com/haidrrrry/claude-remotion-skill), Remotion motion-design rules. Its "colour grade" layer does not apply to HSIM footage (no colour filters on real faces).
- Also installed (MIT): claude-motion-studio (megomaged; Remotion/GSAP/SVG/Lottie/Three.js recipes, demo media left out), davinci-resolve (odaiouattara0022-del; needs DaVinci Resolve on the user's own PC, not in the cloud), and charlie947/motion-graphics-skills (brand-intake, motion-brief-writer, motion-prompt-writer, motion-effects, animated-chart, launch-video, milestone-reveal, loop-cover, newsletter-promo, reel-export, reference-to-motion, title-sequence-3d, vox-explainer, apple-launch-film, model-showdown).
