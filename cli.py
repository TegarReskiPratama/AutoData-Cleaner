import argparse
import json
from pathlib import Path
from src.cleaner import CleanOptions, clean, read_csv

def main():
    p = argparse.ArgumentParser(description="Clean a CSV without changing the source file.")
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--missing", choices=["keep","drop","impute"], default="keep")
    p.add_argument("--keep-duplicates", action="store_true")
    p.add_argument("--no-strip", action="store_true")
    p.add_argument("--normalize", action="store_true")
    p.add_argument("--report", type=Path)
    a=p.parse_args()
    if a.input.resolve() == a.output.resolve() or (a.report and a.report.resolve() in {a.input.resolve(),a.output.resolve()}):
        p.error("Input, output and report must be distinct files.")
    result, report=clean(read_csv(a.input),CleanOptions(not a.no_strip,a.missing,not a.keep_duplicates,a.normalize))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    result.to_csv(a.output,index=False)
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True)
        a.report.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
