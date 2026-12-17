"""After the render: loudness to -14.5 LUFS, a 720p phone preview (<30 MB), loudness report and the screech scan.
usage: python finalize.py <project> [name]      (reads renders/<name>.mp4, default name "reel")"""
import subprocess, sys, os
P = sys.argv[1]; n = sys.argv[2] if len(sys.argv) > 2 else "reel"
R = os.path.join(P, "renders")
raw, fin, prev = [os.path.join(R, f) for f in (f"{n}.mp4", f"{n}-final.mp4", f"{n}-preview.mp4")]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-c:v", "copy", "-af", "loudnorm=I=-14.5:TP=-1.2:LRA=11", "-ar", "48000",
                "-c:a", "aac", "-b:a", "192k", fin], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", fin, "-vf", "scale=720:1280", "-c:v", "libx264", "-crf", "26", "-preset", "medium",
                "-c:a", "aac", "-b:a", "128k", prev], check=True)
r = subprocess.run(["ffmpeg", "-i", fin, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
for line in r.splitlines()[-14:]:
    if line.strip().startswith(("I:", "Peak:")): print(line.strip())
for f in (fin, prev): print(os.path.basename(f), round(os.path.getsize(f) / 1e6, 1), "MB")
print("screech scan (mix vs voice, >4 kHz):")
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "screech.py"), fin, os.path.join(P, "assets/src/edit-stab.mp4")])
