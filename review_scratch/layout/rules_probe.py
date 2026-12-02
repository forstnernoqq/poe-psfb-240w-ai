import pcbnew
b=pcbnew.LoadBoard('b.kicad_pcb')
ds=b.GetDesignSettings()
print([a for a in dir(ds) if 'DRC' in a or 'drc' in a.lower()])
eng=ds.m_DRCEngine
print(type(eng), [a for a in dir(eng) if not a.startswith('_')][:80])
