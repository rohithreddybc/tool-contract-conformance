import io, re, os
os.chdir(r'C:\Users\rohit\Documents\Research Papers\ResearchPaper20-ToolContractConformance')
src = r'paper\latex\main.tex'
dst = r'paper\arxiv\main.tex'
t = io.open(src, encoding='utf-8', newline='').read()


def drop(s, macro):
    n = 0
    while True:
        i = s.find(macro)
        if i < 0:
            return s, n
        j = i + len(macro) - 1
        d = 0
        while True:
            c = s[j]
            if c == '{':
                d += 1
            elif c == '}':
                d -= 1
                if d == 0:
                    break
            j += 1
        s = s[:i] + s[j + 1:]
        n += 1


counts = {}
for m in ['\\zichong{', '\\response{', '\\askz{']:
    t, counts[m] = drop(t, m)
print(counts)
t = '\n'.join(l for l in t.split('\n') if not re.match(r'^\s*%', l))
io.open(dst, 'w', encoding='utf-8', newline='').write(t)
print(len(t))
