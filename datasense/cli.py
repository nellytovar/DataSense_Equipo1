import argparse,json
from pathlib import Path
from dotenv import load_dotenv
from .core import run

def main():
    load_dotenv(); p=argparse.ArgumentParser(); p.add_argument('--csv',default='data/datos_demo.csv'); p.add_argument('--mode',choices=['demo','crewai'],default='demo'); a=p.parse_args()
    result=run(Path(a.csv).read_bytes(),a.mode,lambda *x: print(' | '.join(x)))
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
