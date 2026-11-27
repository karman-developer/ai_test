from datetime import date
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


OUT = Path(__file__).resolve().parents[1] / "system_proposal.pptx"
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

GREEN = "2E5A44"
SAGE = "6D8E79"
PALE = "EAF1EC"
PALE2 = "F4F7F4"
INK = "26322D"
MID = "58665F"
MUTED = "87938C"
LINE = "DDE5DF"
WHITE = "FFFFFF"
GOLD = "C6924F"
RED = "B86D64"
FONT = "Yu Gothic"


def rgb(value):
    return RGBColor.from_string(value)


def rect(slide, x, y, w, h, fill, line=None, radius=False):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(line or fill)
    if radius:
        shape.adjustments[0] = 0.08
    return shape


def txt(slide, text, x, y, w, h, size=14, color=INK, bold=False,
        align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE, margin=0.04,
        font=FONT, fit=True):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.space_after = Pt(3)
        for run in p.runs:
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = rgb(color)
    return box


def line(slide, x1, y1, x2, y2, color=LINE, width=1.2, arrow=False):
    connector = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    connector.line.color.rgb = rgb(color)
    connector.line.width = Pt(width)
    if arrow:
        head = slide.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(x2 - 0.07), Inches(y2 - 0.07), Inches(0.14), Inches(0.14))
        head.fill.solid()
        head.fill.fore_color.rgb = rgb(color)
        head.line.color.rgb = rgb(color)
        dx, dy = x2 - x1, y2 - y1
        head.rotation = 90 if abs(dy) < abs(dx) else (135 if dx > 0 else 225)
    return connector


def pill(slide, label, x, y, w, fill=PALE, color=GREEN):
    rect(slide, x, y, w, 0.30, fill, fill, True)
    txt(slide, label, x + 0.05, y + 0.015, w - 0.10, 0.26, 8.7, color, True, PP_ALIGN.CENTER, margin=0)


def base(title, section, page):
    slide = prs.slides.add_slide(BLANK)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(WHITE)
    rect(slide, 0, 0, 0.13, 7.5, GREEN)
    txt(slide, section.upper(), 0.58, 0.32, 5.4, 0.22, 8.5, SAGE, True, margin=0)
    txt(slide, title, 0.58, 0.61, 12.05, 0.56, 25, INK, True, margin=0)
    line(slide, 0.58, 1.31, 12.74, 1.31, LINE, 0.8)
    line(slide, 0.58, 7.12, 12.74, 7.12, LINE, 0.8)
    txt(slide, "製品メンテナンス・不具合情報 承認および公開システム", 0.60, 7.18, 8.8, 0.18, 7.5, MUTED, margin=0)
    txt(slide, f"{page:02d}  /  06", 11.7, 7.17, 1.02, 0.19, 8, MUTED, align=PP_ALIGN.RIGHT, margin=0)
    return slide


def card(slide, x, y, w, h, title, body, accent=GREEN, fill=PALE2, title_size=14, body_size=11.5):
    rect(slide, x, y, w, h, fill, LINE, True)
    rect(slide, x, y + 0.12, 0.055, h - 0.24, accent)
    txt(slide, title, x + 0.22, y + 0.17, w - 0.40, 0.36, title_size, INK, True, margin=0)
    txt(slide, body, x + 0.22, y + 0.60, w - 0.42, h - 0.72, body_size, MID, margin=0.01, valign=MSO_ANCHOR.TOP)


# 1. Cover
slide = prs.slides.add_slide(BLANK)
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = rgb(PALE2)
rect(slide, 0, 0, 0.16, 7.5, GREEN)
rect(slide, 8.75, 0, 4.58, 7.5, PALE)
# Decorative geometric motif
for x, y, d, color in [(9.6, 1.2, 2.4, "D9E6DC"), (10.5, 2.0, 1.8, "B8CCBD"), (9.4, 3.0, 2.1, "8EAC98")]:
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shape.fill.solid(); shape.fill.fore_color.rgb = rgb(color); shape.line.color.rgb = rgb(color)
rect(slide, 10.32, 2.20, 1.42, 2.75, WHITE, WHITE, True)
txt(slide, "ASTER", 10.52, 2.47, 1.05, .24, 9, GREEN, True, align=PP_ALIGN.CENTER, margin=0)
rect(slide, 10.60, 3.15, .86, 1.1, "AFC3B4", "AFC3B4", True)
line(slide, 10.52, 4.44, 11.56, 4.44, LINE, 1)
txt(slide, "PRODUCT\nSUPPORT", 10.52, 4.55, 1.05, .30, 7, MUTED, True, align=PP_ALIGN.CENTER, margin=0)
txt(slide, "SYSTEM PROPOSAL   /   2026", 0.82, 0.90, 4.2, .26, 10, SAGE, True, margin=0)
rect(slide, .82, 1.42, .56, .055, GREEN)
txt(slide, "製品メンテナンス・不具合情報\n承認および公開システム\n概要説明資料", .82, 1.76, 7.65, 2.03, 28, INK, True, margin=0, valign=MSO_ANCHOR.TOP)
txt(slide, "業務効率化と誤公開リスク防止に向けた\nシステム化のご提案", .84, 4.12, 6.85, .82, 17, GREEN, False, margin=0, valign=MSO_ANCHOR.TOP)
pill(slide, "品質保証部　・　営業部　・　マネジメント層", .84, 5.48, 3.85, WHITE, GREEN)
line(slide, .84, 6.55, 8.00, 6.55, LINE, .9)
txt(slide, f"作成日　{date(2026, 11, 27).strftime('%Y年%m月%d日')}", .84, 6.68, 3.7, .26, 10, MID, margin=0)
txt(slide, "ASTER  /  CUSTOMER CARE", 9.27, 6.79, 3.50, .22, 8.5, GREEN, True, align=PP_ALIGN.CENTER, margin=0)

# 2. Background and goal
slide = base("背景と課題、導入後のゴール", "01  /  WHY THIS SYSTEM", 2)
txt(slide, "日々届く製品情報を、安全に、速やかにお客様へ届けるために", .61, 1.48, 11.9, .32, 14, MID, margin=0)
card(slide, .62, 2.05, 3.73, 1.48, "手作業での転記負荷", "基幹システムの情報を確認・転記する作業が発生。\n確認待ちや転記ミスが公開までの時間を延ばす。", GOLD, "FBF8F2", 14, 11.5)
card(slide, 4.53, 2.05, 3.73, 1.48, "機密情報の誤公開リスク", "原因調査メモや対応コストなど、社内限定情報が\n社外向け案内へ混入するおそれ。", RED, "FBF5F4", 14, 11.5)
card(slide, 8.44, 2.05, 4.20, 1.48, "未精査情報の公開リスク", "承認前の情報が公開されると、誤案内や\nお客様・取引先の信頼低下につながる。", SAGE, PALE2, 14, 11.5)
txt(slide, "導入後のゴール", .64, 3.94, 2.2, .35, 16, GREEN, True, margin=0)
flow = [
    ("01", "既存システム連携", "データを自動取込", "#"),
    ("02", "Webで内容を精査", "品質保証部が承認", "#"),
    ("03", "承認済みだけ公開", "Webサイトへ自動反映", "#"),
]
for i, (n, head, sub, _) in enumerate(flow):
    x = .64 + i * 4.12
    rect(slide, x, 4.55, 3.55, 1.17, PALE2 if i != 2 else PALE, LINE if i != 2 else "C9D9CE", True)
    txt(slide, n, x + .19, 4.71, .50, .25, 10, SAGE, True, margin=0)
    txt(slide, head, x + .75, 4.68, 2.6, .30, 13, INK, True, margin=0)
    txt(slide, sub, x + .75, 5.07, 2.55, .28, 10, MID, margin=0)
    if i < 2:
        line(slide, x + 3.63, 5.12, x + 4.00, 5.12, SAGE, 1.8, True)
rect(slide, .64, 6.03, 11.99, .63, GREEN, GREEN, True)
txt(slide, "期待効果", .87, 6.16, 1.15, .28, 10, "D9E8DE", True, margin=0)
txt(slide, "転記作業を減らし、承認済み情報だけを、必要なタイミングで公開。", 2.05, 6.12, 10.2, .34, 13, WHITE, True, margin=0)

# 3. End-to-end flow
slide = base("全体業務フロー", "02  /  OPERATING MODEL", 3)
txt(slide, "公開の起点は「品質保証部の承認」。未承認情報は公開サイトに表示されません。", .62, 1.49, 12.0, .34, 13, MID, margin=0)
flow_x = [.76, 4.83, 8.90]
flow_titles = ["既存システムから\n自動取込", "品質保証部が\n精査・承認", "公開サイトへ\n自動反映"]
flow_subs = ["連携 API / 定期連携\nステータス：未承認", "管理画面で公開文と\n社内情報を分けて確認", "承認済みの公開項目だけ\n公開 API から配信"]
flow_colors = ["F5F7F5", "EDF3EE", "E5EFE8"]
for i, x in enumerate(flow_x):
    rect(slide, x, 2.45, 3.24, 1.82, flow_colors[i], "D6E1D9", True)
    pill(slide, f"STEP  0{i+1}", x + .22, 2.68, 1.03, WHITE, GREEN)
    txt(slide, flow_titles[i], x + .22, 3.12, 2.78, .68, 19 if i == 1 else 18, INK, True, margin=0)
    txt(slide, flow_subs[i], x + .22, 3.82, 2.78, .37, 10, MID, margin=0, valign=MSO_ANCHOR.TOP)
for x in (4.15, 8.22):
    line(slide, x, 3.36, x + .54, 3.36, GREEN, 2.3, True)
# Branches from approval actions
rect(slide, 4.96, 4.78, 1.48, .55, "E9F2EC", "D3E2D7", True)
txt(slide, "承認する", 5.08, 4.88, 1.22, .29, 11, GREEN, True, PP_ALIGN.CENTER, margin=0)
rect(slide, 6.58, 4.78, 1.48, .55, "FBF1EF", "EAD9D6", True)
txt(slide, "差戻す", 6.70, 4.88, 1.22, .29, 11, RED, True, PP_ALIGN.CENTER, margin=0)
line(slide, 6.59, 4.26, 5.70, 4.78, SAGE, 1.2, True)
line(slide, 6.59, 4.26, 7.32, 4.78, RED, 1.2, True)
txt(slide, "承認 → 公開日時を記録", 4.89, 5.47, 1.67, .32, 9.3, MID, align=PP_ALIGN.CENTER, margin=0)
txt(slide, "差戻し → 公開対象外", 6.49, 5.47, 1.67, .32, 9.3, MID, align=PP_ALIGN.CENTER, margin=0)
# policy bar
rect(slide, .76, 6.15, 11.38, .55, PALE2, PALE2, True)
txt(slide, "同期ルール", .97, 6.27, 1.05, .25, 9.5, GREEN, True, margin=0)
txt(slide, "新規は未承認で登録　｜　未承認データは同期更新　｜　承認済みデータは自動上書きせず保護", 2.14, 6.25, 9.75, .29, 10.2, MID, margin=0)

# 4. Architecture and security
slide = base("システム構成とセキュリティ設計", "03  /  ARCHITECTURE & SECURITY", 4)
txt(slide, "開発時は SQLite でローカル完結。本番では AWS のマネージド構成へ展開する想定です。", .62, 1.48, 12, .33, 12.5, MID, margin=0)
# Local architecture lane
pill(slide, "LOCAL  /  DEVELOPMENT", .64, 2.02, 1.82)
arch = [(.65, "利用者", "一般・管理者", "E5EFE8"), (2.80, "Web UI", "React + TypeScript", "F4F7F4"), (5.08, "API", "FastAPI + Pydantic", "F4F7F4"), (7.37, "データベース", "SQLite / SQLAlchemy", "F4F7F4")]
for x, head, sub, fill in arch:
    rect(slide, x, 2.55, 1.82, .94, fill, LINE, True)
    txt(slide, head, x + .11, 2.70, 1.6, .27, 12.2, GREEN if x == .65 else INK, True, PP_ALIGN.CENTER, margin=0)
    txt(slide, sub, x + .08, 3.04, 1.66, .22, 8.5, MID, align=PP_ALIGN.CENTER, margin=0)
for x in (2.49, 4.77, 7.06):
    line(slide, x, 3.02, x + .28, 3.02, SAGE, 1.7, True)
rect(slide, 9.57, 2.55, 2.96, .94, "F8F8F6", LINE, True)
txt(slide, "連携 API", 9.76, 2.70, 2.5, .27, 12, INK, True, PP_ALIGN.CENTER, margin=0)
txt(slide, "API キー認証 / 基幹データ同期", 9.76, 3.04, 2.5, .22, 8.5, MID, align=PP_ALIGN.CENTER, margin=0)
line(slide, 9.25, 3.02, 9.53, 3.02, SAGE, 1.7, True)
# AWS lane
pill(slide, "AWS  /  PRODUCTION ASSUMPTION", .64, 3.90, 2.40, "E9EFEA", GREEN)
aws = [(3.20, "CloudFront / Amplify", "フロントエンド配信"), (5.50, "ECS / Lambda", "FastAPI 実行"), (7.80, "RDS PostgreSQL", "本番データベース"), (10.10, "Cognito / S3", "認証・ファイル")]
for x, head, sub in aws:
    rect(slide, x, 4.35, 2.02, .75, PALE2, LINE, True)
    txt(slide, head, x + .09, 4.46, 1.84, .25, 10.5, INK, True, PP_ALIGN.CENTER, margin=0)
    txt(slide, sub, x + .09, 4.77, 1.84, .18, 8, MUTED, align=PP_ALIGN.CENTER, margin=0)
for x in (5.27, 7.57, 9.87):
    line(slide, x, 4.72, x + .20, 4.72, SAGE, 1.5, True)
# security callout
rect(slide, .64, 5.45, 11.98, 1.22, GREEN, GREEN, True)
shape = slide.shapes.add_shape(MSO_SHAPE.HEXAGON, Inches(.91), Inches(5.73), Inches(.62), Inches(.62))
shape.fill.solid(); shape.fill.fore_color.rgb = rgb("4D765F"); shape.line.color.rgb = rgb("4D765F")
txt(slide, "✓", .99, 5.79, .46, .42, 18, WHITE, True, PP_ALIGN.CENTER, margin=0)
txt(slide, "公開 API は公開項目だけを返す", 1.79, 5.62, 5.03, .34, 17, WHITE, True, margin=0)
txt(slide, "原因メモ・対応コストは PublicNotice スキーマに定義せず、レスポンス自体に含めない。", 1.80, 6.07, 8.9, .32, 10.5, "E2EEE6", margin=0)
pill(slide, "API レベルで除外", 10.56, 5.91, 1.58, "E6F0E9", GREEN)

# 5. Screens and operations
slide = base("画面イメージと機能紹介", "04  /  USER EXPERIENCE", 5)
txt(slide, "公開画面と管理画面を分け、見る人に必要な情報だけを表示します。", .62, 1.49, 11.8, .32, 13, MID, margin=0)
# Public screen mockup
rect(slide, .66, 2.06, 5.82, 3.68, "F8FAF8", LINE, True)
rect(slide, .66, 2.06, 5.82, .43, GREEN, GREEN, True)
txt(slide, "ASTER   PRODUCT SUPPORT", .88, 2.15, 2.8, .18, 8.7, WHITE, True, margin=0)
txt(slide, "公開画面　/", 4.83, 2.15, 1.35, .18, 8, "DCE9E0", align=PP_ALIGN.RIGHT, margin=0)
txt(slide, "製品に関するお知らせ", .94, 2.82, 4.1, .34, 18, INK, True, margin=0)
txt(slide, "承認済みのお知らせを公開日順で掲載", .94, 3.22, 4.4, .22, 9, MUTED, margin=0)
for i, (name, model, copy) in enumerate([
    ("Hoshi LED デスクライト", "HL-7", "一部製品の無償点検についてご案内します。"),
    ("Kaze サーキュレーター", "KC-18", "対象製造番号と点検方法をご確認ください。"),
]):
    y = 3.70 + i * .84
    line(slide, .94, y, 6.19, y, LINE, .8)
    pill(slide, "製品のお知らせ", .97, y + .12, 1.16, PALE, GREEN)
    txt(slide, "2026.11.20", 4.93, y + .14, 1.16, .18, 8, MUTED, align=PP_ALIGN.RIGHT, margin=0)
    txt(slide, f"{name}   {model}", .97, y + .38, 4.9, .22, 10.8, INK, True, margin=0)
    txt(slide, copy, .97, y + .61, 5.02, .17, 8.5, MID, margin=0)
txt(slide, "検索：製品名・型番で絞り込み", .97, 5.39, 4.95, .22, 8.5, SAGE, True, margin=0)
# Admin screen mockup
rect(slide, 6.80, 2.06, 5.82, 3.68, "F8FAF8", LINE, True)
rect(slide, 6.80, 2.06, 5.82, .43, "344D40", "344D40", True)
txt(slide, "ASTER   QUALITY ASSURANCE", 7.02, 2.15, 3.4, .18, 8.7, WHITE, True, margin=0)
pill(slide, "管理画面　/admin", 11.04, 2.12, 1.32, "E5EEE8", GREEN)
txt(slide, "お知らせ管理", 7.08, 2.78, 2.5, .32, 16, INK, True, margin=0)
for i, (lab, num, col) in enumerate([("登録", "05", INK), ("承認待ち", "03", GOLD), ("公開中", "02", SAGE)]):
    x = 7.08 + i * 1.67
    rect(slide, x, 3.24, 1.48, .62, WHITE, LINE, True)
    txt(slide, lab, x + .11, 3.32, .9, .16, 8, MUTED, margin=0)
    txt(slide, num, x + .99, 3.34, .36, .24, 13, col, True, PP_ALIGN.RIGHT, margin=0)
rect(slide, 7.08, 4.02, 2.06, 1.31, "F2F5F2", LINE, True)
txt(slide, "確認キュー", 7.22, 4.12, 1.6, .18, 8.6, MID, True, margin=0)
for i, item in enumerate(["Aster 空気清浄機", "Mizu 浄水器", "Hoshi LED ライト"]):
    y = 4.39 + i * .28
    rect(slide, 7.23, y + .04, .08, .08, GOLD if i < 2 else SAGE, radius=True)
    txt(slide, item, 7.39, y, 1.56, .18, 7.8, MID, margin=0)
rect(slide, 9.35, 4.02, 3.04, 1.31, WHITE, LINE, True)
txt(slide, "公開案内　/　社内確認項目", 9.52, 4.14, 2.66, .20, 8.5, GREEN, True, margin=0)
txt(slide, "公開文を確認し、原因メモと\n対応コストを社内限定で確認。", 9.52, 4.47, 2.55, .43, 8.5, MID, margin=0)
rect(slide, 10.63, 5.08, 1.54, .29, GREEN, GREEN, True)
txt(slide, "✓  承認して公開", 10.71, 5.11, 1.37, .21, 8, WHITE, True, PP_ALIGN.CENTER, margin=0)
# workflow band
rect(slide, .66, 5.98, 11.96, .76, PALE2, PALE2, True)
steps = [("1", "管理画面へログイン"), ("2", "一覧から対象を選択"), ("3", "公開文・社内情報を精査"), ("4", "承認 / 差戻し")]
for i, (n, label) in enumerate(steps):
    x = .90 + i * 2.97
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(6.19), Inches(.31), Inches(.31))
    shape.fill.solid(); shape.fill.fore_color.rgb = rgb(GREEN); shape.line.color.rgb = rgb(GREEN)
    txt(slide, n, x + .025, 6.225, .26, .18, 8.3, WHITE, True, PP_ALIGN.CENTER, margin=0)
    txt(slide, label, x + .42, 6.18, 2.28, .30, 9, INK, True, margin=0)
    if i < 3:
        line(slide, x + 2.55, 6.34, x + 2.81, 6.34, SAGE, 1.2, True)

# 6. Next actions and open questions
slide = base("今後の進め方と確認事項", "05  /  NEXT ACTION", 6)
txt(slide, "関係部門で業務ルールを合意し、段階的に本番運用へ移行します。", .62, 1.48, 12, .32, 13, MID, margin=0)
# Open questions table-like rows
txt(slide, "合意が必要な業務ルール", .66, 2.02, 4.0, .30, 15, GREEN, True, margin=0)
rows = [
    ("01", "連携方式・頻度", "CSV 定期取込か REST API か。同期する頻度・担当は？"),
    ("02", "承認済み後の更新", "基幹側で修正があった場合、再承認待ちに戻すか？"),
    ("03", "差戻し後の業務", "基幹側への通知やステータス連携が必要か？"),
    ("04", "公開サイト検索", "製品名・型番検索の要件と対象範囲は？"),
]
for i, (n, topic, question) in enumerate(rows):
    y = 2.47 + i * .56
    line(slide, .66, y + .49, 7.15, y + .49, LINE, .7)
    txt(slide, n, .72, y + .05, .37, .24, 9, SAGE, True, margin=0)
    txt(slide, topic, 1.22, y + .02, 1.83, .28, 10.5, INK, True, margin=0)
    txt(slide, question, 3.05, y + .02, 4.0, .34, 9.2, MID, margin=0)
# Roadmap right panel
rect(slide, 7.52, 2.01, 5.10, 3.29, PALE2, LINE, True)
txt(slide, "本番 AWS 構築へのステップ", 7.82, 2.23, 4.4, .32, 14, GREEN, True, margin=0)
roadmap = [
    ("01", "業務ルール合意", "連携頻度・承認後更新・差戻し"),
    ("02", "本番要件・運用設計", "権限、監査ログ、通知、SLA"),
    ("03", "AWS 環境構築", "ECS/Lambda・RDS・Cognito・配信"),
    ("04", "受入テスト・段階公開", "移行確認、教育、運用開始"),
]
for i, (n, title, sub) in enumerate(roadmap):
    y = 2.80 + i * .56
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(7.84), Inches(y), Inches(.31), Inches(.31))
    shape.fill.solid(); shape.fill.fore_color.rgb = rgb(GREEN if i == 0 else "B4C8B9"); shape.line.color.rgb = rgb(GREEN if i == 0 else "B4C8B9")
    txt(slide, n, 7.865, y + .035, .26, .18, 7.4, WHITE, True, PP_ALIGN.CENTER, margin=0)
    if i < len(roadmap) - 1:
        line(slide, 8.00, y + .32, 8.00, y + .55, "B4C8B9", 1.4)
    txt(slide, title, 8.34, y - .015, 3.8, .22, 10.2, INK, True, margin=0)
    txt(slide, sub, 8.34, y + .22, 3.95, .20, 8.2, MID, margin=0)
# stakeholder owners and close
txt(slide, "まず本日合意したいこと", .66, 4.98, 3.5, .28, 13, GREEN, True, margin=0)
rect(slide, .66, 5.38, 6.49, .76, "F4F7F4", LINE, True)
txt(slide, "品質保証部", .86, 5.53, 1.12, .20, 9, GREEN, True, margin=0)
txt(slide, "承認条件・公開文の確認責任", 2.02, 5.51, 1.97, .22, 8.8, MID, margin=0)
txt(slide, "営業部", 4.16, 5.53, .70, .20, 9, GREEN, True, margin=0)
txt(slide, "取引先への案内要件", 4.87, 5.51, 1.93, .22, 8.8, MID, margin=0)
rect(slide, .66, 6.28, 11.96, .47, GREEN, GREEN, True)
txt(slide, "マネジメント層：業務ルール策定の優先順位と、本番化に向けた検討開始をご確認ください。", .91, 6.37, 11.43, .26, 11, WHITE, True, margin=0)

prs.core_properties.title = "製品メンテナンス・不具合情報 承認および公開システム 概要説明資料"
prs.core_properties.subject = "業務効率化と誤公開リスク防止に向けたシステム化のご提案"
prs.core_properties.author = "Aster"
prs.core_properties.keywords = "品質保証, 承認, 製品メンテナンス, 不具合情報"
prs.save(OUT)
print(f"Created {OUT} ({len(prs.slides)} slides)")
