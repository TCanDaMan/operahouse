import re,sys
# "x*" = the printed shorthand: a dotted quarter's worth of repeated notes, three triplet eighths on one beat; "a a b*" written "(a,a,b)"
def ex(l):
    if '|' not in l or l.startswith('#'): return l
    def f(m):
        t=m[1]; p=re.sub(r'(?<=[a-g])(=|bb|b|##|#)(?=\d)','',t)
        return f'{t}/8t {p}/8t {p}/8t'
    l=re.sub(r'(?<!\S)(<[^>]+>|[a-g][^\s/*]*)\*',f,l)
    return re.sub(r'\((\S+?)\)',lambda m:' '.join(x+'/8t' for x in m[1].split(',')),l)
print('\n'.join(ex(x.rstrip('\n')) for x in open(sys.argv[1])))
