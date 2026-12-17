"""Start a reel project from the template.
usage: python new_project.py <project_dir> <source_video> [--brand <folder with signature-white.png>]
Creates the HyperFrames project (index.html is built later by build_index.py), copies the video to
assets/src/raw.mp4, copies the bundled sound effects from the HyperFrames media-use skill, and prints the video size."""
import sys, os, shutil, subprocess, json, glob
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P, VID = sys.argv[1], sys.argv[2]
brand = sys.argv[sys.argv.index("--brand") + 1] if "--brand" in sys.argv else None
shutil.copytree(os.path.join(SKILL, "templates", "project"), P, dirs_exist_ok=True)
for d in ["assets/src", "assets/sfx", "assets/proof", "assets/music", "assets/brand", "work/proof", "renders"]:
    os.makedirs(os.path.join(P, d), exist_ok=True)
shutil.copy(VID, os.path.join(P, "assets/src/raw.mp4"))
# sound effects: shipped with the HyperFrames media-use skill (see its CREDITS.md); not redistributed here
cands = [os.path.expanduser("~/.claude/skills/media-use/audio/assets/sfx")] + \
        glob.glob(os.path.expanduser("~/AppData/Local/npm-cache/_npx/*/node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx")) + \
        glob.glob(os.path.expanduser("~/.npm/_npx/*/node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx"))
src = next((c for c in cands if os.path.isdir(c)), None)
if src:
    for f in glob.glob(os.path.join(src, "*.mp3")): shutil.copy(f, os.path.join(P, "assets/sfx"))
    print("sound effects:", len(glob.glob(os.path.join(P, "assets/sfx/*.mp3"))), "from", src)
else:
    print("WARNING: no sound effects found. Install the HyperFrames skills (npx hyperframes skills update) and run again.")
if brand:
    for f in glob.glob(os.path.join(brand, "*")): shutil.copy(f, os.path.join(P, "assets/brand"))
name = os.path.basename(os.path.abspath(P))
json.dump({"id": name, "name": name}, open(os.path.join(P, "meta.json"), "w"), indent=2)
json.dump({"name": name, "private": True, "scripts": {"check": "npx --yes hyperframes@0.10.46 check",
           "render": "npx --yes hyperframes@0.10.46 render -q delivery -o renders/reel.mp4"}}, open(os.path.join(P, "package.json"), "w"), indent=2)
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "compact", VID], capture_output=True, text=True).stdout
print(out.strip()); print("project ready:", P)
