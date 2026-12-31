"""스캔 결과를 expected.json 과 대조한다. 다른 점이 있으면 종료 코드 1.
사용: python3 tools/check.py <libraryOutput.json | *_scanOutput.zip> [--no-dev]
--no-dev: 개발용 의존성을 제외하고 스캔한 결과를 대조할 때"""
import json
import sys
import zipfile
from pathlib import Path

NO_DEV = '--no-dev' in sys.argv
ROOT = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1])
if src.suffix == '.zip':
    with zipfile.ZipFile(src) as z:
        name = next(n for n in z.namelist() if n.endswith('libraryOutput.json'))
        out = json.loads(z.read(name))
else:
    out = json.loads(src.read_text())

expected = json.loads((ROOT / 'expected.json').read_text())['folders']
actual = {}
for f in out['dependencies']:
    folder = f['file'].split('/')[0]
    for d in f['dependencies']:
        full = f"{d['groupId']}/{d['artifactId']}" if d.get('groupId') else d['artifactId']
        actual.setdefault(folder, {})[(full, d['version'])] = (
            'direct' if d['depth'] == 1 else 'transitive',
            d.get('dependedBy', {}).get('artifactId'),
            'dev' if d.get('scope') == 'dev' else 'prod')

bad = 0
for folder in sorted(set(expected) | set(actual)):
    want = {(p['name'], p['version']): (p['relation'], p.get('parent'), p['scope'])
            for p in expected.get(folder, {}).get('packages', [])
            if not (NO_DEV and p['scope'] == 'dev')}
    have = actual.get(folder, {})
    diffs = [f'빠짐 {n}@{v}' for n, v in sorted(want.keys() - have.keys())]
    diffs += [f'더 나옴 {n}@{v}' for n, v in sorted(have.keys() - want.keys())]
    for k in sorted(want.keys() & have.keys()):
        for label, w, h in zip(('직접/하위', '부모', '개발용'), want[k], have[k]):
            if w != h:
                diffs.append(f'{k[0]}@{k[1]} {label}: 정답 {w}, 결과 {h}')
    bad += len(diffs)
    print(f"{'일치' if not diffs else '다름'}  {folder}  ({len(want)}개 중 {len(want.keys() & have.keys())}개 버전 일치)")
    for d in diffs:
        print('      -', d)
sys.exit(1 if bad else 0)
