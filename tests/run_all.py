#!/usr/bin/env python3
"""Cross-platform discovery; preserve all failures and the actual exit status."""
import argparse
import json
import platform
import sys
import unittest
from pathlib import Path


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--json',type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    if args.json:
        sys.path.insert(0,str(root/'tools'))
        from lf1_decrypt_verify import validate_output_path
        try:
            validate_output_path(args.json,root/'firmware/original/LF1__V12.bin')
        except ValueError as exc:
            parser.error(str(exc))
    suite=unittest.defaultTestLoader.discover(str(root/'tests'),pattern='test_*.py')
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if args.json:
        dest=args.json.resolve()
        dest.write_text(json.dumps({
            'python':platform.python_version(), 'executable':sys.executable,
            'tests_run':result.testsRun,'passed':result.testsRun-len(result.skipped)-len(result.errors)-len(result.failures),
            'skipped':[{'test':str(t),'reason':reason} for t,reason in result.skipped],
            'errors':[{'test':str(t),'traceback':tb} for t,tb in result.errors],
            'failures':[{'test':str(t),'traceback':tb} for t,tb in result.failures],
            'successful':result.wasSuccessful()},indent=2)+'\n',encoding='utf-8')
    return 0 if result.wasSuccessful() else 1


if __name__=='__main__':
    raise SystemExit(main())
