from pathlib import Path
import os
import subprocess
import sys


def run_cmd(args):
    env = os.environ.copy()
    src = str(Path.cwd() / 'src')
    env['PYTHONPATH'] = src + os.pathsep + env.get('PYTHONPATH', '')
    return subprocess.run([sys.executable, '-m', 'aavdonorqc.cli', *args], check=True, text=True, capture_output=True, env=env)


def test_cli_smoke_run(tmp_path):
    run_cmd(['smoke-run', '--workdir', str(tmp_path / 'smoke'), '--force'])
    out = tmp_path / 'smoke' / 'out'
    assert (out / 'structural_calls.tsv').exists()
    assert (out / 'typeabc_calls.tsv').exists()
    assert (out / 'itr_calls.tsv').exists()
    assert (out / 'source_audit.tsv').exists()
    assert 'Smoke test completed' in (out / 'SMOKE_TEST_DONE.txt').read_text()


def test_cli_manifest_check(tmp_path):
    out = tmp_path / 'manifest_qc.tsv'
    run_cmd(['manifest-check', '--manifest', 'examples/smoke/manifest.tsv', '--root', 'examples/smoke', '--out', str(out)])
    txt = out.read_text()
    assert 'required_columns\tPASS' in txt
    assert 'referenced_files_exist\tPASS' in txt


def test_freeze_qc(tmp_path):
    file1 = tmp_path / 'x.tsv'
    file1.write_text('a\n1\n')
    outdir = tmp_path / 'qc'
    run_cmd(['freeze-qc', '--files', str(file1), '--outdir', str(outdir)])
    assert (outdir / 'freeze_file_manifest.tsv').exists()
    assert (outdir / 'freeze_qc_summary.json').exists()
