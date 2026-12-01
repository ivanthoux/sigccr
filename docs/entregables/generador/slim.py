"""Quita del docx las imágenes que ningún XML referencia. Uso: slim.py entrada.docx salida.docx"""
import os, re, shutil, subprocess, sys, tempfile
src, out = sys.argv[1], os.path.abspath(sys.argv[2])
d = tempfile.mkdtemp()
subprocess.run(['unzip', '-q', src, '-d', d], check=True)
w = os.path.join(d, 'word')
usados = set()
for f in os.listdir(w):
    if f.endswith('.xml'):
        usados |= set(re.findall(r'r:(?:embed|id|link)="([^"]+)"', open(os.path.join(w, f), encoding='utf8').read()))
rp = os.path.join(w, '_rels', 'document.xml.rels')
x = open(rp, encoding='utf8').read()
def g(m):
    t = m.group(0)
    if 'relationships/image' in t and re.search(r'Id="([^"]+)"', t).group(1) not in usados:
        return ''
    return t
x = re.sub(r'<Relationship [^>]*/>', g, x)
open(rp, 'w', encoding='utf8').write(x)
keep = set()
for f in os.listdir(os.path.join(w, '_rels')):
    keep |= set(re.findall(r'media/([^"]+)', open(os.path.join(w, '_rels', f), encoding='utf8').read()))
for f in os.listdir(os.path.join(w, 'media')):
    if f not in keep:
        os.remove(os.path.join(w, 'media', f))
if os.path.exists(out):
    os.remove(out)
subprocess.run('zip -qXr "%s" .' % out, shell=True, cwd=d, check=True)
shutil.rmtree(d)
