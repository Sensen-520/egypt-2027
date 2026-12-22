# Privacy mask for screen recording: blur sensitive text in the built site (run after build.py)
import re, sys, os, glob, json
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
words = ['7BMPJH', 'Pingsen Wang', 'Wanting Huang', '5651908526',
         'Narmer Pyramids View', 'Eileen Hotel Cairo', 'Eileen Hotel', 'Go Inn Backpackers', 'Go Inn',
         '娜芙蒂蒂酒店 Nefertiti Hotel', '娜芙蒂蒂酒店', 'Redcon Suites', 'Redcon', 'Beit Reihana',
         'Pickalbatros Royal Grand Sharm', 'Pickalbatros', 'Heaven Hostel', '1,300 美金']
DATE = r'''(?:20\d\d\s?年\s?)?\d{1,2}\s?月\s?\d{1,2}\s?日|(?:20\d\d/)?(?<![\d/])(?:1[0-2]|0?[1-9])/(?:3[01]|[12]\d|0?[1-9])(?![\d/])'''
pat = re.compile('|'.join([re.escape(w) for w in sorted(words, key=len, reverse=True)]
                          + [DATE, r'Nefertiti Hotel', r'\b(?:EY|MS|SM)\s?\d{2,4}\b', r'\+20[\d ]{8,}\d']), re.I)
def mask_html(h):
    out, skip = [], False
    for part in re.split(r'(<[^>]+>)', h):
        if part.startswith('<'):
            t = part.lower()
            if t.startswith('<script') or t.startswith('<style'): skip = True
            elif t.startswith('</script') or t.startswith('</style'): skip = False
            out.append(part)
        else:
            out.append(part if skip else pat.sub(lambda m: '<span class="pv">' + m.group(0) + '</span>', part))
    return ''.join(out)
FLY = re.compile(r'(?:EY|MS|SM)\s?\d{2,4}|起飛|落地|降落|轉機|航班|抵達|機場')
CSS = ('<style>.fl-route,.fl-date,.fl-facts dd,.fl-note,.fl-sum li>*:not(b),.dc-fl,.flight,.fl-mid'
       '{filter:blur(6px);-webkit-user-select:none;user-select:none}</style>')
def blur_blocks(h):
    # whole list items / timeline rows that talk about a flight get blurred (times included)
    def li(m):
        inner = re.sub(r'<[^>]+>', '', m.group(0))
        if FLY.search(inner):
            return re.sub(r'^<li(\s|>)', lambda x: '<li class="pv"' + (x.group(1) if x.group(1) != '>' else '>'), m.group(0), count=1)
        return m.group(0)
    h = re.sub(r'<li(?:\s[^>]*)?>(?:(?!</?li[\s>]).)*?</li>', li, h, flags=re.S)
    def tl(m):
        inner = re.sub(r'<[^>]+>', '', m.group(0))
        return m.group(0).replace('<div class="tl">', '<div class="tl pv">', 1) if FLY.search(inner) else m.group(0)
    h = re.sub(r'<div class="tl">.*?</div></div>', tl, h, flags=re.S)
    return h.replace('</head>', CSS + '</head>', 1)
JS = '''<script>(function(){var re=new RegExp(%s,'gi');
function walk(n){if(n.nodeType===3){var t=n.nodeValue;re.lastIndex=0;if(!re.test(t))return;var p=n.parentNode;if(!p||p.closest&&p.closest('.pv,script,style'))return;
var f=document.createDocumentFragment(),last=0;t.replace(re,function(m,i){if(i>last)f.appendChild(document.createTextNode(t.slice(last,i)));var s=document.createElement('span');s.className='pv';s.textContent=m;f.appendChild(s);last=i+m.length;return m});
if(last<t.length)f.appendChild(document.createTextNode(t.slice(last)));p.replaceChild(f,n);return}
if(n.nodeType===1&&!/^(SCRIPT|STYLE)$/.test(n.tagName)&&!(n.classList&&n.classList.contains('pv')))Array.prototype.slice.call(n.childNodes).forEach(walk)}
function go(){walk(document.body)}go();new MutationObserver(function(ms){ms.forEach(function(m){m.addedNodes.forEach(walk)})}).observe(document.body,{childList:true,subtree:true});})();</script>''' % json.dumps(pat.pattern)
n = 0
for f in glob.glob(f'{OUT}/*.html'):
    s = open(f, encoding='utf-8').read()
    # headings with gradient text can't be blurred: replace their dates with dots
    s = re.sub(r'<h1>(.*?)</h1>', lambda m: '<h1>' + re.sub(DATE, '●●', m.group(1)) + '</h1>', s, flags=re.S)
    t = mask_html(s).replace('</body>', JS + '</body>', 1).replace('</head>', '<style>.cd .count .cd-d b{filter:blur(9px)}</style></head>', 1)
    if t != s: n += 1; open(f, 'w', encoding='utf-8').write(t)
sj = f'{OUT}/search.json'
if os.path.exists(sj):
    s = open(sj, encoding='utf-8').read(); open(sj, 'w', encoding='utf-8').write(pat.sub('●●●', s))
print('masked pages', n)
