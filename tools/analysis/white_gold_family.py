#!/usr/bin/env python3
"""Compare explicit related gold-formation positions; never loosen live book matching."""
import json
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.analysis.analyze_positions import Engine


def expand(spec):
    """Expand only explicitly listed histories and replies into exact positions."""
    rows = []
    for variant in spec['variants']:
        name = variant['id']
        moves = spec['prefix'] + variant['tail']
        rows.append(dict(id=name+'_gold72', moves=moves, target='6a7b',
                         pool=['6a7b','4a3b','4a5b','4c4d']))
        for reply in variant['replies']:
            rows.append(dict(id=name+'_gold32_'+reply,
                moves=moves+['6a7b',reply], target='4a3b',
                pool=['4a3b','4a5b','4c4d']))
    for check in spec.get('followup_checks', []):
        variant = next(v for v in spec['variants'] if v['id']==check['variant'])
        for reply in variant['replies']:
            rows.append(dict(id=variant['id']+'_'+check['name']+'_'+reply,
                moves=spec['prefix']+variant['tail']+['6a7b',reply],
                target=check['target'], pool=[check['target'],'4a3b','4a5b','4c4d']))
    return rows


def main():
    directory = ROOT / 'results/white-gold-family'
    directory.mkdir(parents=True, exist_ok=True)
    fixtures = expand(json.loads((ROOT / 'test/analysis/white_gold_family_positions.json').read_text()))
    binary = ROOT / 'results/defense-preference-shadow-one/runtime/bin/match'
    # This frozen diagnostic binary validates full histories, including pawn-drop mate.
    validator = ROOT / 'results/legal-entry-tools/native-test'
    def validate(histories):
        result = subprocess.run([str(validator), str(ROOT / 'bin/params.bin')],
            input=''.join('moves '+' '.join(m)+'\n' for m in histories),
            text=True, capture_output=True)
        if result.returncode:
            raise RuntimeError(result.stderr)
    validate([f['moves']+[m] for f in fixtures for m in f['pool']])
    rows = []
    for f in fixtures:
        engine = Engine(binary, 1, 512, len(f['pool']), True)
        try:
            analysis = engine.analyze(f['moves'],18,65,searchmoves=f['pool'],
                                      stop_after=55,multipv=len(f['pool']))
        finally:
            engine.close()
        candidates = analysis['candidates']
        complete = ({c['pv'][0] for c in candidates} == set(f['pool']) and
                    all(c['depth']==18 and c['score_type']=='cp' and
                        'bound' not in c.get('raw','') for c in candidates))
        gap = None
        if complete:
            scores = {c['pv'][0]:int(c['score']) for c in candidates}
            gap = max(scores.values()) - scores[f['target']]
        validate([f['moves']+c['pv'] for c in candidates])
        rows.append(dict(f,analysis=analysis,gap=gap,
                         passes_screen=complete and gap<=50))
        (directory/'comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
        print(f['id'], 'gap',gap, [(c['pv'][0],c['score'],c['depth']) for c in candidates],flush=True)


if __name__ == '__main__':
    main()
