"""Packs the baked light into small web images.   python tools/light_map.py work_dir/set"""
import sys, os, shutil, numpy as np, cv2
w = sys.argv[1]; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio', 'assets'); MAX = 4.0
for name in ('set', 'room'):
    v = np.clip(np.load(f'{w}/{name}.npy').astype(np.float32) / MAX, 0, 1) ** (1 / 2.4) * 255; v = cv2.bilateralFilter(v, 7, 11, 2.6)
    v = np.clip(v + np.random.default_rng(1).uniform(-.5, .5, v.shape[:2])[..., None], 0, 255).round().astype(np.uint8)[..., ::-1]
    for n, s in ((f'{name}_light', len(v)), (f'{name}_light_small', len(v) // 2)): cv2.imwrite(f'{A}/{n}.webp', v if s == len(v) else cv2.resize(v, (s, s), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 88]); print(n, s, os.path.getsize(f'{A}/{n}.webp') // 1000, 'KB')
shutil.copy(w + '/env.hdr', f'{A}/env.hdr')
