# Clear white "gap fill" pockets (enclosed sticker white between arms and head) that touch any transparent hole.
import sys, numpy as np, cv2
from PIL import Image
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    a = np.array(Image.open(src).convert('RGBA'))
    rgb = a[..., :3].astype(int)
    trans = a[..., 3] < 40
    passable = (trans | (rgb.min(axis=2) > 200)).astype(np.uint8)
    n, lab = cv2.connectedComponents(passable, connectivity=4)
    ids = np.unique(lab[trans])
    clear = np.isin(lab, ids) & passable.astype(bool)
    fr = cv2.dilate(clear.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (rgb.min(axis=2) > 150)
    a[..., 3] = np.where(clear | fr, 0, a[..., 3])
    Image.fromarray(a).save(dst)
    print(dst, int((clear & ~trans).sum()))
