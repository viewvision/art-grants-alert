"""strip_extras.py in.mp4 out.mp4 [ceiling] : remove things the model drew that are not the character
(ceiling lines/marks above the figure, floor crack doodles) by keeping only the main figure blob."""
import sys, subprocess, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]; ceiling = len(sys.argv) > 3
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS)
w, h = int(cap.get(3)), int(cap.get(4))
tmp = dst + '.v.mp4'
wr = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
while True:
    ok, f = cap.read()
    if not ok: break
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    yellow = ((hsv[..., 0] > 15) & (hsv[..., 0] < 40) & (hsv[..., 1] > 170) & (hsv[..., 2] > 150)).astype(np.uint8)
    ny, ly, sy, _ = cv2.connectedComponentsWithStats(yellow, 8)
    if ny > 1: yellow = (ly == 1 + np.argmax(sy[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    ink = (f.min(2) < 215).astype(np.uint8)
    if ceiling:
        # upper part of the frame (above the ladder): keep only ink right next to the yellow body/hands
        near = cv2.dilate(yellow, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) > 0
        # keep the grey flashlight (mid-grey, low saturation) and its outline
        grey = ((hsv[..., 1] < 40) & (hsv[..., 2] > 70) & (hsv[..., 2] < 200)).astype(np.uint8)
        grey = cv2.morphologyEx(grey, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        ng, lg, sg, _ = cv2.connectedComponentsWithStats(grey, 8)
        for i in range(1, ng):   # drop long thin streaks (ceiling edge) and tiny specks
            bw, bh, ar = sg[i, cv2.CC_STAT_WIDTH], sg[i, cv2.CC_STAT_HEIGHT], sg[i, cv2.CC_STAT_AREA]
            if ar < 40 or max(bw, bh) > 140 or max(bw, bh) > 5 * max(1, min(bw, bh)): grey[lg == i] = 0
        near |= cv2.dilate(grey, np.ones((9, 9), np.uint8)) > 0
        band = np.zeros_like(ink, bool); band[:int(h * 0.47)] = True
        ink[band & ~near] = 0
        f[band & ~near] = 255
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), 8)
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        keep = cv2.dilate((lab == big).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        f[~keep] = 255
    wr.write(f)
wr.release()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '12',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', dst], check=True)
import os; os.remove(tmp); print('ok', dst)
