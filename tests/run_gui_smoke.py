import json,os,pathlib,subprocess,sys,tempfile
root=pathlib.Path(__file__).resolve().parent.parent
output=root/'build';output.mkdir(exist_ok=True)
report=output/'gui-results.json'
report.unlink(missing_ok=True)
with tempfile.TemporaryDirectory(prefix='dishcovery-test-',dir=output) as directory:
    assert pathlib.Path(directory).resolve().is_relative_to(output.resolve())
    env=os.environ.copy();env['DISHCOVERY_DATA_DIR']=directory
    process=subprocess.run([sys.executable,str(root/'a_mainRun.py'),'--self-test',str(report)],env=env,cwd=directory,capture_output=True,text=True,timeout=45)
    print(process.stdout)
    if process.stderr:print(process.stderr)
    if process.returncode:raise SystemExit(process.returncode)
    data=json.loads(report.read_text(encoding='utf-8'))
    print(json.dumps(data,indent=2))
    if process.returncode or not data['passed']:raise SystemExit(1)

