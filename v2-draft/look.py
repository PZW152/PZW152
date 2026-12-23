import sys; from PIL import Image
f,o=sys.argv[1:3]; bg=sys.argv[3] if len(sys.argv)>3 else '#ffffff'
a=Image.open(f).convert('RGBA'); b=Image.new('RGBA',a.size,bg); b.alpha_composite(a); b.convert('RGB').save(o); print(a.size,a.getbbox())
