"""Chord names: read, spelled, and turned into notes."""
import re
STEP={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11};LET='CDEFGAB'
# steps above the root by letter, and half tones
KIND={'':[(0,0),(2,4),(4,7)],'m':[(0,0),(2,3),(4,7)],'7':[(0,0),(2,4),(4,7),(6,10)],'m7':[(0,0),(2,3),(4,7),(6,10)],'maj7':[(0,0),(2,4),(4,7),(6,11)],'h7':[(0,0),(2,3),(4,6),(6,10)],'o7':[(0,0),(2,3),(4,6),(6,9)],'o':[(0,0),(2,3),(4,6)],'+':[(0,0),(2,4),(4,8)],'7sus4':[(0,0),(3,5),(4,7),(6,10)]}
def pc(n):return (STEP[n[0]]+n.count('#')-n[1:].count('b'))%12
def up(root,l,h):
    a=LET[(LET.index(root[0])+l)%7];d=(pc(root)+h-STEP[a]+6)%12-6;return a+('#'*d if d>0 else 'b'*-d)
def read(s):
    m=re.fullmatch(r'([A-G](?:##|#|bb|b)?)(maj7|m7|m|h7|o7|o|\+|7sus4|7|)(?:/([A-G](?:##|#|bb|b)?))?',s);assert m,s;r,k,b=m.groups();return r,k,b or r
def notes(s):
    r,k,b=read(s);return [up(r,*x) for x in KIND[k]]
