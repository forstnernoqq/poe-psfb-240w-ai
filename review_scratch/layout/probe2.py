import pcbnew
b=pcbnew.LoadBoard('b.kicad_pcb')
z=[z for z in b.Zones() if not z.GetIsRuleArea()][0]
p=z.GetFilledPolysList(z.GetFirstLayer())
print(type(p), [a for a in dir(p) if 'ist' in a or 'ontain' in a or 'ollide' in a or 'Area' in a])
v=pcbnew.VECTOR2I(pcbnew.FromMM(150),pcbnew.FromMM(150))
print(p.Contains(v))
try: print(p.SquaredDistance(v))
except Exception as e: print('sqd err',e)
try: print(p.Collide(v, pcbnew.FromMM(1)))
except Exception as e: print('col err',e)
