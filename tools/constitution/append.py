"""Constitutional texts for Colombia appended by the constitutions work order (tools/constitution/append.py).

    python tools/constitution/append.py --src DIR [--commit]

1. The human-rights treaties of the bloque de constitucionalidad named in the work order (Constitution, Art. 93), as
   approved and published by Colombian law, in the repository's layout for laws that approve treaties
   (ley/<number>/<year>/):
   - Ley 16 de 1972 (diciembre 30), Diario Oficial 33.780 de 5 de febrero de 1973: Convención Americana sobre Derechos
     Humanos (Pacto de San José), ley/16/1972/.
   - Ley 74 de 1968 (diciembre 26), Diario Oficial 32.682 de 30 de diciembre de 1968: Pacto Internacional de Derechos
     Económicos, Sociales y Culturales, Pacto Internacional de Derechos Civiles y Políticos and its Protocolo
     Facultativo, ley/74/1968/<pidesc|pidcp|protocolo-facultativo>/.
2. Acto Legislativo 04 de 2017 (septiembre 8), Diario Oficial 50.350, whose paragraphs of Art. 361 the current Art. 361
   (Acto Legislativo 05 de 2019) keeps by reference: constitution/acto-legislativo-04-2017/.

Sources (downloaded into DIR if missing): the normograma of the Jurisdicción Especial para la Paz
(jurinfo.jep.gov.co/Normograma/Compilacion/docs/ley_0016_1972.htm and ley_0074_1968.htm) and the Secretaría General
del Senado (secretariasenado.gov.co/senado/basedoc/acto_legislativo_04_2017.html). Only the text of the acts is
taken, paragraph by paragraph from the <p> elements; the compilers' notes (Notas de vigencia, Jurisprudencia
boxes) are not copied. Articles are found by the pages' own article anchors (<a name="N">, with a letter suffix per
treaty in Ley 74). Each file is "# Art. N", the article's caption if any, then one paragraph per line. Standard
library only.
"""
import argparse, hashlib, html, os, re, subprocess, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
JEP = 'https://jurinfo.jep.gov.co/Normograma/Compilacion/docs/'
SEN = 'http://www.secretariasenado.gov.co/senado/basedoc/'


def fetch(src, url):
    path = os.path.join(src, url.rsplit('/', 1)[1])
    if not os.path.exists(path):
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=90) as r:
            open(path, 'wb').write(r.read())
    return open(path, 'rb').read()


def paras(raw):
    t = raw.decode('latin-1')
    out = []
    for a, b in re.findall(r'<p([^>]*)>(.*?)</p>', t, re.S):
        m = re.search(r'<a\b[^>]*\bname="([^"]+)"[^>]*>(.*?)</a>', b, re.S | re.I)
        anchor, head = (m.group(1).split('|')[0].strip(), re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.group(2)))).strip()) if m else ('', '')
        txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', b))).replace('\xa0', ' ').strip()
        if txt:
            out.append({'centre': 'centrado' in a, 'anchor': anchor, 'head': head, 'text': txt})
    return out


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def treaty(ps, folder, art_re, title):
    """Write preamble, articles and structure of one treaty from its paragraphs; return the files written."""
    files, cur, struct, pending, pre = [], None, [], [], []
    for p in ps:
        m = re.fullmatch(art_re, p['anchor']) if p['anchor'] else None
        if m:
            n = int(m.group(1))
            rest = p['text'][len(p['head']):].strip() if p['text'].startswith(p['head']) else p['text']
            cap = re.sub(r'^ART[ÍI]CULO \d+o?\.?\s*', '', p['head']).strip()
            cur = {'n': n, 'lines': ([cap] if cap else []) + ([rest] if rest else [])}
            files.append(cur)
            if pending:
                struct.append((' / '.join(pending), n)); pending = []
        elif p['centre'] or (p['anchor'] and not re.fullmatch(r'\d+[A-Z]?', p['anchor'])):
            if cur is None and not pending and not struct and p['text'] != title and not p['anchor']:
                pre.append(p['text'])  # centred lines of the preamble block (e.g. "PREÁMBULO:")
            else:
                pending.append(p['text'])
        elif cur is None:
            pre.append(p['text'])
        else:
            cur['lines'].append(p['text'])
    write(os.path.join(folder, 'preambulo.md'), '# Preámbulo\n' + '\n'.join(pre) + '\n')
    for f in files:
        write(os.path.join(folder, 'art-%04d.md' % f['n']), '# Art. %d\n%s\n' % (f['n'], '\n'.join(f['lines'])))
    return files, struct


def readme(folder, title, url, sha, files, struct, extra):
    lines = ['# ' + title, '', extra, '', '- Fuente: <%s> (sha256 `%s`)' % (url, sha),
             '- Unidades: preámbulo y %d artículos' % len(files), '']
    if struct:
        lines += ['| Parte / capítulo | Primer artículo |', '| --- | ---: |'] + ['| %s | %d |' % (h, n) for h, n in struct] + ['']
    lines += ['| Disposición | Archivo |', '| --- | --- |', '| Preámbulo | [preambulo.md](preambulo.md) |']
    lines += ['| Art. %d | [art-%04d.md](art-%04d.md) |' % (f['n'], f['n'], f['n']) for f in files]
    write(os.path.join(folder, 'README.md'), '\n'.join(lines) + '\n')


def ley16(src):
    url = JEP + 'ley_0016_1972.htm'
    raw = fetch(src, url); ps = paras(raw)
    i = next(k for k, p in enumerate(ps) if p['text'].startswith('"CONVENCIÓN AMERICANA'))
    j = next(k for k, p in enumerate(ps) if p['text'] == 'DECLARACIONES Y RESERVAS')
    d = next(k for k, p in enumerate(ps) if p['text'].startswith('DECRETA'))
    folder = os.path.join(ROOT, 'ley', '16', '1972')
    files, struct = treaty(ps[i + 1:j], folder, r'(\d+)', '')
    write(os.path.join(folder, 'encabezado.md'), '# Encabezado\n' + '\n'.join(p['text'] for p in ps[d:i + 1]) + '\n')
    write(os.path.join(folder, 'cierre.md'), '# Declaraciones, reservas y cierre\n' + '\n'.join(p['text'] for p in ps[j:]) + '\n')
    readme(folder, 'Ley 16 de 1972 (diciembre 30): Convención Americana sobre Derechos Humanos "Pacto de San José de Costa Rica"',
           url, hashlib.sha256(raw).hexdigest(), files, struct,
           'Diario Oficial No 33.780, del 5 de febrero de 1973. Ley aprobatoria de la Convención Americana sobre Derechos '
           'Humanos, firmada en San José el 22 de noviembre de 1969; tratado del bloque de constitucionalidad (Constitución, '
           'art. 93). Texto de la Convención tal como lo transcribe la ley; encabezado y cierre (declaraciones, reservas, '
           'firmas) en [encabezado.md](encabezado.md) y [cierre.md](cierre.md).')
    return folder, len(files)


def ley74(src):
    url = JEP + 'ley_0074_1968.htm'
    raw = fetch(src, url); ps = paras(raw)
    d = next(k for k, p in enumerate(ps) if p['text'].startswith('DECRETA'))
    a = next(k for k, p in enumerate(ps) if p['text'].startswith('Los Estados Partes en el presente Pacto'))
    c = next(k for k, p in enumerate(ps) if p['text'] == 'PACTO INTERNACIONAL DE DERECHOS CIVILES Y POLÍTICOS')
    b = next(k for k, p in enumerate(ps) if p['text'].startswith('Protocolo facultativo del Pacto'))
    e = next(k for k, p in enumerate(ps) if p['text'] == 'Rama Ejecutiva del Poder Público.')
    base = os.path.join(ROOT, 'ley', '74', '1968')
    sha = hashlib.sha256(raw).hexdigest()
    out = []
    for sub, lo, hi, suf, name in (('pidesc', a, c, 'A', 'Pacto Internacional de Derechos Económicos, Sociales y Culturales'),
                                   ('pidcp', c + 1, b, 'C', 'Pacto Internacional de Derechos Civiles y Políticos'),
                                   ('protocolo-facultativo', b + 1, e, 'B', 'Protocolo Facultativo del Pacto Internacional de Derechos Civiles y Políticos')):
        folder = os.path.join(base, sub)
        files, struct = treaty(ps[lo:hi], folder, r'(\d+)' + suf, '')
        readme(folder, name + ' (Ley 74 de 1968)', url, sha, files, struct,
               'Texto aprobado por la Ley 74 de 1968 (diciembre 26), Diario Oficial No. 32.682 de 30 de diciembre de 1968; '
               'adoptado por la Asamblea General de las Naciones Unidas el 16 de diciembre de 1966. Bloque de '
               'constitucionalidad (Constitución, art. 93).')
        out.append((sub, len(files)))
    write(os.path.join(base, 'encabezado.md'), '# Encabezado\n' + '\n'.join(p['text'] for p in ps[d:a]) + '\n')
    write(os.path.join(base, 'cierre.md'), '# Cierre\n' + '\n'.join(p['text'] for p in ps[e:]) + '\n')
    write(os.path.join(base, 'README.md'),
          '# Ley 74 de 1968 (diciembre 26)\n\nPor la cual se aprueban los Pactos Internacionales de Derechos Económicos, '
          'Sociales y Culturales, de Derechos Civiles y Políticos, así como el Protocolo Facultativo de este último. '
          'Diario Oficial No. 32.682 de 30 de diciembre de 1968.\n\n- Fuente: <%s> (sha256 `%s`)\n'
          '- [encabezado.md](encabezado.md) (artículo único), [pidesc/](pidesc/README.md), [pidcp/](pidcp/README.md), '
          '[protocolo-facultativo/](protocolo-facultativo/README.md), [cierre.md](cierre.md)\n' % (url, sha))
    return base, out


def al04(src):
    url = SEN + 'acto_legislativo_04_2017.html'
    raw = fetch(src, url); ps = paras(raw)
    d = next(k for k, p in enumerate(ps) if 'DECRETA' in p['text'])
    folder = os.path.join(ROOT, 'constitution', 'acto-legislativo-04-2017')
    files, cur = [], None
    for p in ps[d + 1:]:
        if p['centre']:
            break
        m = re.fullmatch(r'(\d+)', p['anchor']) if p['anchor'] else None
        if m:
            rest = p['text'][len(p['head']):].strip()
            cap = re.sub(r'^ART[ÍI]CULO \d+o?\.?\s*', '', p['head']).strip()
            cur = {'n': int(m.group(1)), 'lines': ([cap] if cap else []) + ([rest] if rest else [])}
            files.append(cur)
        elif cur:
            cur['lines'].append(p['text'])
    for f in files:
        write(os.path.join(folder, 'art-%03d.md' % f['n']), '# Art. %d\n%s\n' % (f['n'], '\n'.join(f['lines'])))
    write(os.path.join(folder, 'README.md'),
          '# Acto Legislativo 04 de 2017 (septiembre 8)\n\nPor el cual se adiciona el artículo 361 de la Constitución '
          'Política. Diario Oficial No. 50.350 de 8 de septiembre de 2017; rige desde su promulgación (art. 3). Los '
          'parágrafos que adicionó al art. 361 siguen vigentes por remisión del parágrafo 1o. transitorio del art. 361 '
          'vigente (Acto Legislativo 05 de 2019).\n\n- Fuente: <%s> (sha256 `%s`)\n' % (url, hashlib.sha256(raw).hexdigest())
          + ''.join('- Art. %d: [art-%03d.md](art-%03d.md)\n' % (f['n'], f['n'], f['n']) for f in files))
    return folder, len(files)


def commit(paths, author, date, msg):
    name, mail = author[:-1].split(' <')
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=mail, GIT_AUTHOR_DATE=date,
               GIT_COMMITTER_NAME='Lexifina', GIT_COMMITTER_EMAIL='colombia-law@lexifina.com')
    env.pop('GIT_COMMITTER_DATE', None)
    git = ['git', '-C', ROOT, '-c', 'user.name=Lexifina', '-c', 'user.email=colombia-law@lexifina.com']
    subprocess.run(git + ['add', '--sparse'] + paths + ['tools/constitution/append.py'], check=True)
    subprocess.run(git + ['commit', '-q', '-m', msg], check=True, env=env)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--commit', action='store_true')
    a = ap.parse_args()
    os.makedirs(a.src, exist_ok=True)
    f74, n74 = ley74(a.src); print('ley 74/1968', n74)
    if a.commit:
        commit(['ley/74/1968'], 'Ley 74 de 1968 <ley-74-1968@secretariasenado.invalid>', '1970-01-01T12:00:00-0500',
               'Ley 74 de 1968: Pactos Internacionales (PIDESC, PIDCP) y Protocolo Facultativo\n\nTexto de la ley '
               'aprobatoria y de los tratados que transcribe (bloque de constitucionalidad, Constitución art. 93).\n\n'
               'In-force: 1968-12-30\nSource: %sley_0074_1968.htm\nKind: reference\n'
               'Date-note: author date clamped to 1970-01-01; true date 1968-12-30 (Diario Oficial 32.682)\n' % JEP)
    f16, n16 = ley16(a.src); print('ley 16/1972', n16)
    if a.commit:
        commit(['ley/16/1972'], 'Ley 16 de 1972 <ley-16-1972@secretariasenado.invalid>', '1973-02-05T12:00:00-0500',
               'Ley 16 de 1972: Convención Americana sobre Derechos Humanos\n\nTexto de la ley aprobatoria y de la '
               'Convención que transcribe, %d artículos (bloque de constitucionalidad, Constitución art. 93).\n\n'
               'In-force: 1973-02-05\nSource: %sley_0016_1972.htm\nKind: reference\n' % (n16, JEP))
    fal, nal = al04(a.src); print('AL 04/2017', nal)
    if a.commit:
        commit(['constitution/acto-legislativo-04-2017'], 'Acto Legislativo 4 de 2017 <al-4-2017@secretariasenado.invalid>',
               '2017-09-08T12:00:00-0500',
               'Acto Legislativo 04 de 2017 (texto propio)\n\nLos tres artículos del Acto Legislativo 04 de 2017; el art. '
               '361 vigente remite a sus parágrafos.\n\nIn-force: 2017-09-08\nSource: %sacto_legislativo_04_2017.html\n'
               'Kind: constitution\n' % SEN)


if __name__ == '__main__':
    main()
