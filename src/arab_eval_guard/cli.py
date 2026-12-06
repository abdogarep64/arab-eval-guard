import argparse
import json
from . import evaluate

def main():
    p=argparse.ArgumentParser(description='Audit Arabic JSONL responses')
    p.add_argument('file')
    args=p.parse_args()
    failed=False
    try:
        with open(args.file,encoding='utf-8') as f:
            for n,line in enumerate(f,1):
                if not line.strip(): continue
                row=json.loads(line)
                result=evaluate(row['response'],row.get('dialect','msa'))
                print(json.dumps({'id':row.get('id',n),**result},ensure_ascii=False))
                failed |= not result['passed']
    except (OSError,ValueError,TypeError,KeyError) as e:
        p.exit(2,f'Invalid input: {e}\n')
    return int(failed)

if __name__=='__main__': raise SystemExit(main())
