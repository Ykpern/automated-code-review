"""Review a batch of Python modules, classify review findings by issue type, capture syntax errors and create a prioritized review queue."""
from collections import Counter
from review_rules import review

def base_run(data):
    rows = []
    rules = Counter()
    for filename, source in data['sources'].items():
        try:
            issues = [{'line': line, 'message': message} for line, message in review(source)]
            rules.update((x['message'] for x in issues))
            rows.append({'file': filename, 'issues': issues, 'valid': True})
        except SyntaxError as exc:
            rows.append({'file': filename, 'issues': [{'line': exc.lineno, 'message': exc.msg}], 'valid': False})
    return {'files': rows, 'rule_counts': dict(rules), 'priority': [r['file'] for r in sorted(rows, key=lambda x: (x['valid'], -len(x['issues']), x['file'])) if r['issues']]}


from ast_risk_index import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
