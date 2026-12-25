import io,json,pathlib,unittest
root=pathlib.Path(__file__).resolve().parent.parent
stream=io.StringIO()
suite=unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_*.py')
result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
print(stream.getvalue())
output=root/'build';output.mkdir(exist_ok=True)
data={'passed':result.wasSuccessful(),'tests_run':result.testsRun,
      'failures':[detail for _,detail in result.failures],
      'errors':[detail for _,detail in result.errors]}
(output/'unit-results.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
raise SystemExit(0 if data['passed'] else 1)

