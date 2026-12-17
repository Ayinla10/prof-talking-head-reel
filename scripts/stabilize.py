"""Stabilise the cut selfie footage (two-pass vid.stab) and sharpen slightly.
usage: python stabilize.py <project>     (assets/src/edit.mp4 -> assets/src/edit-stab.mp4, audio copied)
The output is used for BOTH the picture (#cam) and the voice (#voice)."""
import subprocess, sys, os
os.chdir(os.path.join(sys.argv[1], "assets", "src"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "edit.mp4", "-vf", "vidstabdetect=shakiness=6:accuracy=15:result=transforms.trf", "-f", "null", "-"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "edit.mp4", "-vf",
                "vidstabtransform=input=transforms.trf:smoothing=20:optzoom=1:zoomspeed=0.25:interpol=bicubic,unsharp=5:5:0.6",
                "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "edit-stab.mp4"], check=True)
d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "edit-stab.mp4"], capture_output=True, text=True).stdout.strip()
print("edit-stab.mp4", d, "s")
