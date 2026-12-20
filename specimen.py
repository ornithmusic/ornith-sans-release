"""Render a specimen from the release files with Pillow and FreeType."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
out=Path('documentation')
out.mkdir(exist_ok=True)
im=Image.new('RGB',(1600,900),'#F9F8F3')
draw=ImageDraw.Draw(im)
def line(x,y,txt,size,weight=400,italic=False,ink='#132D2C'):
    font=ImageFont.truetype('fonts/variable/OrnithSans'+('-Italic' if italic else '')+'[wght].ttf',size)
    font.set_variation_by_axes([weight])
    assert draw.textlength(txt,font=font)<1550-x,txt
    draw.text((x,y),txt,font=font,fill=ink,anchor='ls')
teal='#006F68'
line(78,86,'ORNITH MUSIC    /    TYPE FOUNDRY',30,700,ink=teal)
line(78,267,'Ornith Sans',176,680)
line(84,379,'Nine weights, each with a matching italic',59,380,True)
draw.line((84,435,1516,435),fill=teal,width=2)
for i,(wt,s) in enumerate([(200,'Quietly, before the first downbeat'),(400,'Τα πουλιά   ·   Tiếng chim   ·   Ærin Gray'),(600,'Clarinet in B♭   /   F♯ minor   /   3:45'),(850,'Overture & Finale')]):
    y=538+i*96
    line(84,y,str(wt),36,650,ink=teal)
    line(249,y,s,63,wt,i in (0,3))
im.save(out/'specimen.png')
