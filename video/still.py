"""still.py T [T...] [--preview] -> PNGs in scratch dir (quick look)."""
import sys, cv2
import build
args=[a for a in sys.argv[1:] if not a.startswith('--')]; prev='--preview' in sys.argv
sc,fps=(0.5,15) if prev else (1.0,30)
R=build.Renderer(sc)
for a in args:
    t=float(a); img=R.render(int(round(t*fps)),fps)
    p=f"{build.ROOT}/out/still_{t:07.2f}.png"; import os; os.makedirs(os.path.dirname(p),exist_ok=True); cv2.imwrite(p,img); print(p)
