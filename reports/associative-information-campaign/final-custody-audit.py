"""Bounded final file/source/resource audit. No scientific arrays or model calls."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
CAMPAIGN = BASE / 'reports/associative-information-campaign'
START = '4cc832c'
REFS = ['codex/associative-information-' + x for x in ('campaign', 'a', 'b', 'r2-a', 'r2-b')]


def git(*args, cwd=BASE):
    return subprocess.check_output(['git', *args], cwd=cwd, text=True)


def count(paths):
    paths = {p for p in paths if p.is_file() and not p.is_symlink()}
    stats = [p.stat() for p in paths]
    return {'files': len(stats), 'logical_bytes': sum(s.st_size for s in stats),
            'allocated_bytes': sum(s.st_blocks * 512 for s in stats)}


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    output = Path(sys.argv[1])
    if output.exists():
        raise SystemExit('Exclusive audit output already exists')
    for version in (1, 2):
        lock = json.loads((CAMPAIGN / f'source-freeze-v{version}.json').read_text())
        for path, value in lock['source_hashes'].items():
            assert sha(BASE / path) == value, path
    manifest_specs = [
        ('reports/associative-information-a/archive-manifest.json', 'A'),
        ('reports/associative-information-b/analysis/raw-manifest.json', 'B'),
        ('reports/associative-information-r2-a/raw-manifest.json', 'R2-A'),
        ('reports/associative-information-r2-b/raw-manifest.json', 'R2-B'),
    ]
    raw_summary = {}
    for manifest, track in manifest_specs:
        d = json.loads((BASE / manifest).read_text())['files']
        folder = BASE / 'runs/associative-information' / track
        files = {p.relative_to(folder).as_posix(): p for p in folder.rglob('*') if p.is_file()}
        assert set(files) == set(d), (track, 'inventory differs')
        for name, info in d.items():
            assert files[name].stat().st_size == info['bytes'] and sha(files[name]) == info['sha256'], name
        raw_summary[track] = count(files.values())
    worktrees = {t: BASE.parent / ('soam-info-' + t.lower()) for t in 'AB'}
    gross = {t: count(w.rglob('*')) for t, w in worktrees.items()}
    attributable = {}
    for label, folder in [('main', BASE), *worktrees.items()]:
        names = set(git('diff', '--name-only', START, 'HEAD', cwd=folder).splitlines())
        names.update(n for n in git('ls-files', '--others', '--exclude-standard', cwd=folder).splitlines()
                     if n.startswith(('reports/associative-information', 'reports/ASSOCIATIVE_INFORMATION',
                                      'docs/ASSOCIATIVE_INFORMATION', 'soam/associative_information',
                                      'tests/test_associative_information')))
        attributable[label] = count(folder / n for n in names)
    ids = {line.split()[0] for line in git('rev-list', '--objects', *REFS, '^' + START).splitlines()}
    objects = [BASE / '.git/objects' / oid[:2] / oid[2:] for oid in ids]
    assert all(p.exists() for p in objects), 'New object packed/missing; allocation needs separate audit'
    objects_summary = count(objects)
    raw_bytes = sum(v['allocated_bytes'] for v in raw_summary.values())
    attributable_bytes = raw_bytes + sum(v['allocated_bytes'] for v in attributable.values()) + objects_summary['allocated_bytes']
    gross_bytes = raw_bytes + sum(v['allocated_bytes'] for v in gross.values()) + attributable['main']['allocated_bytes'] + objects_summary['allocated_bytes']
    result = {
        'source': git('rev-parse', 'HEAD').strip(), 'script_sha256': sha(Path(__file__)),
        'scope': 'Source/file SHA checks and filesystem/Git metadata only; zero fits, model calls or scientific array evaluation',
        'all_source_and_raw_hashes_match': True, 'raw': raw_summary,
        'attributable_changed_files_per_checkout': attributable,
        'whole_isolated_worktrees_including_historical_copies': gross,
        'new_reachable_loose_git_objects': objects_summary,
        'attributable_experimental_allocated_bytes_snapshot': attributable_bytes,
        'gross_allocated_bytes_including_historical_checkouts_snapshot': gross_bytes,
        'closeout_record_headroom_bytes': 1048576,
        'gross_upper_bound_with_closeout_headroom': gross_bytes + 1048576,
        'limit_bytes': 536870912,
        'measurement_limits': 'Snapshots count logical size and st_blocks, not APFS shared-extents dedup. Symlinks excluded from file payload. Unchanged historical main objects excluded. Gross includes entire copied historical worktrees and caches. One MiB bounds this audit output, supervisor receipt and closeout text still to be written.',
    }
    assert result['gross_upper_bound_with_closeout_headroom'] < result['limit_bytes']
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ('all_source_and_raw_hashes_match', 'attributable_experimental_allocated_bytes_snapshot', 'gross_upper_bound_with_closeout_headroom')}))


if __name__ == '__main__':
    main()
