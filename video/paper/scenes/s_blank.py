from paper.plib import *
class Blank(Scene):
    name = "blank"
def build(start, end, words, variant=0): return Blank(start, end, words, variant)
