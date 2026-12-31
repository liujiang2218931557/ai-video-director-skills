# -*- coding: utf-8 -*-
"""Codex 适配。手动与自动路径共享本地文本检查，不启动生成。"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

STATE = Path(__file__).resolve().parent / ".state"

SIX = """[Codex 自检] {path}
{scan}按一张卡逐镜核正文和实际输入。情绪、景别和配时核最期待的那一下。遮住后果，前面哪一下已让人开始等？要突袭就查有没有先露底。快慢看谁先变速、谁还在动。连读前镜末句和后镜首句，该接的有无重演，该省的是否又走了一遍？图和动核起势、受力、结果。视线和运镜有落点吗？稳不稳看图文冲突、状态延续和每秒容量。空间核在场、左右、遮挡和画外去向。手续核原话、口型、跨镜声音、接缝、附件及已选范围。顺读后倒查，修后重扫；只报告实际问题。"""
SCRIPT = """[Codex 自检] 剧本 {path}
{scan}保留已定剧情和台词。先看前两秒，再顺读约每十秒回望，动作密处约四秒。观众在等什么、这次变化凭什么在乎？从最值钱的结果倒查有没有漏掉该看的过程，再连读相邻两场。时间只用于提醒复看，不必硬切或另交表。"""

COMPACT = """[自检] 由 video-by-task 按项目选择。遵守封闭评测边界。先核对版本、采用片段、对白和授权。分镜先验观众看见什么，再查快慢、动势与省略。新改提示词必须手动 scan。"""

INTENSE = re.compile(r"(红透|通红|涨红|满脸|惨白|煞白|脸红得|红得像|发红(?!色))")  # "一发红色霰弹"不算
HAND_UI = re.compile(r"(食指|手指|右手|左手|手)[^。；\n]{0,14}(点|按|戳|触)[^。；\n]{0,14}(屏幕|按钮|界面|图标)")
HANDOFF = re.compile(r"(递|递给|接过|交给)[^。；\n]{0,10}(钱|银票|纸|包|手机|东西|物|信|钥匙)")
OFF_FRAME = re.compile(r"(?<![^，。；：:\s（(])(?![都也])([^，。；：:\s（(]{1,8}?)(?:也|都)?在画面外")  # 11/21："三人都在画面外"别把"都"当人名
SHOT = re.compile(r"^[ \t]*镜头\s*(\d+)\s*[（(]([^）)\n]*)[）)]\s*[：:](.*)$", re.M)
CAM = re.compile(r"(?:镜头|机位)在([^，。；：:\n]{2,30})")
CAM_LABEL = re.compile(r"(?<![A-Za-z])([A-Z])\s*机位")
SAME = re.compile(r"同镜头(\d+)\s*的?\s*机位")  # 只认"同镜头4 的机位"，"同镜头9（耳朵颜色）"这种不算
IMG = r"@(?:图|image)"  # 12/13 加：PixVerse 命令行的正文写 @image3，以前只认 @图3，截帧没用上也不报（GPT 查出来的）
IMG_CAM = re.compile(rf"(?:照|参考)\s*{IMG}(\d+)\s*的?\s*(?:机位|构图|景别)")  # 这一镜会整张照抄那张图
GRID = re.compile(rf"场景照\s*{IMG}\d+")  # 这一镜点了场景图的某一格
GROUP = re.compile(r"两人|两个人|他俩|她俩|二人|他们|她们|所有人|大家")  # 合称
GRID_ANGLE = re.compile(r"仰拍|俯拍|低机位|高机位|贴地|顶拍")  # 11/9 加：格子是平视机位，点了它这些就压不过图
FROZEN = re.compile(r"(眼珠一动不动|死死盯着|目不转睛|一动不动地盯着)")
BEHIND = re.compile(r"镜头(?:正)?(?:身后|后面|背后|后方|正后方)")
NOLOOK = re.compile(r"不看镜头|越过镜头|从镜头旁边")
LOOK_CAM = re.compile(r"(?<![不没别])(盯着镜头|看着镜头|直视镜头|看向镜头|看镜头)(?![上下左右前后这那一方])")  # "镜头上方""镜头这一侧"是方向，不算
LINK = re.compile(r"^连接点[：:]", re.M)
SECS = re.compile(r"([\d.]+)\s*[-–—~]\s*([\d.]+)\s*秒")
FRAME_WORD = r"截帧|尾帧|最后一帧|第一帧|首帧|开头的画面|结尾的画面"
FRAME_IMG = re.compile(rf"(?:{IMG}|图)(\d+)\s*是[^。；\n]{{0,30}}?(?:{FRAME_WORD})")  # 图注里说这张是相邻条的截帧（说明区常写"图3 是…"不带 @）
FRAME_SKIP = re.compile(rf"(?:{IMG}\d+|{FRAME_WORD})[^。\n]{{0,20}}?(?:不垫|不参考)")



SEPARATOR = re.compile(r"^[ \t]*(?:—{3,}|-{3,}|─{3,}|━{3,}|={3,})[ \t]*\r?$", re.M)
ALT_HEAD = re.compile(
    r"^[ \t]*(?:镜头|Shot)[ \t]*(?P<id>[A-Z]|\d+)?[ \t]*"
    r"(?:[（(【][ \t]*(?P<time>\d+(?:\.\d+)?\s*秒?\s*[-–—~～至到]\s*\d+(?:\.\d+)?\s*秒?)[ \t]*[）)】][ \t]*[：:]?"
    r"|[，,][ \t]*(?P<plain>\d+(?:\.\d+)?\s*[-–—~～至到]\s*\d+(?:\.\d+)?\s*秒)[ \t]*[，,])",
    re.M | re.I,
)


def normalize(text):
    """In-memory only. Do not count shot tables, action intervals, or dialogue rows as shots."""
    sep = SEPARATOR.search(text)
    start = sep.end() if sep else 0
    body = text[start:]
    heads = list(ALT_HEAD.finditer(body))
    labels = {}
    if not heads:
        return text, labels
    def fmt(m):
        tag = (m['id'] or '').upper()
        if not tag and len(heads) != 1:
            return m[0]
        if tag.isalpha():
            num = ord(tag)-64
            labels[num] = tag
        else:
            num = int(tag or '1')
        span = (m['time'] or m['plain']).strip()
        return f"镜头{num}（{span if span.endswith('秒') else span+'秒'}）："
    body = ALT_HEAD.sub(fmt, body)
    if labels:
        body = re.sub(r"镜头([A-Z])(?=\s*第)", lambda m:"镜头"+str(ord(m[1])-64), body)
    return text[:start] + body, labels


def route(text):
    """Explicit route line overrides a comparison with an older prompt."""
    note = re.search(r"(?m)^[ \t]*(?:模型|渠道|路线)[：:][ \t]*([^\n。；]+)", text)
    src = re.split(r"[，,]", note.group(1), 1)[0] if note else text
    happy = re.search(r"happy[\s_-]*(?:wan|one)|快乐马",src,re.I)
    seed = re.search(r"seedance|豆包|即梦",src,re.I)
    kling = re.search(r"可灵(?!活)|(?<![a-z])kling(?![a-z])", src, re.I)
    routes = [name for name, match in (
        ("Happy One", happy), ("Seedance", seed), ("Kling", kling)
    ) if match]
    return routes[0] if len(routes) == 1 else "待确认"

def details(text):
    # Only assert explicit syntax. No inference about what is in a file or on screen.
    text, _ = normalize(text)
    return _details(text)


def _details(text):
    from decimal import Decimal as D
    parts = SEPARATOR.split(text, maxsplit=1)
    body = parts[-1]
    titles = list(SHOT.finditer(body))
    err, notes, spans, grids, ordered = [], [], {}, {}, []
    if not titles:
        return [],["未识别镜头标题，未核时间或格号。对白表或局部编辑说明需人工核对，不能据此判通过。"],0
    pre = body[:titles[0].start()]
    total = re.search(r"(?:视频时长|总时长)[：:]\s*(\d+(?:\.\d+)?)\s*秒",pre)
    count = re.search(r"(?:共|原文的)\s*(\d+)\s*个?镜头",pre)
    pages = {int(p):int(n) for p,n in re.findall(r"(?im)^[ \t]*@(?:image|图)(\d+)\s*是[^\n。]*?分镜页[^\n。]*?共\s*(\d+)\s*格",pre)}
    align={}
    for p,txt in re.findall(r"(?im)^[ \t]*@(?:image|图)(\d+)([^\n]*)",pre):
        if int(p) in pages:
            align[int(p)]={int(k) for k in re.findall(r"第\s*(\d+)\s*格\s*(?:只|仅)(?:作|做|供|用作)?对位",txt)}
    if not pages and route(text)=="Happy One" and re.search(r"第\s*\d+[^。\n]{0,15}格",body):
        notes.append("没有识别到分镜页的总格数，未核漏格与顺序。请按实传板人工核对。")
    if count and int(count[1]) != len(titles):
        err.append(f"声明 {count[1]} 镜，识别到 {len(titles)} 镜。")
    ids = [int(m[1]) for m in titles]
    if ids != list(range(1,len(ids)+1)):
        notes.append("镜号有重复、跳号或从中段起排。若为局部补拍，保留原镜号并标范围。")
    citation = re.compile(r"@(?:image|audio|video|图|视频|音频)\d+",re.I)
    defined = {m[0].lower() for m in citation.finditer(pre)}
    parsed = re.compile(r"(\d+(?:\.\d+)?)\s*(?:秒)?\s*[-—–~～至到]\s*(\d+(?:\.\d+)?)\s*秒")
    end = D(0)
    for ix,m in enumerate(titles):
        num = int(m[1])
        block = m[3]+body[m.end():titles[ix+1].start() if ix+1<len(titles) else len(body)]
        for ref in sorted(set(x.lower() for x in citation.findall(block))-defined):
            notes.append(f"镜头{num} 的 {ref} 在正文前置区未找到，请核本批附件。")
        tm = parsed.search(m[2])
        if not tm:
            notes.append(f"镜头{num} 绝对秒段无法识别。")
            end = None
        else:
            lo,hi = map(D,tm.groups())
            if hi <= lo: err.append(f"镜头{num} 结束时间没有晚于开始时间。")
            if end is not None and lo!=end:
                msg=f"镜头{num} 前{'空缺' if lo>end else '重叠'} {abs(lo-end)} 秒。若为有意叠化或节选，请核对实际总时长。"
                notes.append(msg)
            end=hi
            spans[num]=(lo,hi)
            for sub in parsed.finditer(block):
                start,finish=map(D,sub.groups())
                if start<lo or finish>hi or start>finish:
                    notes.append(f"镜头{num} 内 {sub[0]} 超出本镜时段或倒序。若是跨镜声音，核清一次连续发声。")
            for point in re.finditer(r"第\s*(\d+(?:\.\d+)?)\s*秒(?!\s*[-–—~～到至])",block):
                if not lo<=D(point[1])<=hi:
                    notes.append(f"镜头{num} 内 {point[0]} 超出本镜时段。")
        for p,cell in re.findall(r"@(?:image|图)(\d+)\s*第\s*(\d+(?:\s*、\s*第?\s*\d+)*)\s*格",m[3],re.I):
            page=int(p)
            if pages and page not in pages: notes.append(f"镜头{num} 的 @image{page} 未声明为分镜页，请核对图号。")
            for idx in map(int,re.findall(r"\d+",cell)):
                grids.setdefault(page,[]).append(idx)
                ordered.append((page,idx))
    if total and end is not None and D(total[1])!=end:
        err.append(f"总长 {total[1]} 秒，末镜却停在 {end} 秒。")
    if not total: notes.append("前置区未标总长，请拿生成时长对末镜。")
    for p,n in pages.items():
        if n>10000 or n<1:
            err.append(f"@image{p} 格数不合理。"); continue
        actual=grids.get(p,[])
        skipped=align.get(p,set())
        if any(i<1 or i>n for i in skipped):
            notes.append(f"@image{p} 的对位格超出本页范围。")
        if set(actual) & skipped:
            notes.append(f"@image{p} 标为只对位的格又被排入正文，请核是否重演。")
        if actual!=[i for i in range(1,n+1) if i not in skipped]:
            notes.append(f"@image{p} 声明 {n} 格，标题读到 {actual}。核查漏格、重演、重排或非标准写法。")
    if pages and ordered:
        seq=[k for i,(k,_) in enumerate(ordered) if i==0 or ordered[i-1][0]!=k]
        if seq!=[p for p,n in pages.items() if n>len(align.get(p,set()))]: notes.append(f"板页顺序 {seq} 与附件声明不同。请核对实际走向。")
    for row in pre.splitlines():
        who=re.search(r"^\s*\d+[.、．]\s*镜头\s*(\d+)\s*第",row)
        if not who: continue
        num=int(who[1]); t=parsed.search(row)
        if num not in ids: err.append(f"台词表引用了不存在的镜头{num}。")
        elif not t:
            notes.append(f"台词表镜头{num} 起止无法识别。")
        elif num in spans:
            a,z=map(D,t.groups()); lo,hi=spans[num]
            if a<lo or z>hi or z<=a:
                notes.append(f"台词表镜头{num} 的 {t[0]} 不在本镜内，请确认跨镜或改时。")
            q=re.search(r'[「“"]([^」”"]+)[」”"]',row)
            if q:
                b=ids.index(num)
                local=titles[b][3]+body[titles[b].end():titles[b+1].start() if b+1<len(titles) else len(body)]
                quote=q[1]
                line_id=re.match(r"\s*(\d+)",row)[1]
                if quote not in local and not re.search(rf"台词\s*{line_id}(?!\d)",local):
                    notes.append(f"镜头{num} 的台词与表中原文未能对应。")
                elif quote in local:
                    prefix=re.split(r"[。！？，；\n]",local.split(quote,1)[0])[-1]
                    match=list(parsed.finditer(prefix))
                    if match and tuple(map(D,match[-1].groups())) != (a,z):
                        notes.append(f"镜头{num} 的台词起止与台词表不一致。请核对齐的是说话还是同时发生的动作。")
    return err,list(dict.fromkeys(notes)),len(titles)

def legacy(text):
    """静态扫一遍：只报可疑处，不判对错。"""
    out = []
    shots = []
    sep = SEPARATOR.search(text)
    body_start = sep.end() if sep else 0
    ms = [m for m in SHOT.finditer(text) if m.start() >= body_start]
    durs = {}
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        shots.append((int(m.group(1)), m.group(3), text[m.start():end]))
        t = SECS.search(m.group(2))
        if t:
            try:
                durs[int(m.group(1))] = float(t.group(2)) - float(t.group(1))
            except ValueError:
                pass
    cams = {}
    ref = {}
    for n, head, block in shots:
        s = SAME.search(head)
        if s:
            ref[n] = int(s.group(1))
            cams[n] = cams.get(int(s.group(1)))
        else:
            c = CAM.search(head)
            lab = CAM_LABEL.search(head[:20])
            cams[n] = f"{lab.group(1)} 机位" if lab else (re.sub(r"\s+", "", c.group(1)) if c else None)
    groups = {}
    for n, c in cams.items():
        if c:
            groups.setdefault(c, []).append(n)
    head_note = text[:body_start] if sep else (text[:ms[0].start()] if ms else "")  # 说明区（分隔线以上）
    # 人物位置以正文为准。
    if ms:
        body = text[body_start:]
        no_present = [n for n, head, block in shots if not re.search(r"^[ \t]*在场[：:]", block, re.M)]
        if no_present:
            out.append(f"· 镜头 {'、'.join(map(str, no_present))} 没有单列「在场」。核第一帧是否交代了人与物，别为补齐名单加戏。")
        cast = parse_cast(body)
        if len(cast) >= 2:
            names = list(cast)
            for n, head, block in shots:
                lost = []
                for name in names:
                    only = cast[name]
                    if only and n not in only:
                        continue
                    stripped = block
                    for other in names:  # "男人"别算到"年轻男人"头上
                        if other != name and name in other:
                            stripped = stripped.replace(other, "")
                    if name not in stripped:
                        lost.append(name)
                if lost and GROUP.search(block):
                    out.append(f"· 镜头 {n} 没按名字找到 {'、'.join(lost)}，但用了「{GROUP.search(block).group(0)}」这类合称：核对一下合称是不是已经交代了他们在哪，交代了就不用改，别为了过检查把人添进画面")
                elif lost:
                    out.append(f"· 镜头 {n} 未点名 {'、'.join(lost)}。单人镜确认去向即可，不强求点名。")
            if route(text)=="Seedance" and not re.search(r"站位和方向|空间设定", body):
                out.append("· 多人戏检查开场站位和画外关系是否确有依据。")
    if ms and "接缝" not in head_note:
        out.append("· 说明区缺接缝。独立成段可写无，续接要说清前后分别保留到哪。")
    seam = re.search(r"接缝[：:]([^\n]*)", head_note)
    seam_txt = seam.group(1) if seam else ""
    METHOD = re.compile(r"重拍|遮挡|遮罩|叠化|匹配切|省略|换景别|甩镜|反打|站位参考|红框|无")
    if route(text)=="Seedance" and (re.search(r"尾帧|最后一帧", head_note) or re.search(r"接[^。\n]{0,25}(?:结尾|尾帧|最后一帧)", seam_txt)) and not re.search(r"重拍", head_note) and not METHOD.search(seam_txt):
        out.append("· 跨条像是拿上一条尾帧续接（垫尾帧当第一帧、同机位接着演＝跳切）。按上一条实际的最后一镜挑接法：最后一镜缺东西→重拍法（截那一镜**开头**帧、前 2–3 秒压短重演）；最后一镜是好的→尾帧只当站位参考，第一镜换景别切；站位看不清→红框。在「接缝：」那行写明用的哪种（Seedance「从前一段接进来」）")
    if route(text)=="Seedance" and FRAME_SKIP.search(head_note):
        out.append(f"· 说明区写了「{FRAME_SKIP.search(head_note).group(0)}」：截帧也是条件。先定这道接缝用哪种接法，再按接法定它对齐哪一镜、垫不垫，写进「接缝：」（Seedance「从前一段接进来」）")
    for m in (FRAME_IMG.finditer(head_note) if route(text)=="Seedance" else []):
        n = m.group(1)
        if not any(re.search(rf"{IMG}{n}(?!\d)", block) for _, _, block in shots):
            out.append(f"· 图{n} 是相邻条的截帧，可没有哪一镜用它：它管哪一镜、管什么，看接法定（Seedance「从前一段接进来」）；用不上就从图注里拿掉，挂着它也会被画进去")
    # 只查相邻两镜：一场戏反复切回同一个全景很正常（11/1 改，以前是整条里同机位满 3 次就报，报的多是故意的）
    blocks = {n: block for n, head, block in shots}
    MATCH = re.compile(r"叠化|匹配切|构图同镜头|和镜头\d+\s*完全一样")  # 故意同构图换背景的转场，不算跳帧
    adj = [n for n in sorted(cams) if cams.get(n) and cams.get(n) == cams.get(n - 1)
           and not MATCH.search(blocks.get(n, "") + blocks.get(n - 1, ""))]
    if adj:
        pairs = "、".join(f"{n - 1}→{n}" for n in adj)
        out.append(f"· 镜头 {pairs} 相邻且同一个机位：拍的是同一个人、景别也差不多的话，观众会看成跳帧（切了没给新东西）；换了人，或景别差得开，就没事")
    for n, head, block in shots:
        if OFF_FRAME.search(block) and re.search(r"反打|正对|越过|越肩", head):
            who = OFF_FRAME.search(block).group(1)
            out.append(f"· 镜头 {n} 机位是「{head[:24]}…」，又写了「{who}在画面外」：{who} 站的位置，在镜头和被拍的人的连线上吗？在的话就画不出来")
    for n, head, block in shots:
        m = IMG_CAM.search(block)
        if m:
            out.append(f"· 镜头 {n} 写了「{m.group(0)}」：这一镜会整张照抄 @图{m.group(1)}（人、姿势、手里的东西）。图里的人停在的那个动作，是这一镜要的起点吗？只想借位置就换机位或换图")
    grid = [n for n, head, block in shots if GRID.search(head) and GRID_ANGLE.search(head)]
    if grid and route(text)=="Seedance":
        out.append(f"· 镜头 {'、'.join(map(str, grid))} 点了场景格，又写了仰拍／俯拍／低机位这类机位：同方向的全景会照那一格的平视机位拍，字压不过图。这一下要是情绪点，就别点格子，背后用文字写，或出那个机位的关键帧；只是交代环境的平镜头就留着")
    frozen = [n for n, head, block in shots if FROZEN.search(block)]
    if len(frozen) >= 2 or any(durs.get(n, 0) > 1.5 for n in frozen):
        word = next(FROZEN.search(b).group(0) for n, h, b in shots if n == frozen[0])
        out.append(f"· 镜头 {'、'.join(map(str, frozen))} 写了冻住的眼神（「{word}」）：如果刻意僵住，查观众在等什么；连着用或拉长容易失去反应；要表现听、找、慌，写视线从哪移到哪、停在哪，落点在动就跟着动")
    looks = [n for n, head, block in shots if LOOK_CAM.search(block)]
    if looks:
        out.append(f"· 镜头 {'、'.join(map(str, looks))} 的视线落点是镜头：是故意让他看观众，还是他要看的东西正好在镜头身后？站在机位上推过就留着；那东西在画面左右的话，写看向画面哪一边、那里有什么")
    behind_nolook = [n for n, head, block in shots if BEHIND.search(block) and NOLOOK.search(block)]
    if behind_nolook:
        out.append(f"· 镜头 {'、'.join(map(str, behind_nolook))} 写了东西在镜头身后，又写了「不看镜头／越过镜头」：要看的在镜头身后，画面上就是看向镜头，直接写“看向镜头（X 就在镜头正后方）”；“不看”压不住，模型只剩“别朝镜头”，人会转身")
    if LINK.search(text[body_start:]):
        out.append("· 有单独的「连接点：」行：标签模型拿它没办法，衔接写进两边镜头“画面”的开头和结尾（上一镜动作做到哪、看向哪，下一镜从那接）")
    for pat, msg in ((INTENSE, "强度较高。若是已经认可的夸张表演就保留；若失控，只收引起误读的部位"),
                     (HAND_UI, "手点界面/按钮：模型点不准、每抽都不一样，能换就换成开口说、特效或切镜"),
                     (HANDOFF, "两人之间递/接小道具：谁→谁、哪只手、两人距离够不够，先核清；已有宫格时看这格能否容纳接触")):
        hits = []
        for n, head, block in shots or [(0, "", text[body_start:])]:
            m = pat.search(block)
            if m:
                hits.append(f"镜头{n}「{m.group(0)[:14]}」" if n else f"「{m.group(0)[:14]}」")
        if hits:
            out.append(f"· {'、'.join(hits[:5])}：{msg}")
    return ("扫描到这些可疑处：\n" + "\n".join(out) + "\n") if out else ""


CAST_HEAD = re.compile(r"^人物[：:]\s*$", re.M)
CAST_LINE = re.compile(r"^-\s*([^（(：:\s@]{1,10})\s*(?:[（(]([^）)]*)[）)])?")


def parse_cast(body):
    """从正文「人物：」一节取代号。括号里写了"镜头2、4、8"的，只在这几镜查。"画外的人"那行不算。"""
    m = CAST_HEAD.search(body)
    if not m:
        return {}
    cast = {}
    for line in body[m.end():].splitlines():
        s = line.strip()
        if not s:
            if cast:
                break
            continue
        if not s.startswith("-"):
            break
        c = CAST_LINE.match(s)
        if not c or "画外" in c.group(1):
            continue
        paren = c.group(2) or ""
        only = set()
        if "镜头" in paren:
            only = {int(x) for x in re.findall(r"\d+", paren)}
        cast[c.group(1)] = only
    return cast


def first_look(text, labels):
    """Only locate explicit cues in shot descriptions. No timing thresholds or verdict."""
    body = SEPARATOR.split(text, maxsplit=1)[-1]
    shots = list(SHOT.finditer(body))
    marked = []
    for i, m in enumerate(shots):
        block = body[m.start():shots[i+1].start() if i+1 < len(shots) else None]
        # A spoken line or a negative instruction is not a camera cue.
        visual = re.sub(r'“[^”\n]*”|「[^」\n]*」|"[^"\n]*"', '', block)
        visual = re.sub(r'(?:不要|避免|不用|不切|不拍|禁止|取消|删掉)[^，。；\n]*', '', visual)
        if re.search(r'对峙|对垒|互相试探|相互试探|正反打|换肩(?!扛|背)', visual):
            marked.append((i, True))
        elif re.search(r'过肩(?!摔|投|扔|抛)|越肩(?!摔)|反打(?!回去|对方)|肩后(?:方|面)?(?:看|拍|望|朝)', visual):
            marked.append((i, False))
    for k, (i, direct) in enumerate(marked):
        adjacent = k+1 < len(marked) and marked[k+1][0] == i+1
        if not (direct or adjacent):
            continue
        group = shots[i:i+1+int(adjacent)]
        ids = [int(item[1]) for item in group]
        where = '、'.join(str(labels.get(n, n)) for n in ids)
        # Cite the editor's intervals. A shot duration cannot measure recognition.
        intervals = [item[2].strip() for item in group]
        if all(re.fullmatch(r'\d+(?:\.\d+)?\s*秒?\s*[-~～–—到至]\s*\d+(?:\.\d+)?\s*秒?', t) for t in intervals):
            where += '（' + ' / '.join(intervals) + '）'
        if direct or (adjacent and marked[k+1][1]):
            return (f'[首看] 镜头{where} 连前后看，遮住结果，凭哪一下看出谁在回应谁？'
                    '从认清关系到下一件事抢眼，中间还能等什么？故意藏关系就查是否漏底。')
        return (f'[首看] 镜头{where} 沿上一镜的视线，下一眼接到什么？'
                '若换边，观众何时认出站到了谁身后、在看谁？若一直跟同一人，保住动作连续。')
    return ''


def motion_checks(text, labels):
    """Flag explicit wording for editorial review, never require a speed or a cut."""
    body = SEPARATOR.split(text, maxsplit=1)[-1]
    heads = list(SHOT.finditer(body))
    def visual(s):
        s = re.sub(r'(?m)^[ \t]*(?:台词|对白|在场|音效|声音|音频|接缝)[：:].*$', '', s)
        s = re.sub(r'“[^”\n]*”|「[^」\n]*」|"[^"\n]*"', '', s)
        return re.sub(r'(?:不要|不必|不拍|禁止|删掉|避免|不用|不写)[^，。；\n]*', '', s)
    def action(i):
        part = body[heads[i].start():heads[i+1].start() if i+1 < len(heads) else None]
        rows = re.findall(r'(?m)^[ \t]*画面[：:](.*)', part)
        return visual('\n'.join(rows) if rows else part)
    cadence = re.search(r'(?:平均|每隔|每)\s*(?:半|一|两|\d+(?:\.\d+)?)\s*秒\s*(?:就?切|一(?:个镜头|镜|刀))|每一下换一个.{0,6}机位', visual(body))
    if cadence:
        yield f'[节奏]「{cadence[0]}」规定了切频。若本意是动作快，换成谁还没来得及做什么，谁已抢到哪儿；定好的卡点保留。'
    actions = [action(i).strip() for i in range(len(heads))]
    for i in range(1, len(heads)):
        end, start = actions[i-1][-150:], actions[i][:135]
        # Match a shared destination, not just an isolated “已经”.
        for m in re.finditer(r'(?:走|跑|冲|跨|挤|追|赶|站|移|跳|飞|落|退|扑|滑|钻|爬|抵)(?:到|进|入|至)(?:了)?([\u4e00-\u9fff]{2,16})',end):
            place = m[1]
            if place.startswith(('一半','半路','一半时','哪','什','了')): continue
            dest = re.search(r'(?:已经|已)(?:站|坐|停|蹲|落|守|堵|守候|挡|等|来到|到|抵达|躺|趴|冲|跑|走)?(?:在|到|进|了)?'+re.escape(place),start)
            if dest:
                nums = [int(heads[k][1]) for k in (i-1,i)]
                pair = '→'.join(str(labels.get(n,n)) for n in nums)
                yield (f'[省略] 镜头{pair}「{m[0]}」接「{dest[0]}」。若想跳过路程，前镜收在动身或决定，'
                       '后镜直接给新处境。若抵达有戏，保留它，核下一镜是否接着发生新变化。')
                return


def scan(text):
    text, labels = normalize(text)
    errors,notes,n=_details(text)
    label=route(text)
    scene = (not n and label == "Kling" and
             re.search(r"(?m)^\s*稿型[：:]\s*许愿(?:式|稿)", text) and
             not re.search(r"(?m)^\s*镜头\s*[0-9一二三四五六七八九十]", text))
    scope = "整场描述，未核逐镜时间" if scene else f"{n} 镜"
    result=[f"文本检查｜{label}｜{scope}。未核图、音频、实际出片或采用状态。"]
    if labels:
        result.append("旧稿镜号换算，仅供核对：" + "、".join(f"{k}={v}" for k,v in labels.items()))
    result += ["[修正] "+e for e in errors]
    result += ["[复看] "+e for e in notes if not (scene and e.startswith("未识别镜头标题"))]
    focus = first_look(text, labels)
    if focus: result.append(focus)
    result.extend(motion_checks(text, labels))
    advice=legacy(text).strip()
    if advice: result.append(advice)
    if not n and label == "Kling" and re.search(r"许愿式|许愿稿", text):
        result.append("可灵许愿稿若有意不分镜，人工核走位、谁先动、关键变化和省略两端，别为静态检查补满秒表。")
    if label=="Seedance":
        result.append("按当前入口核空间底稿、实际接缝与编号。豆包网页核固定首句、第二行整数时长和比例、实传总数与音色。")
    elif label=="Happy One":
        result.append("按实传板核起势和格号，对位格不重演，连格只演一次，标清格外补镜。独立跨批景别差两档，台词按实长，勿凑时长。")
    elif label=="Kling":
        result.append("可灵核对实际绑定的参考与输入模式。首帧是谁的视角？关键动作和回应是否都能看清？续接时检查动作是否重演。")
    elif label=="待确认":
        result.append("未确认路线，只做共通检查。可在说明写明模型。")
    return "\n".join(result)+"\n"



def review(path, content):
    if Path(path).stem.casefold() == "提示词_cli" and not SHOT.search(content):
        return f"[Codex 自检] {path} 未识别视频镜头。若是作图任务单，按资产原则核图；若是视频，需核格式再扫，不能视作通过。"
    return SIX.format(path=path, scan=scan(content))


def emit(context, event="PostToolUse"):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": context}}, ensure_ascii=False))

def is_script(path):
    p = Path(path)
    return p.suffix.lower() == ".md" and ("剧本" in p.parts[:-1] or any(k in p.name for k in ("一页纸", "分场", "整集思路", "剧本")))

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Codex 视频提示词自检；只读目标，不改提示词，不调用模型。")
    ap.add_argument("mode", choices=["scan", "post", "compact"])
    ap.add_argument("path", nargs="?")
    ap.add_argument("--root", type=Path)
    ap.add_argument("--state-dir", type=Path, default=STATE)
    args = ap.parse_args()
    if args.mode == "scan":
        if not args.path: ap.error("scan 必须指定提示词文件")
        p = Path(args.path)
        try: content = p.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as e:
            print("自检失败，禁止当作通过：" + str(e), file=sys.stderr); return 1
        print(review(p, content))
        return 0
    if args.mode == "compact":
        emit(COMPACT, "SessionStart"); return 0
    try: data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig") or "{}")
    except ValueError:
        emit("自检事件不是有效 JSON；按 skill 硬步骤手动 scan，不得视作已通过。"); return 1
    if args.root is None:
        emit("未配置自检 --root；请手动 scan，并将监测范围明确配置到项目目录。"); return 1
    root = args.root.resolve()
    if root == Path(root.anchor):
        emit("请指定专用子目录；请手动 scan。"); return 1
    if args.state_dir.resolve() == root:
        emit("请分开检查目录与状态目录。"); return 1
    if not root.is_dir():
        emit("自检监测目录不存在：" + str(root)); return 1
    # 不依赖 file_path：shell、apply_patch 与 MCP 写入均以内容摘要发现；只遍历明示根目录。
    paths = sorted(p for p in root.rglob("*") if p.is_file() and
                   ((p.name.startswith("提示词") and p.suffix.lower() == ".txt") or is_script(p)))
    contexts = []
    for p in paths:
        if not p.resolve().is_relative_to(root): continue
        try:
            raw = p.read_bytes(); content = raw.decode("utf-8-sig")
            digest = hashlib.sha256(raw).hexdigest()
            key = hashlib.sha256(str(p.resolve()).encode()).hexdigest()
            stamp = args.state_dir / (key + ".json")
            previous = json.loads(stamp.read_text(encoding="utf-8")) if stamp.exists() else {}
        except (OSError, UnicodeError, ValueError) as e:
            contexts.append("自检读取失败，请手动 scan：" + str(p) + "；" + str(e)); continue
        if isinstance(previous, dict) and previous.get("sha256") == digest: continue
        if is_script(p):
            context = SCRIPT.format(path=p, scan="")
        else:
            context = review(p, content)
        # 每次改变都给完整清单；取消原版20分钟节流，避免修改后漏核对。
        contexts.append(context)
        try:
            args.state_dir.mkdir(parents=True, exist_ok=True)
            tmp = stamp.with_suffix("." + str(os.getpid()) + ".tmp")
            tmp.write_text(json.dumps({"sha256": digest, "path": str(p)}, ensure_ascii=False),encoding="utf-8")
            tmp.replace(stamp)
        except OSError as e: print("自检状态未保存，后续可能重复提醒：" + str(e), file=sys.stderr)
    if contexts: emit("\n\n".join(contexts))
    return 0

if __name__ == "__main__":
    sys.exit(main())
