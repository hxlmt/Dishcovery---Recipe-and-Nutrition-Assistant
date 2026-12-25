import json,os,pathlib,subprocess,tempfile
root=pathlib.Path(__file__).resolve().parent.parent
build=root/'build';build.mkdir(exist_ok=True)
exe=root/'dist'/'Dishcovery.exe'
report=build/'frozen-results.json'
with tempfile.TemporaryDirectory(prefix='frozen-test-',dir=build) as directory:
    directory=pathlib.Path(directory).resolve()
    assert directory.is_relative_to(build.resolve())
    env=os.environ.copy()
    env['DISHCOVERY_DATA_DIR']=str(directory/'data')
    env['PATH']=str(pathlib.Path(os.environ['SystemRoot'])/'System32')
    for variable in ('PYTHONHOME','PYTHONPATH'):env.pop(variable,None)
    process=subprocess.run([str(exe),'--self-test',str(report)],env=env,cwd=directory,timeout=60)
    data=json.loads(report.read_text(encoding='utf-8'))
    print(json.dumps(data,indent=2))
    assert process.returncode==0 and data['passed'],process.returncode
print('Frozen EXE passed with System32-only PATH and a separate writable data directory.')

