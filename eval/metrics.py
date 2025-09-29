import json, argparse
from redactor.engine import redact

def span_f1(pred, gold):
    p = {(s["type"], s["start"], s["end"]) for s in pred}
    g = {(s["type"], s["start"], s["end"]) for s in gold}
    tp = len(p & g)
    fp = len(p - g)
    fn = len(g - p)
    prec = tp / (tp + fp) if (tp + fp) else 0
    rec = tp / (tp + fn) if (tp + fn) else 0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0
    return prec, rec, f1

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="eval/sample.jsonl")
    args = ap.parse_args()
    P = R = F = N = 0
    for line in open(args.file, "r", encoding="utf-8"):
        item = json.loads(line)
        res = redact(item["text"])
        p, r, f = span_f1(res["spans"], item["labels"])
        P += p; R += r; F += f; N += 1
    print(f"Precision: {P/N:.3f}  Recall: {R/N:.3f}  F1: {F/N:.3f}")
