#!/usr/bin/env python3
"""Behavioral controls for the Increment 4-5 deterministic boundary (invented prose).

Covers: a fully judged clean run reaches Stage C PASS; a novel proposition is
quarantined, blocks acceptance, and passes once the author approves it; a weaker config needs an author relaxation recorded outside the judgment and bound to that config;
and `--stage ready` is a no-op without reconstruction artifacts. It never judges
a proposition: judgments are supplied as data, exactly as the judge would.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

import run_cases as fixtures
from run_increment3 import ROOT, load

ALL = sorted(['S1-span', 'S1-composition', 'S2-sentence', 'S2-structural',
              'S3-coverage', 'S3-overclaim', 'S4-novelty', 'S4-de-minimis'])


def run(tool):
    e = tool.engine
    tests = 0
    with tempfile.TemporaryDirectory(prefix='inc4-') as tmp:
        base = Path(tmp)

        def emitted(name):
            root = base / name; root.mkdir()
            head, ids, edges = fixtures.mint(e, root, texts=('The invented lantern glows.', 'The invented shell rests.'), edges=(('SUPPORTS', 0, 1, '—'),))
            fixtures.decisions(e, root, head, ids + edges)
            (root / 'Argument_State.md').write_text('## 1. Context and Classification\nForm: essay\nGoal: Describe invented lanterns.\nAudience:\n  Expertise: GENERAL\n  Receptivity: MIXED\n  Consequence context: LOW\n', encoding='utf-8')
            snap = tool.export_snapshot(root)
            draft = base / (name + '-draft.md'); mapping = base / (name + '-map.md')
            draft.write_bytes(b'The invented lantern glows, so the shell rests.\n')
            mapping.write_text('### Passage p-1\nSpan: paragraphs 1–1\nKind: MAPPED\nRealizes: ' + ', '.join(ids) + '\n', encoding='utf-8')
            tool.emit(root, draft, mapping, snap.ledger_count, snap.ledger_hash, hashlib.sha256(snap.packet_bytes).hexdigest())
            return root

        def record(root, name, judgment, draft_sha=None):
            judgment = dict(judgment, draft_sha256=draft_sha or hashlib.sha256((root / 'Reconstruction_Draft.md').read_bytes()).hexdigest())
            path = base / name; path.write_text(json.dumps(judgment), encoding='utf-8')
            head = e.session_snapshot(root)['head']
            return tool.record_gate(root, path, head['bundle_count'], head['terminal_hash'])

        def judgment(checks=ALL, window=3, violations=(), novel=()):
            return {'judge': 'fixture-judge/1', 'config': {'schema': 'gate-config/1', 'checks': list(checks), 'span_window': window},
                    'violations': list(violations), 'novel': list(novel)}

        def author_relaxation(root, path, reason):
            with patch.object(sys.stdin, 'isatty', return_value=True), patch('builtins.input', return_value='yes'):
                return tool.record_relaxation(root, path, reason)

        def expect(code, call):
            try:
                call()
            except e.ApprovalGraphError as exc:
                assert exc.code == code, exc.code
            else:
                raise AssertionError(code + ' not raised')

        # 1. Not opted in: ordinary /ready.
        plain = base / 'plain'; plain.mkdir()
        assert e.validate_project(plain, 'ready')['verdict'] == 'NOT-APPLICABLE'
        tests += 1

        # 2. Clean judged run -> Stage C PASS, and /ready passes on it.
        root = emitted('clean')
        assert e.validate_project(root, 'ready')['verdict'] == 'ACTION-REQUIRED'  # unjudged receipt
        assert record(root, 'j1.json', judgment())['verdict'] == 'PASS'
        result = e.validate_project(root, 'ready')
        assert result['verdict'] == 'PASS', result
        # A judgment written for another draft is refused.
        try:
            record(root, 'j1s.json', judgment(), draft_sha='0' * 64)
        except e.ApprovalGraphError as exc:
            assert exc.code == 'JUDGMENT-STALE', exc.code
        else:
            raise AssertionError('stale judgment accepted')
        tests += 1

        # 3. Re-judging with a weaker config needs the author's recorded relaxation for that exact config.
        expect('RELAXATION-REQUIRED', lambda: record(root, 'j2.json', judgment(window=1)))
        # The judge cannot grant itself one inside its own judgment.
        expect('JUDGMENT-GRAMMAR', lambda: record(root, 'j2b.json', dict(judgment(window=1), relaxation={'timestamp': fixtures.STAMP, 'reason': 'self-granted'})))
        weak = base / 'weak.json'; weak.write_text(json.dumps(judgment(window=1)), encoding='utf-8')
        # An author sign-off for a different weaker config does not carry over.
        other = base / 'other.json'; other.write_text(json.dumps(judgment(window=2)), encoding='utf-8')
        author_relaxation(root, other, 'Author accepts a span window of two.')
        expect('RELAXATION-REQUIRED', lambda: record(root, 'j2c.json', judgment(window=1)))
        author_relaxation(root, weak, 'Author accepts a narrower span window.')
        relaxed = record(root, 'j3.json', judgment(window=1))
        assert relaxed['verdict'] == 'PASS' and e.validate_project(root, 'acceptance')['verdict'] == 'PASS'
        receipt = root / 'Reconstruction_Receipt.md'
        text = receipt.read_text(encoding='utf-8')
        assert 'Author accepts a narrower span window. | span_window' in text
        receipt.write_text(text.replace('| span_window', '| checks'), encoding='utf-8')
        codes = {f['code'] for f in e.validate_project(root, 'acceptance')['findings']}
        assert 'RELAXATION-MISMATCH' in codes, codes
        # A relaxation line typed into the receipt with no author record fails Stage C.
        receipt.write_text(text.replace('Author accepts a narrower span window.', 'Agent wrote this.'), encoding='utf-8')
        codes = {f['code'] for f in e.validate_project(root, 'acceptance')['findings']}
        assert 'RELAXATION-UNRECORDED' in codes, codes
        receipt.write_text(text, encoding='utf-8')
        # A config that is not weaker needs no relaxation and cannot record one.
        strong = base / 'strong.json'; strong.write_text(json.dumps(judgment(window=5)), encoding='utf-8')
        expect('RELAXATION-UNNEEDED', lambda: author_relaxation(root, strong, 'unneeded'))
        tests += 1

        # 4. A novel proposition is quarantined PENDING and blocks acceptance.
        root = emitted('novel')
        out = record(root, 'j4.json', judgment(novel=[{'proposition': {'type': 'CLAIM', 'text': 'The invented shell is old.'},
                                                       'spans': '"so the shell rests" — p1', 'judgment': 'asserts an unapproved claim'}]))
        assert out['verdict'] == 'ACTION-REQUIRED' and out['quarantined'] == 1
        codes = {f['code'] for f in e.validate_project(root, 'acceptance')['findings']}
        assert {'PENDING-RECORDS', 'OPEN-VIOLATION'} <= codes, codes
        # The author approves the quarantined claim; the gate re-runs on the same draft and passes.
        pending = [r['id'] for r in e.session_snapshot(root)['records'] if r['approval'] == 'PENDING']
        e.adjudicate(root, {'action': 'approve', 'record_id': pending[0], 'expected_head': e.session_snapshot(root)['head'],
                            'timestamp': fixtures.STAMP, 'inclusion': 'OPTIONAL'})
        assert record(root, 'j4b.json', judgment())['verdict'] == 'PASS'
        assert e.validate_project(root, 'acceptance')['verdict'] == 'PASS'
        tests += 1

        # 5. An incomplete check set can never record or validate as PASS.
        root = emitted('partial')
        assert record(root, 'j5.json', judgment(checks=['S1-span', 'S3-coverage']))['verdict'] == 'ACTION-REQUIRED'
        receipt = root / 'Reconstruction_Receipt.md'
        receipt.write_text(receipt.read_text(encoding='utf-8').replace('Verdict: ACTION-REQUIRED', 'Verdict: PASS'), encoding='utf-8')
        assert 'GATE-RUN-INCOMPLETE' in {f['code'] for f in e.validate_project(root, 'acceptance')['findings']}
        tests += 1
    return tests


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--engine', type=Path, default=ROOT / 'plugins/apodictic/scripts/reconstruction_draft.py')
    args = parser.parse_args()
    print('Increment 4-5 engine controls passed:', run(load(args.engine.resolve())))
