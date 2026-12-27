from pathlib import Path
p=Path('smali_classes7/Brand98.smali')
s=p.read_text()
a=s.index('    const v2, 0x3f71a9fc')
# The capital A spans 31.2 units, lowercase letters span about 22.
# At 0.51x the fox spans 26 units at rest and at most 28.56 animated.
s=s[:a]+'''    const/high16 v2, -0x3e580000
    const/4 v3, 0x0
    invoke-virtual {v9, v2, v3}, Landroid/graphics/Canvas;->translate(FF)V
    const v2, 0x3f028f5c
'''+s[s.index('    const/high16 v3, 0x430a0000',a):]
p.write_text(s)
