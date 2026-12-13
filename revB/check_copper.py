from pathlib import Path
import sys,io,zipfile,re
from collections import defaultdict
import numpy as np
import cv2
from PIL import Image
import resvg_py
from gerbonara import GerberFile

root = Path(__file__).resolve().parent
s = 80  # samples per millimeter
class UnionFind:
    def __init__(self):
        self.parent = {}

    def find(self, x):
        parent = self.parent.setdefault(x, x)
        if parent != x:
            self.parent[x] = self.find(parent)
        return self.parent[x]

    def merge(self, x, y):
        self.parent[self.find(x)] = self.find(y)


def layer(side):
    with zipfile.ZipFile(root / 'fab/Gerber.zip') as files:
        name, = [k for k in files.namelist() if k.endswith('.G'+side+'L')]
        gerber = GerberFile.from_string(files.read(name).decode('ascii'))
    svg = str(gerber.to_svg(force_bounds=((-1,-25.75),(81,25.75)), fg='white', bg='black'))
    svg = svg.replace('82mm', str(82*s)).replace('51.5mm', str(int(51.5*s)))
    pix = np.asarray(Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=svg))).convert('L'))
    assert pix.shape == (int(51.5*s),82*s)
    count, labels = cv2.connectedComponents((pix > 127).astype('uint8'))
    print(side, count-1, 'copper islands')
    return labels


def samples():
    for row in (root/'validation/RevB.356a').read_text(encoding='ascii').splitlines():
        if row[:3] not in ('317','327'):
            continue
        x,y = (int(q)*0.00254 for q in (row[42:49],row[50:57]))
        yield (round((25.75-y)*s), round((1+x)*s)), row[3:20].strip(), row[20:31].strip(), row[39:41]


def main():
    if not __debug__:
        raise SystemExit('Use Python without -O')
    both = [layer(side) for side in 'TB']
    by_net, by_island = defaultdict(set), defaultdict(set)
    uf = UnionFind()
    num = nc = 0
    for (y,x),net,ref,layer_id in samples():
        num += 1
        layers = [0,1] if layer_id=='00' else [int(layer_id)-1]
        points = [(n,int(both[n][y,x])) for n in layers]
        assert all(k[1] for k in points), (net,ref,points)
        if len(points)==2:
            uf.merge(*points)
        if net=='N/C':
            nc += 1
            net = ref
        by_net[net].add(points[0])
    for net, points in by_net.items():
        islands = {uf.find(k) for k in points}
        assert len(islands)==1, ('possible open', net, islands)
        by_island[islands.pop()].add(net)
    for key,names in by_island.items():
        assert len(names)==1, ('possible short', key, names)
    assert (num,nc,len(by_net))==(617,49,127)
    print('PASS: 617 copper samples; 78 nets + 49 separate NC pins; no sampled opens or shorts')


if __name__ == '__main__':
    main()
