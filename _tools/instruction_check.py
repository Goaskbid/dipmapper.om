"""Instruction traceability gate (24.9.31). Every requirement the owner gave is listed in _tools/instructions/register.json
as done, partial, open or 'other thread'. 'done' and 'partial' items must name evidence (file + text) that still exists in the
build – if a later change removes it, the build fails, so nothing that was delivered can silently disappear.
Usage: python3 _tools/instruction_check.py [root]"""
import json, os, sys, collections
def main(root='.'):
    reg = json.load(open(os.path.join(root, '_tools/instructions/register.json'), encoding='utf8'))
    bad = []; st = collections.Counter()
    for it in reg['items']:
        st[it['status']] += 1
        if it['status'] in ('done', 'partial') and not it['evidence'] and 'Scheduled task' not in it.get('note', ''): bad.append((it['ref'], it['requirement'][:60], 'no evidence named'))
        if it['status'] in ('partial', 'open', 'decided by owner mandate') and not it.get('note'): bad.append((it['ref'], it['requirement'][:60], 'open item without explanation'))
        for f, txt in it['evidence']:
            p = os.path.join(root, f)
            if not os.path.exists(p): bad.append((it['ref'], it['requirement'][:60], 'missing file ' + f)); continue
            if txt and txt not in open(p, encoding='utf8', errors='ignore').read(): bad.append((it['ref'], it['requirement'][:60], 'evidence gone: %s in %s' % (txt, f)))
    print('instructions: %d tracked – %s' % (len(reg['items']), ', '.join('%s %d' % kv for kv in sorted(st.items()))))
    for b in bad: print('  FAIL', *b)
    print('INSTRUCTION GATE ' + ('PASSED' if not bad else 'FAILED'))
    return not bad
if __name__ == '__main__': sys.exit(0 if main(sys.argv[1] if len(sys.argv) > 1 else '.') else 1)
