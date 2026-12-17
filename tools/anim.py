"""Frame-capture animator: renders an HTML page that defines window.seek(t) into a 1080x1920 MP4.
Usage: python3 tools/anim.py page.html seconds out.mp4 [fps]"""
import sys, pathlib, subprocess, tempfile, shutil
from playwright.sync_api import sync_playwright
src, dur, out = pathlib.Path(sys.argv[1]).resolve(), float(sys.argv[2]), pathlib.Path(sys.argv[3]).resolve()
fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
tmp = pathlib.Path(tempfile.mkdtemp())
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(src.as_uri()); pg.wait_for_timeout(400)
    for i in range(int(dur * fps)):
        pg.evaluate(f"seek({i / fps})")
        pg.screenshot(path=str(tmp / f"{i:05d}.jpg"), type="jpeg", quality=90)
    pg.screenshot(path=str(out.with_name(out.stem + "_cover.jpg")), type="jpeg", quality=90) if False else None
    b.close()
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", str(tmp / "%05d.jpg"),
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", str(out)], check=True)
shutil.rmtree(tmp); print(out)
