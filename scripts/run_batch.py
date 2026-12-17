#!/usr/bin/env python3
"""Toplu yayın (docs/OTOMASYON-KURALLARI.md). Her zamanlanmış çalışma bunu kullanır.

Kullanım: run_batch.py <id> [<id> ...]      verilen ürünler (içerik dosyası hazır olanlar)
          run_batch.py --ready              içeriği hazır, henüz işlenmemiş tüm ürünler
          --dry-run                         yalnız kapılar + API okuma, hiçbir şey yazılmaz
          --limit N                         en fazla N ürün (varsayılan: state/limits.json günlük tavan)
Sigortalar: STOP dosyası varsa hiç başlamaz; art arda 3 hata ya da hatalar %10'u aşarsa STOP oluşturur.
İşlenmiş ürün asla tekrar işlenmez (progress.json).
"""
import argparse, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from common import (stopped, make_stop, progress, save_json, state_pull, state_push, report_line,
                    load_json, now_tr, ApiError)
from publish_product import publish


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--ready", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()

    state_pull()
    if stopped():
        print("STOP dosyası var: çalışma yapılmadı.")
        return 0
    prog = progress()
    ids = a.ids or (sorted((f.stem for f in (ROOT / "content").glob("*.json")), key=int) if a.ready else [])
    todo = [i for i in ids if str(i) not in prog["done"] and str(i) not in prog["review"]]
    limit = a.limit or load_json("limits.json", {}).get("daily_cap", 20)
    todo = todo[:limit]
    print(f"{len(todo)} ürün işlenecek{' (KURU DENEME)' if a.dry_run else ''}: {' '.join(map(str, todo))}")

    ok = rev = err = consec = 0
    for n, pid in enumerate(todo, 1):
        try:
            status, info = publish(pid, dry_run=a.dry_run)
        except ApiError as e:
            status, info = "error", f"API: {e}"
        except Exception as e:  # beklenmeyen: güvenli tarafta kal
            status, info = "error", f"{type(e).__name__}: {e}"
        print(f"[{n}/{len(todo)}] {pid} {status.upper()} {info}", flush=True)
        if a.dry_run:
            ok += status == "ok"; rev += status == "review"; err += status == "error"
            continue
        prog = progress()
        if status == "ok":
            ok += 1; consec = 0
            prog["done"][str(pid)] = {"at": f"{now_tr():%Y-%m-%d %H:%M}", "note": info}
            save_json("progress.json", prog)
        elif status == "review":
            rev += 1; consec = 0  # add_review zaten yazdı
        else:
            err += 1; consec += 1
            prog.setdefault("errors", {})[str(pid)] = {"at": f"{now_tr():%Y-%m-%d %H:%M}", "error": info}
            save_json("progress.json", prog)
        state_push(f"ürün {pid}: {status}")
        if stopped():
            report_line(f"- **DURDURULDU** {now_tr():%H:%M}: STOP oluştu ({pid}: {info})")
            state_push("STOP")
            print("STOP oluştu: çalışma durdu.")
            break
        if consec >= 3 or (n >= 10 and err / n > 0.10):
            make_stop(f"sigorta: {err} hata / {n} ürün (art arda {consec})")
            report_line(f"- **DURDURULDU** {now_tr():%H:%M}: {err} hata / {n} ürün. STOP oluşturuldu.")
            state_push("STOP: hata sigortası")
            print("SİGORTA ATTI: STOP oluşturuldu.")
            break
    summary = f"- {now_tr():%H:%M} çalışma: {ok} güncellendi, {rev} incelemeye düştü, {err} hata"
    print(summary)
    if not a.dry_run and todo:
        report_line(summary)
        state_push("günlük özet")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
