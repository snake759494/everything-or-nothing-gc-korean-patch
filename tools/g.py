import sys,time,emu
for c in sys.argv[2:]:
    if c.startswith('wait'): time.sleep(float(c.split()[1]))
    else: emu.cmd([c]); time.sleep(1.0)
emu.shot('../work/%s.png'%sys.argv[1])
