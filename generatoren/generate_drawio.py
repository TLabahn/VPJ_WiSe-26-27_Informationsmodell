"""Generate an editable UML-like draw.io overview from local JSON schemas.
Usage: py scripts/generate_drawio.py schemas diagramme/Informationsmodell.drawio
       py scripts/generate_drawio.py schemas/AGVProzessdaten.schema.json diagramme/AGVProzessdaten.drawio
No third-party packages required. Supports a deliberately limited schema subset.

Aisführen mit: py generatoren/generate_drawio.py schemas/<quellschema.schema.json> generiert/<name_der_zieldatei.drawio>
"""
import argparse
import json
from pathlib import Path
from urllib.parse import unquote, urljoin, urldefrag
import xml.etree.ElementTree as ET


def generate(source, output):
    source = source.resolve()
    if source.is_file():
        selected = (source, '')
        files = sorted(set(source.parent.rglob('*.schema.json')) | {source})
    elif source.is_dir():
        selected = None
        files = sorted(source.rglob('*.schema.json'))
    else:
        raise SystemExit(f'Quelle nicht gefunden: {source}')
    if not files:
        raise SystemExit(f'Keine *.schema.json in {source} gefunden.')
    nodes, aliases, warnings = {}, {}, set()

    def register(path, schema, pointer='', name=None, base=None):
        if not isinstance(schema, dict):
            return
        key = (path, pointer)
        base = urljoin(base or path.as_uri(), schema.get('$id', ''))
        label = name or schema.get('title') or path.name.removesuffix('.schema.json')
        nodes[key] = (schema, label, base)
        aliases[path.as_uri() + ('#' + pointer if pointer else '')] = key
        if not pointer or '$id' in schema:
            aliases[base] = key
        for field in ('$defs', 'definitions'):
            for n, s in schema.get(field, {}).items():
                escaped = n.replace('~', '~0').replace('/', '~1')
                register(path, s, pointer + '/' + field + '/' + escaped, n, base)

    for path in files:
        path = path.resolve()
        register(path, json.loads(path.read_text(encoding='utf-8-sig')))
    # Map pointers relative to the document's declared identifier as well.
    for key in nodes:
        path, pointer = key
        if pointer:
            aliases[nodes[(path, '')][2] + '#' + pointer] = key

    def resolve(key, ref):
        base = nodes[key][2]
        uri, fragment = urldefrag(urljoin(base, ref))
        target = aliases.get(uri + ('#' + unquote(fragment) if fragment else ''))
        if target is None:
            warnings.add(f'Nicht aufgeloester Verweis: {nodes[key][1]} -> {ref}')
        return target

    def type_name(key, s):
        if not isinstance(s, dict):
            return 'any' if s else 'never'
        if '$ref' in s:
            target = resolve(key, s['$ref'])
            return nodes[target][1] if target else s['$ref']
        for op in ('anyOf', 'oneOf', 'allOf'):
            if op in s:
                sep = ' & ' if op == 'allOf' else ' | '
                return sep.join(type_name(key, x) for x in s[op])
        t = s.get('type', 'object' if 'properties' in s else 'any')
        if isinstance(t, list):
            return ' | '.join(type_name(key, {**s, 'type': x}) for x in t)
        if t == 'array':
            return 'array<' + type_name(key, s.get('items', {})) + '>'
        return s.get('format', t) if t == 'string' else t

    def refs(key, s):
        if not isinstance(s, dict):
            return set()
        result = set()
        if '$ref' in s:
            target = resolve(key, s['$ref'])
            if target:
                result.add(target)
        for op in ('anyOf', 'oneOf', 'allOf'):
            for sub in s.get(op, []):
                result.update(refs(key, sub))
        if 'items' in s:
            result.update(refs(key, s['items']))
        return result

    def members(s):
        props = dict(s.get('properties', {}))
        required = set(s.get('required', []))
        for sub in s.get('allOf', []):
            if isinstance(sub, dict):
                p, r = members(sub)
                props.update(p)
                required.update(r)
        return props, required

    def bases(s):
        for sub in s.get('allOf', []):
            if isinstance(sub, dict):
                if '$ref' in sub:
                    yield sub['$ref']
                yield from bases(sub)

    # For single-file mode retain only the selected schema and the
    # transitive dependencies represented by this diagram generator.
    if selected is not None:
        if selected not in nodes:
            raise SystemExit(f'Kein unterstuetztes Objekt-Schema: {source}')
        keep, pending = set(), [selected]
        while pending:
            key = pending.pop()
            if key in keep:
                continue
            keep.add(key)
            schema = nodes[key][0]
            props, _ = members(schema)
            dependencies = set()
            for spec in props.values():
                dependencies.update(refs(key, spec))
            for ref in bases(schema):
                target = resolve(key, ref)
                if target:
                    dependencies.add(target)
            pending.extend(dependencies - keep)
        nodes = {key: value for key, value in nodes.items() if key in keep}
        aliases = {uri: key for uri, key in aliases.items() if key in keep}

    mx = ET.Element('mxfile', host='app.diagrams.net', compressed='false')
    diagram = ET.SubElement(mx, 'diagram', id='model', name=nodes[selected][1] if selected is not None else 'Informationsmodell')
    graph = ET.SubElement(diagram, 'mxGraphModel', grid='1', gridSize='10', page='1', pageWidth='1800', pageHeight='1200')
    root = ET.SubElement(graph, 'root')
    ET.SubElement(root, 'mxCell', id='0')
    ET.SubElement(root, 'mxCell', id='1', parent='0')
    ids = {key: f'c{i}' for i, key in enumerate(nodes, 2)}

    def vertex(id_, value, style, parent, x, y, w, h):
        cell = ET.SubElement(root, 'mxCell', id=id_, value=value, style=style, vertex='1', parent=parent)
        ET.SubElement(cell, 'mxGeometry', x=str(x), y=str(y), width=str(w), height=str(h), **{'as':'geometry'})

    edges = []
    x, y, rowheight = 40, 40, 0
    for i, (key, (s, name, _)) in enumerate(nodes.items()):
        props, required = members(s)
        rows = []
        if 'enum' in s:
            header = '«enumeration»\n' + name
            rows = [str(v) for v in s['enum']]
        else:
            header = name
            for prop, spec in props.items():
                mult = '1' if prop in required else '0..1'
                rows.append(f'{prop}: {type_name(key, spec)} [{mult}]')
                for target in sorted(refs(key, spec)):
                    edges.append((key, target, prop, False))
            if not props and 'type' in s and s['type'] != 'object':
                rows.append(type_name(key, s))
        for ref in bases(s):
            target = resolve(key, ref)
            if target:
                edges.append((key, target, 'allOf', True))
        if any(isinstance(v, dict) and 'required' in v for op in ('anyOf','oneOf') for v in s.get(op, [])):
            rows.append('«bedingte Pflichtfelder: siehe Schema»')
        width = max(270, 8 * max([len(name)] + [len(r) for r in rows]) + 30)
        height = 50 + 25 * max(1, len(rows))
        if i and i % 3 == 0:
            x, y, rowheight = 40, y + rowheight + 120, 0
        id_ = ids[key]
        vertex(id_, '', 'rounded=0;fillColor=#ffffff;strokeColor=#40566b;container=1;collapsible=0;', '1', x, y, width, height)
        vertex(id_+'h', header, 'rounded=0;fillColor=#dbeafe;strokeColor=#40566b;fontColor=#172b42;fontStyle=1;whiteSpace=wrap;html=0;', id_, 0, 0, width, 45)
        vertex(id_+'b', '\n'.join(rows), 'text;strokeColor=none;fillColor=none;fontColor=#172b42;align=left;verticalAlign=top;spacingLeft=8;spacingTop=5;fontSize=12;whiteSpace=wrap;html=0;', id_, 0, 45, width, height-45)
        x += width + 100
        rowheight = max(rowheight, height)
    for i, (start, end, label, generalization) in enumerate(dict.fromkeys(edges)):
        style = 'edgeStyle=orthogonalEdgeStyle;rounded=0;html=0;strokeColor=#40566b;'
        style += 'endArrow=block;endFill=0;' if generalization else 'endArrow=open;dashed=1;'
        edge = ET.SubElement(root, 'mxCell', id=f'e{i}', value=label, style=style, edge='1', parent='1', source=ids[start], target=ids[end])
        ET.SubElement(edge, 'mxGeometry', relative='1', **{'as':'geometry'})
    output.parent.mkdir(parents=True, exist_ok=True)
    ET.indent(mx)
    ET.ElementTree(mx).write(output, encoding='utf-8', xml_declaration=True)
    print(f'{output}: {len(nodes)} Elemente, {len(set(edges))} Beziehungen')
    for warning in sorted(warnings):
        print('WARNUNG:', warning)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Ordner mit JSON-Schemata oder einzelne Schema-Datei')
    parser.add_argument('output', type=Path, help='Zielpfad der .drawio-Datei')
    args = parser.parse_args()
    generate(args.source, args.output)
