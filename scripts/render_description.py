#!/usr/bin/env python3
"""Mutlu Balıkçılık ürün açıklaması şablonu (inline CSS; İdeaSoft <style> etiketini güvenilir taşımaz).

Kullanım: render_description.py icerik.json > aciklama.html
İçerik JSON alanları:
  title, lead, chips[[etiket,değer]], scene_title, scene, features[[başlık,metin]],
  tip, usage_title, usage, targets[], specs[[ad,değer]], faq[[soru,cevap]], closing
Kurallar: açıklamada H1 YOK (tema ürün adını H1 basar). Bölüm başlıkları H2, alt başlıklar H3.
"""
import html, json, sys

E = html.escape
# Mutlu Balıkçılık logo renkleri: lacivert #172F5A, sarı #EAAC1F, siyah #1D1C1F
INK, SEA, YELLOW, SAND, LINE, MUTED = "#1D1C1F", "#172F5A", "#EAAC1F", "#F3F5F9", "#DDE2EC", "#55595F"
CREAM = "#FFF7E1"
WRAP = (f"max-width:1180px;width:100%;margin:0 auto;font-family:inherit;color:{INK};"
        "line-height:1.65;box-sizing:border-box;overflow-wrap:break-word;")
H2 = f"font-size:24px;line-height:1.3;font-weight:700;color:{INK};margin:0 0 14px;"
SEC = "margin:0 0 30px;"


def hero(c):
    chips = "".join(
        f'<div style="flex:1 1 140px;min-width:0;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);'
        f'border-radius:12px;padding:12px 14px;box-sizing:border-box;">'
        f'<div style="font-size:12px;letter-spacing:.5px;text-transform:uppercase;color:#F3CF6E;">{E(k)}</div>'
        f'<div style="font-size:18px;font-weight:700;color:#fff;">{E(v)}</div></div>' for k, v in c.get("chips", []))
    return (f'<div style="background:{SEA};border-left:6px solid {YELLOW};border-radius:14px;padding:26px 22px;'
            f'margin:0 0 30px;box-sizing:border-box;color:#fff;">'
            f'<h2 style="font-size:26px;line-height:1.3;font-weight:700;color:#fff;margin:0 0 10px;">{E(c["title"])}</h2>'
            f'<p style="margin:0 0 18px;font-size:16px;color:#E4E9F2;">{c["lead"]}</p>'
            f'<div style="display:flex;flex-wrap:wrap;gap:10px;">{chips}</div></div>')


def scene(c):
    if not c.get("scene"):
        return ""
    return (f'<div style="{SEC}background:{SAND};border-radius:14px;padding:22px;box-sizing:border-box;">'
            f'<h2 style="{H2}">{E(c["scene_title"])}</h2>'
            f'<p style="margin:0;font-size:16px;font-style:italic;color:#3A3A3F;">{c["scene"]}</p></div>')


def features(c):
    rows = "".join(
        f'<div style="flex:1 1 300px;min-width:0;display:flex;gap:12px;padding:14px 0;border-bottom:1px solid {LINE};box-sizing:border-box;">'
        f'<div style="flex:0 0 26px;height:26px;border-radius:50%;background:{YELLOW};color:{SEA};font-weight:700;'
        f'text-align:center;line-height:26px;font-size:15px;">&#10003;</div>'
        f'<div><h3 style="font-size:16px;font-weight:700;margin:0 0 4px;color:{INK};">{E(t)}</h3>'
        f'<p style="margin:0;font-size:15px;color:{MUTED};">{d}</p></div></div>' for t, d in c["features"])
    return (f'<div style="{SEC}"><h2 style="{H2}">Neden Bu Ürün?</h2>'
            f'<div style="display:flex;flex-wrap:wrap;column-gap:28px;">{rows}</div></div>')


def tip(c):
    tips = c.get("tips") or ([c["tip"]] if c.get("tip") else [])
    if not tips:
        return ""
    items = "".join(
        f'<div style="display:flex;gap:12px;margin:0 0 12px;">'
        f'<div style="flex:0 0 28px;height:28px;border-radius:50%;background:{SEA};color:{YELLOW};font-weight:700;'
        f'text-align:center;line-height:28px;font-size:14px;">{i}</div>'
        f'<p style="margin:3px 0 0;font-size:16px;color:{INK};">{t}</p></div>' for i, t in enumerate(tips, 1))
    return (f'<div style="{SEC}border:2px dashed {YELLOW};border-radius:14px;padding:20px 22px 8px;background:{CREAM};box-sizing:border-box;">'
            f'<h2 style="font-size:22px;line-height:1.3;font-weight:700;color:{SEA};margin:0 0 14px;">Ustaların Tavsiyesi</h2>'
            f'{items}</div>')


def usage(c):
    if not c.get("usage"):
        return ""
    tags = "".join(f'<span style="display:inline-block;margin:0 8px 8px 0;padding:6px 12px;border-radius:20px;'
                   f'background:{SAND};border:1px solid {LINE};font-size:14px;">{E(t)}</span>' for t in c.get("targets", []))
    return (f'<div style="{SEC}"><h2 style="{H2}">{E(c.get("usage_title", "Nerede, Hangi Balığa?"))}</h2>'
            f'<p style="margin:0 0 12px;font-size:16px;">{c["usage"]}</p><div>{tags}</div></div>')


def specs(c):
    rows = "".join(
        f'<tr style="background:{"#FFFFFF" if i % 2 else SAND};">'
        f'<th style="text-align:left;padding:10px 14px;font-weight:700;width:38%;border-bottom:1px solid {LINE};">{E(k)}</th>'
        f'<td style="padding:10px 14px;border-bottom:1px solid {LINE};">{E(v)}</td></tr>' for i, (k, v) in enumerate(c["specs"]))
    return (f'<div style="{SEC}"><h2 style="{H2}">Teknik Bilgiler</h2>'
            f'<div style="overflow-x:auto;border:1px solid {LINE};border-radius:12px;">'
            f'<table style="width:100%;border-collapse:collapse;font-size:15px;">{rows}</table></div></div>')


def faq(c):
    if not c.get("faq"):
        return ""
    items = "".join(
        f'<div style="border:1px solid {LINE};border-radius:12px;padding:14px 16px;margin:0 0 10px;box-sizing:border-box;">'
        f'<h3 style="font-size:16px;font-weight:700;margin:0 0 6px;color:{SEA};">{E(q)}</h3>'
        f'<p style="margin:0;font-size:15px;color:{MUTED};">{a}</p></div>' for q, a in c["faq"])
    return f'<div style="{SEC}"><h2 style="{H2}">Sıkça Sorulanlar</h2>{items}</div>'


def closing(c):
    return (f'<div style="background:{INK};color:#fff;border-left:6px solid {YELLOW};border-radius:14px;padding:18px 22px;box-sizing:border-box;">'
            f'<p style="margin:0;font-size:16px;">{c["closing"].replace("<strong>", f'<strong style="color:{YELLOW};">')}</p></div>')


def render(c):
    return (f'<div style="{WRAP}">' + hero(c) + tip(c) + features(c) + usage(c)
            + specs(c) + faq(c) + closing(c) + "</div>")


if __name__ == "__main__":
    print(render(json.load(open(sys.argv[1], encoding="utf-8"))))
