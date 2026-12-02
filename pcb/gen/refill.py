"""refill.py board : refill zones, stitch any new ground-fill fragments (post.stitch_fragments), save in place."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew, post
b = pcbnew.LoadBoard(sys.argv[1])
f = pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
print('fragment vias', post.stitch_fragments(b, f))
pcbnew.SaveBoard(sys.argv[1], b)
