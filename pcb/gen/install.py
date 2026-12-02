"""install.py board : final fixes before the board becomes pcb/pcb.kicad_pcb (in place).
- auto net names containing '/' from pin names: KiCad's schematic netlist escapes them as {slash}."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
n = 0
for name, ni in list(b.GetNetsByName().items()):
    s = str(name)
    if s.startswith('Net-(') and '/' in s:
        ni.SetNetname(s.replace('/', '{slash}')); n += 1
pcbnew.SaveBoard(sys.argv[1], b)
print('renamed nets', n)
