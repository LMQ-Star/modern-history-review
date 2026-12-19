# -*- coding: utf-8 -*-
"""Build the complete local question bank for 纲要刷题.

Sources:
- sources/xuexitong/private/items-raw.json (user-provided course assignments,
  extracted locally; never published verbatim in the repository's private folder)
- tools/formal_terms*.tsv (self-written glossary entries)
- hand-written short questions / notes / timeline / comparisons / cards below.

Output: data.js (window.__DATA__).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "sources" / "xuexitong" / "private" / "items-raw.json"

CHAPTERS = {
    1: "进入近代后中华民族的磨难与抗争",
    2: "不同社会力量对国家出路的早期探索",
    3: "辛亥革命与君主专制制度的终结",
    4: "中国共产党成立和中国革命新局面",
    5: "中国革命的新道路",
    6: "中华民族的抗日战争",
    7: "为建立新中国而奋斗",
    8: "中华人民共和国的成立与中国社会主义建设道路的探索",
    9: "改革开放与中国特色社会主义的开创和发展",
    10: "中国特色社会主义进入新时代",
}
PERIOD_MODERN = "中国现代史（1949—至今）"
PERIOD_PRE1949 = "中国近代史（1840—1849）".replace("1840—1849", "1840—1949")

def ch_label(n):
    return f"第{n}章 {CHAPTERS[n]}"

def period_of(n):
    return PERIOD_PRE1949 if n <= 7 else PERIOD_MODERN

def load_raw():
    with open(RAW, encoding="utf-8") as f:
        return json.load(f)

def read_formal():
    terms = []
    seen = set()
    for p in sorted((ROOT / "tools").glob("formal_terms*.tsv")):
        for line_no, raw in enumerate(p.read_text(encoding="utf-8-sig").splitlines(), 1):
            if not raw.strip():
                continue
            parts = raw.split("|")
            if len(parts) != 4:
                raise ValueError(f"bad TSV {p.name}:{line_no}: {parts}")
            name, definition, chapter, aliases = [x.strip() for x in parts]
            if name == "name":
                continue
            if not name or not definition:
                raise ValueError(f"empty term in {p.name}:{line_no}")
            n = int(chapter)
            if name in seen:
                raise ValueError(f"duplicate formal term: {name}")
            seen.add(name)
            alias_list = [x.strip() for x in aliases.split(";") if x.strip()]
            inner = name.strip("《》")
            if inner != name and inner not in alias_list:
                alias_list.append(inner)
            terms.append({
                "id": "",
                "name": name,
                "aliases": alias_list,
                "definition": definition,
                "category": "formal",
                "source": f"自建名词解释（依据《中国近现代史纲要》2023 年版第{n}章范围与学习通作业主题整理）",
                "chapter": ch_label(n),
                "note": "",
                "_chapterNo": n,
            })
    for i, t in enumerate(terms, 1):
        t["id"] = f"t-{i:03d}"
    return terms

def overview_terms():
    modern = {
        "id": "overview-" + PERIOD_PRE1949,
        "name": PERIOD_PRE1949 + "概述",
        "aliases": [],
        "definition": "1840年鸦片战争至1949年中华人民共和国成立，中国逐步沦为半殖民地半封建社会；中国人民进行反帝反封建斗争，最终在中国共产党领导下取得新民主主义革命胜利。",
        "category": "formal",
        "source": "自建概述词条（用于无具体名词可点题目的兜底，非完整教材原文）",
        "chapter": "总览",
        "note": "兜底概述词条：题目没有更具体名词可点时使用，并会在界面标记“兜底”。",
        "_chapterNo": 0,
    }
    modern2 = {
        "id": "overview-" + PERIOD_MODERN,
        "name": PERIOD_MODERN + "概述",
        "aliases": [],
        "definition": "1949年中华人民共和国成立至今，中国人民在中国共产党领导下进行社会主义革命、建设、改革，逐步实现中华民族伟大复兴。",
        "category": "formal",
        "source": "自建概述词条（用于无具体名词可点题目的兜底，非完整教材原文）",
        "chapter": "总览",
        "note": "兜底概述词条：题目没有更具体名词可点时使用，并会在界面标记“兜底”。",
        "_chapterNo": 0,
    }
    return [modern, modern2]

JUNK_TITLES = {
    "【1】____",
    "解放南京",
    "复兴之路",
    "关于建国以来党若干历史问题的决议",
    "关于建国以来若干历史问题的决议",
    "警示钟",
    "临时约法",
    "共同纲领",
    "中国土地法",
}
# Treat these as alternate forms of existing official glossary names.
EXTRA_ALIASES = {
    "《警世钟》": ["《警示钟》"],
    "《中华民国临时约法》": ["《临时约法》"],
    "《共同纲领》": ["《中国人民政治协商会议共同纲领》"],
    "《双十协定》": ["《政府与中共代表会谈纪要》", "《会谈纪要》"],
    "《中国土地法大纲》": ["《中国土地法》"],
    "《关于香港问题的联合声明》": ["《关于香港问题的联合申明》"],
    "《关于澳门问题的联合声明》": ["《关于澳门问题的联合申明》"],
}

def normalise_title(t):
    return t.strip("《》")

def build_excerpts(items, terms):
    formal_names = {t["name"] for t in terms}
    formal_inner = {normalise_title(t["name"]) for t in terms}
    for t in terms:
        for a in t["aliases"]:
            formal_inner.add(normalise_title(a))
    texts = []
    for q in items:
        texts.append((q, q["stem"], "stem"))
        for o in q.get("options", []):
            texts.append((q, o, "option"))
        texts.append((q, str(q.get("ans", "")), "ans"))
    title_map = {}
    for q, text, where in texts:
        for title in re.findall(r"《[^《》]{1,30}》", text):
            inner = normalise_title(title)
            if title in JUNK_TITLES or inner in JUNK_TITLES:
                continue
            if not inner or inner in formal_inner or title in formal_names:
                continue
            if where != "stem" and len(text.strip()) < len(title) + 8:
                continue
            cand = {
                "title": title, "inner": inner, "q": q, "text": text, "where": where,
            }
            # Prefer a stem, then the longest clean sentence.
            score = {"stem": 3, "option": 2, "ans": 1}[where]
            old = title_map.get(title)
            if old is None or score > old[0] or (score == old[0] and len(text) > len(old[1]["text"])):
                title_map[title] = (score, cand)
    out = []
    for i, (title, (_, cand)) in enumerate(sorted(title_map.items()), 1):
        q = cand["q"]
        definition = cand["text"].strip()
        definition = re.sub(r"\s+", " ", definition)
        if len(definition) > 220:
            definition = definition[:217] + "…"
        out.append({
            "id": f"x-{i:03d}",
            "name": title,
            "aliases": [cand["inner"]],
            "definition": definition,
            "category": "excerpt",
            "source": q["source"] + " · 用户提供作业原句",
            "chapter": q["chapter"],
            "note": "资料原句词条，非完整定义；释义栏引用的是题目原文中出现该词的句子，请结合教材核对。",
            "_chapterNo": q["chapterNo"],
            "_fromId": q["id"],
        })
    return out

def term_map(terms):
    m = {}
    for t in terms:
        for n in [t["name"]] + t["aliases"]:
            m[n] = t
    return m

def find_terms(q, index, formal_only=False, limit=3):
    hay_parts = [q.get("stem", "")]
    hay_parts.extend(q.get("options") or [])
    ans = q.get("ans", "")
    if isinstance(ans, str):
        hay_parts.append(ans)
    hay = " ".join(hay_parts)
    found = []
    for name, t in index:
        if formal_only and t["category"] != "formal":
            continue
        if name and name in hay:
            found.append((len(name), t))
    found.sort(key=lambda x: (-x[0], 0 if x[1]["category"] == "formal" else 1))
    out = []
    seen = set()
    for _, t in found:
        if t["id"] in seen:
            continue
        seen.add(t["id"])
        out.append(t)
        if len(out) >= limit:
            break
    return out

def objective_answer_text(q):
    t = q["type"]
    if t in ("single", "multi"):
        letters = q.get("ans", "")
        opts = q.get("options") or []
        parts = []
        for ch in letters:
            i = ord(ch) - 65
            if 0 <= i < len(opts):
                parts.append(f"{ch}. {opts[i]}")
            else:
                parts.append(ch)
        return " / ".join(parts) if parts else str(q.get("ans", ""))
    return str(q.get("ans", ""))

def make_explanation(q, matched):
    topic = q.get("topic") or q.get("chapter") or "本专题"
    typ = q["type"]
    ans_text = objective_answer_text(q)
    if typ == "single":
        head = f"本题考查“{topic}”。先抓题干中的时间、人物、会议或限定词，再对应正确项：{ans_text}。"
    elif typ == "multi":
        head = f"本题考查“{topic}”。多项选择要逐项核对，本题正确项为：{ans_text}；少选、多选或错选均不得分。"
    elif typ == "judge":
        right = str(ans_text) in ("正确", "错误", "对", "错", "√", "×", "A", "B", "T", "F", "true", "false", "1", "0")
        head = f"本题考查“{topic}”。判断题重点核对时间、人物、会议和绝对化表述；本题判断为“{ans_text}”。"
    elif typ == "fill":
        head = f"本题考查“{topic}”。填空题要写准固定表述，答案：{ans_text}。"
    else:
        head = f"本题考查“{topic}”。"
    if matched:
        t = matched[0]
        body = f"关键词“{t['name']}”：{t['definition']}"
        if len(matched) > 1:
            body += f" 另可联系“{matched[1]['name']}”。"
        return head + body
    return head + "题干没有匹配到独立名词词条，先记住答案，再回到本章目录查相关知识点。"

def build_term_question(t, idx):
    definition = t["definition"]
    return {
        "id": f"mh-t-{idx:03d}",
        "type": "term",
        "chapter": t["chapter"],
        "chapterNo": t.get("_chapterNo", 0),
        "period": period_of(t.get("_chapterNo", 0)) if t.get("_chapterNo", 0) else PERIOD_PRE1949,
        "topic": "名词解释",
        "stem": f"请解释“{t['name']}”。",
        "options": [],
        "ans": definition,
        "accepted": [],
        "points": [definition],
        "source": t["source"],
        "origin": "人工拓展",
        "year": "",
        "explanation": "先分点作答，再对照参考答案；意思接近即可，不要求逐字一致。答题时优先写时间、人物、主要内容/主张、历史地位或意义。",
        "keywords": [t["id"]],
        "keywordFallback": False,
        "importance": "重点",
    }

def build_excerpt_fill(excerpt, q, idx, terms_by_id):
    title = excerpt["name"]
    inner = normalise_title(title)
    stem = q.get("stem", "").strip()
    if not stem or "____" in stem:
        stem = None
    if stem and title in stem:
        prompt = stem.replace(title, "《" + "____" + "》", 1)
        kind = "stem"
    else:
        opt = next((o for o in (q.get("options") or []) if title in o), "")
        if opt and len(opt.strip()) >= len(title) + 8:
            prompt = f"根据学习通作业原句，填出下列文献/作品名称：{opt.replace(title, '《' + '____' + '》', 1)}"
        elif title in excerpt["definition"] and len(excerpt["definition"].strip()) >= len(title) + 8:
            prompt = "根据学习通作业原句填空：" + excerpt["definition"].replace(title, "《" + "____" + "》", 1)
        else:
            return None
    return {
        "id": f"mh-x-{idx:03d}",
        "type": "fill",
        "chapter": q["chapter"],
        "chapterNo": q["chapterNo"],
        "period": q["period"],
        "topic": q["topic"],
        "stem": prompt,
        "options": [],
        "ans": inner,
        "accepted": [inner, title],
        "points": 1.0,
        "source": q["source"] + " · 用户提供作业原句改写",
        "origin": "资料改写",
        "year": q.get("year", ""),
        "explanation": f"资料原句关键词是“{title}”（{excerpt['definition']}）。本空只考名称，写“{inner}”或带书名号均可。",
        "keywords": [excerpt["id"]],
        "keywordFallback": False,
        "importance": "基础",
    }

def build_term_fills(formal, count=80):
    """Create recall-style fill questions from our own glossary definitions."""
    if count >= len(formal):
        picked = list(formal)
    else:
        step = len(formal) / count
        picked = []
        seen = set()
        i = 0
        while len(picked) < count and i < len(formal) * 2:
            t = formal[int(i * step) % len(formal)]
            if t["id"] not in seen:
                seen.add(t["id"])
                picked.append(t)
            i += 1
    out = []
    for i, t in enumerate(picked, 1):
        name = t["name"]
        inner = name.strip("《》")
        definition = t["definition"]
        if name in definition:
            prompt = "根据释义填写历史名词：" + definition.replace(name, "____", 1)
        elif inner in definition:
            prompt = "根据释义填写历史名词：" + definition.replace(inner, "____", 1)
        else:
            prompt = "根据释义填写历史名词：" + definition
        out.append({
            "id": f"mh-f-{i:03d}",
            "type": "fill",
            "chapter": t["chapter"],
            "chapterNo": t.get("_chapterNo", 0),
            "period": period_of(t.get("_chapterNo", 0)) if t.get("_chapterNo", 0) else PERIOD_PRE1949,
            "topic": "术语填空",
            "stem": prompt,
            "options": [],
            "ans": inner,
            "accepted": [inner, name],
            "points": 1.0,
            "source": "自编术语填空（依据本项目自建名词解释，非南华期末真题）",
            "origin": "人工拓展",
            "year": "",
            "explanation": f"本题考查“{name}”。{definition}",
            "keywords": [t["id"]],
            "keywordFallback": False,
            "importance": "基础",
        })
    return out

def build_short_questions(terms_by_name):
    data = [
        ("简述五四运动的历史意义。", "五四运动", [
            "是一次彻底反帝反封建的伟大爱国革命运动。",
            "推动了马克思主义在中国的传播，促进了马克思主义同中国工人运动的结合。",
            "中国工人阶级开始作为独立政治力量登上历史舞台。",
            "是中国新民主主义革命的开端。",
        ]),
        ("简述中国共产党成立的历史意义。", "中国共产党成立", [
            "是中国历史上开天辟地的大事变。",
            "中国革命有了坚强的领导核心和科学理论指导。",
            "中国人民有了主心骨，中国革命面貌焕然一新。",
        ]),
        ("简述南昌起义的历史意义。", "南昌起义", [
            "打响了武装反抗国民党反动派的第一枪。",
            "标志着中国共产党独立领导武装斗争、创建人民军队的开始。",
        ]),
        ("简述遵义会议的历史意义。", "遵义会议", [
            "集中解决了当时具有决定意义的军事和组织问题。",
            "结束了左倾教条主义在党中央的统治。",
            "开始确立以毛泽东为主要代表的马克思主义正确路线在党中央的领导地位。",
            "是党的历史上生死攸关的转折点，标志着中国共产党在政治上走向成熟。",
        ]),
        ("简述红军长征胜利的历史意义。", "长征", [
            "粉碎了国民党反动派消灭中国共产党和红军的图谋。",
            "保存和锻炼了革命骨干力量。",
            "使中国革命转危为安，为抗日战争和革命新局面的开创奠定了基础。",
        ]),
        ("简述西安事变和平解决的历史意义。", "西安事变", [
            "迫使蒋介石接受停止内战、联共抗日的主张。",
            "促进了抗日民族统一战线的初步形成。",
            "成为时局转换的枢纽。",
        ]),
        ("简述中国人民抗日战争胜利的历史意义。", "抗日战争胜利意义", [
            "是近代以来中国人民反抗外敌入侵第一次取得完全胜利的民族解放战争。",
            "彻底洗刷了民族耻辱，捍卫了国家主权和领土完整。",
            "为世界反法西斯战争胜利作出了重大贡献。",
            "为中国共产党带领中国人民实现民族复兴开辟了道路。",
        ]),
        ("简述中国人民抗日战争胜利的原因。", "抗日战争胜利原因", [
            "中国共产党发挥了中流砥柱作用。",
            "全民族抗战是胜利的重要法宝。",
            "中国人民不怕牺牲、英勇斗争。",
            "世界反法西斯力量和爱好和平人民的支持。",
        ]),
        ("简述中华人民共和国成立的历史意义。", "中华人民共和国", [
            "结束了一百多年被侵略被奴役的半殖民地半封建社会历史。",
            "中国人民成为国家、社会和自己命运的主人。",
            "为实现国家富强、民族复兴、人民幸福奠定了根本前提。",
            "改变了世界政治格局，壮大了世界和平民主和社会主义力量。",
        ]),
        ("简述中共十一届三中全会的历史意义。", "十一届三中全会", [
            "重新确立解放思想、实事求是的思想路线。",
            "作出把党和国家工作中心转移到经济建设上来、实行改革开放的历史性决策。",
            "是新中国成立以来党的历史上具有深远意义的伟大转折。",
        ]),
        ("简述改革开放的历史意义。", "改革开放", [
            "极大解放和发展了社会生产力。",
            "人民生活显著改善，综合国力显著增强。",
            "开创和发展了中国特色社会主义。",
            "使中国大踏步赶上时代。",
        ]),
        ("简述“一国两制”构想的基本内容。", "一国两制", [
            "坚持一个中国是前提和基础。",
            "国家主体实行社会主义制度。",
            "香港、澳门、台湾保持原有资本主义制度和生活方式长期不变。",
            "特别行政区实行高度自治。",
        ]),
        ("简述新民主主义革命总路线。", "新民主主义革命总路线", [
            "无产阶级领导的。",
            "人民大众的。",
            "反对帝国主义、封建主义和官僚资本主义的革命。",
        ]),
        ("简述新民主主义革命的三大经济纲领。", "三大经济纲领", [
            "没收封建地主阶级的土地归农民所有。",
            "没收官僚资本归新民主主义国家所有。",
            "保护民族工商业。",
        ]),
        ("简述八七会议的主要内容。", "八七会议", [
            "纠正陈独秀右倾机会主义错误。",
            "确定土地革命和武装反抗国民党反动派的总方针。",
            "毛泽东提出“枪杆子里出政权”的著名论断。",
        ]),
        ("简述古田会议的主要贡献。", "古田会议", [
            "确立思想建党、政治建军的原则。",
            "明确红军是执行革命政治任务的武装集团。",
            "强调党对军队的绝对领导。",
        ]),
        ("简述中共七届二中全会的主要内容。", "中共七届二中全会", [
            "决定党的工作重心由乡村转移到城市。",
            "提出使中国由农业国转变为工业国、由新民主主义社会转变为社会主义社会的总任务。",
            "提出“两个务必”。",
        ]),
        ("简述《论持久战》的主要内容。", "《论持久战》", [
            "分析中日双方特点：敌强我弱、敌小我大、敌退步我进步、敌寡助我多助。",
            "预见抗日战争将经过战略防御、战略相持、战略反攻三个阶段。",
            "强调兵民是胜利之本，实行人民战争。",
        ]),
        ("简述抗日民族统一战线的形成过程。", "抗日民族统一战线", [
            "九一八事变后民族危机加深，中国共产党倡导抗日民族统一战线。",
            "瓦窑堡会议确定建立抗日民族统一战线的方针。",
            "西安事变和平解决，推动国共两党走向合作。",
            "七七事变后，国共两党实现第二次合作；1937年9月统一战线正式形成。",
        ]),
        ("简述中国特色社会主义进入新时代的意义。", "中国特色社会主义进入新时代", [
            "意味着近代以来久经磨难的中华民族迎来了从站起来、富起来到强起来的伟大飞跃。",
            "意味着科学社会主义在二十一世纪的中国焕发出强大生机活力。",
            "意味着中国特色社会主义道路、理论、制度、文化不断发展，为发展中国家走向现代化提供了新选择。",
        ]),
        ("简述中国式现代化的中国特色。", "中国式现代化", [
            "是人口规模巨大的现代化。",
            "是全体人民共同富裕的现代化。",
            "是物质文明和精神文明相协调的现代化。",
            "是人与自然和谐共生的现代化。",
            "是走和平发展道路的现代化。",
        ]),
        ("简述人类命运共同体的基本内涵。", "人类命运共同体", [
            "建设持久和平的世界。",
            "建设普遍安全的世界。",
            "建设共同繁荣的世界。",
            "建设开放包容的世界。",
            "建设清洁美丽的世界。",
        ]),
    ]
    out = []
    for i, (stem, key, points) in enumerate(data, 1):
        t = terms_by_name.get(key)
        if not t:
            raise ValueError(f"short question term not found: {key}")
        out.append({
            "id": f"mh-s-{i:03d}",
            "type": "short",
            "chapter": t["chapter"],
            "chapterNo": t.get("_chapterNo", 0),
            "period": period_of(t.get("_chapterNo", 0)) if t.get("_chapterNo", 0) else PERIOD_PRE1949,
            "topic": "简答 / 论述",
            "stem": stem,
            "options": [],
            "ans": "\n".join(f"{j}. {p}" for j, p in enumerate(points, 1)),
            "accepted": [],
            "points": points,
            "source": "自拟简答题（依据学习通作业范围与教材章节主题整理，非南华期末真题）",
            "origin": "人工拓展",
            "year": "",
            "explanation": "参考答案按点给分，意思相近即可；不必逐字背诵。",
            "keywords": [t["id"]],
            "keywordFallback": False,
            "importance": "重点",
        })
    return out

def notes():
    ch_notes = {
        1: [
            ("鸦片战争与近代中国社会性质的变化", "1840年英国发动鸦片战争，中国战败。战后中国开始从封建社会变为半殖民地半封建社会，鸦片战争成为中国近代史的开端。"),
            ("近代中国的主要矛盾和历史任务", "主要矛盾：帝国主义和中华民族的矛盾、封建主义和人民大众的矛盾。历史任务：争取民族独立、人民解放；实现国家富强、人民幸福。"),
            ("不平等条约体系", "《南京条约》《天津条约》《北京条约》《马关条约》《辛丑条约》等条约使中国主权不断丧失，半殖民地化程度逐步加深。"),
            ("列强侵略与民族危机", "军事侵略、政治控制、经济掠夺、文化渗透相互配合，中华民族危机日益深重。"),
            ("早期反抗与民族意识觉醒", "三元里人民抗英、太平天国运动、洋务运动、戊戌维新、义和团运动和辛亥革命，展现了中国人民救亡图存的不同探索。"),
        ],
        2: [
            ("太平天国运动", "1851年金田起义，1853年定都天京；《天朝田亩制度》是绝对平均主义的纲领，《资政新篇》具有资本主义色彩。"),
            ("洋务运动", "19世纪60—90年代，洋务派以“自强”“求富”为口号创办近代军事、民用工业，建立新式海陆军和新式学堂，但未改变封建制度。"),
            ("戊戌维新运动", "1898年康有为、梁启超等推动维新变法，主张学习西方、发展资本主义，因守旧势力发动政变而失败。"),
            ("义和团运动", "19世纪末20世纪初以农民为主体的反帝爱国运动，口号“扶清灭洋”，沉重打击了帝国主义侵略者。"),
            ("辛亥革命前的准备", "资产阶级革命团体和政党的建立、三民主义的提出、革命派与改良派的论战，为辛亥革命作了思想、组织和舆论准备。"),
        ],
        3: [
            ("辛亥革命爆发", "1911年10月10日武昌起义，各省纷纷响应，清朝统治迅速崩溃。"),
            ("中华民国建立", "1912年1月1日孙中山在南京宣誓就任临时大总统，中华民国成立。"),
            ("《中华民国临时约法》", "1912年3月颁布，是中国历史上第一部具有资产阶级共和国宪法性质的重要文献。"),
            ("辛亥革命的历史意义", "推翻清王朝，结束君主专制制度，建立共和政体，推动思想解放和社会变革。"),
            ("辛亥革命失败的原因与教训", "资产阶级革命派没有提出彻底的反帝反封建纲领，没有发动和依靠广大人民群众，没有建立坚强的革命政党。"),
        ],
        4: [
            ("新文化运动", "20世纪初以《新青年》为主要阵地，提倡民主与科学，反对封建礼教，为马克思主义传播创造了条件。"),
            ("五四运动", "1919年因巴黎和会中国外交失败而爆发，是彻底反帝反封建的爱国运动，是新民主主义革命的开端。"),
            ("马克思主义传播", "李大钊等系统介绍马克思主义，马克思主义逐步与中国工人运动相结合。"),
            ("中国共产党成立", "1921年中共一大在上海召开，标志着中国共产党正式成立。"),
            ("第一次国共合作与国民革命", "1924年国民党一大召开，国共合作正式形成；1926年北伐战争开始，1927年大革命失败。"),
        ],
        5: [
            ("南昌起义和八七会议", "1927年8月1日南昌起义打响武装反抗第一枪；八七会议确定土地革命和武装反抗的总方针。"),
            ("井冈山道路", "以农村包围城市、武装夺取政权为核心，把武装斗争、土地革命和根据地建设结合起来。"),
            ("古田会议", "1929年12月召开，确立思想建党、政治建军原则。"),
            ("土地革命和苏维埃政权", "《井冈山土地法》《兴国土地法》推动土地革命；1931年中华苏维埃共和国在瑞金成立。"),
            ("长征与遵义会议", "1934—1936年红军长征；1935年遵义会议是党的历史上生死攸关的转折点。"),
        ],
        6: [
            ("日本侵华与局部抗战", "1931年九一八事变后，中国人民开始局部抗战；1937年七七事变后进入全民族抗战。"),
            ("抗日民族统一战线", "1937年9月正式形成，以国共合作为基础，是抗日战争胜利的重要法宝。"),
            ("正面战场与敌后战场", "国民党军队在正面战场作战，中国共产党领导八路军、新四军等开辟敌后战场，两个战场相互配合。"),
            ("持久战与人民战争", "《论持久战》系统阐明持久战的战略总方针和人民战争思想。"),
            ("中共七大与抗战胜利", "1945年中共七大确立毛泽东思想为党的指导思想；1945年8月15日日本宣布无条件投降。"),
        ],
        7: [
            ("重庆谈判和政治协商会议", "1945年重庆谈判签订《双十协定》；1946年重庆政治协商会议通过和平建国纲领等协议。"),
            ("解放战争的战略防御和战略进攻", "1946年全面内战爆发，人民解放军先战略防御，1947年刘邓大军挺进大别山揭开战略进攻序幕。"),
            ("土地改革和第二条战线", "解放区土地改革调动农民积极性；国统区爱国民主运动形成第二条战线。"),
            ("三大战役和渡江战役", "辽沈、淮海、平津三大战役基本消灭国民党军主力；1949年4月渡江战役解放南京。"),
            ("新中国成立筹备", "1949年中共七届二中全会和中国人民政治协商会议第一届全体会议，为新中国成立作了准备。"),
        ],
        8: [
            ("新中国成立和政权巩固", "1949年10月1日新中国成立；通过土地改革、抗美援朝、镇压反革命等巩固人民民主政权。"),
            ("社会主义改造", "1953年提出过渡时期总路线，实行“一化三改”；1956年社会主义改造基本完成。"),
            ("社会主义建设道路的探索", "1956年《论十大关系》、中共八大等对社会主义建设道路进行探索，取得重要成就也经历曲折。"),
            ("社会主义建设成就", "建立独立的比较完整的工业体系和国民经济体系，教育、科技、文化、外交等事业取得进展。"),
            ("外交与国际地位", "坚持独立自主的和平外交政策，提出和平共处五项原则，恢复在联合国合法席位，国际地位不断提高。"),
        ],
        9: [
            ("十一届三中全会和改革开放", "1978年十一届三中全会重新确立实事求是思想路线，作出改革开放的历史性决策。"),
            ("经济体制改革", "农村实行家庭联产承包责任制，城市推进国有企业改革，逐步建立社会主义市场经济体制。"),
            ("对外开放格局", "设立经济特区，开放沿海城市，开发开放浦东，2001年加入世界贸易组织。"),
            ("中国特色社会主义理论体系", "邓小平理论、“三个代表”重要思想、科学发展观等，推动中国特色社会主义不断发展。"),
            ("祖国统一和外交", "“一国两制”构想成功实践，香港、澳门回归；坚持独立自主的和平外交政策。"),
        ],
        10: [
            ("中国特色社会主义进入新时代", "党的十八大以来，党和国家事业取得历史性成就、发生历史性变革，中国特色社会主义进入新时代。"),
            ("中国梦和全面建成小康社会", "实现中华民族伟大复兴是近代以来最伟大的梦想；2020年全面建成小康社会。"),
            ("全面深化改革、全面依法治国、全面从严治党", "“四个全面”战略布局深入推进，国家治理体系和治理能力现代化水平不断提高。"),
            ("新发展理念和“一带一路”", "坚持创新、协调、绿色、开放、共享的新发展理念；共建“一带一路”推动共同发展。"),
            ("中国式现代化和宏伟蓝图", "党的二十大提出以中国式现代化全面推进中华民族伟大复兴；中国式现代化既有各国现代化的共同特征，更有基于自己国情的中国特色。"),
        ],
    }
    out = []
    for n, arr in ch_notes.items():
        for j, (title, body) in enumerate(arr, 1):
            out.append({
                "id": f"note-{n}-{j:02d}",
                "title": title,
                "chapter": ch_label(n),
                "body": body,
                "source": "章节目录与学习通作业范围整理（自拟笔记，非教材原文）",
                "kind": "textbook",
                "custom": False,
            })
    # a few memory notes shown on 速记 page
    memory = [
        ("近代史复习主线", "1840—1949：列强侵略与民族危机加深 → 各阶级救亡探索 → 中国共产党领导新民主主义革命胜利。"),
        ("会议时间速记", "中共一大1921、二大1922、八七1927、古田1929、遵义1935、七大1945、七届二中1949、十一届三中全会1978、十八大2012、十九大2017、二十大2022。"),
        ("三次条约对比", "《南京条约》1842：割香港岛、赔款、五口通商；《马关条约》1895：割台湾、赔2亿两、设厂；《辛丑条约》1901：赔4.5亿两、使馆界、严禁反帝。"),
        ("新民主主义革命三大法宝", "统一战线、武装斗争、党的建设。"),
    ]
    for i, (title, body) in enumerate(memory, 1):
        out.append({
            "id": f"mem-{i:02d}",
            "title": title,
            "chapter": "速记",
            "body": body,
            "source": "自拟记忆提纲（依据学习通作业与教材范围整理）",
            "kind": "memory",
            "custom": False,
        })
    return out

def timeline():
    rows = [
        ("1840", "鸦片战争爆发", "英国发动侵华战争，中国近代史开始。", 1),
        ("1842", "《南京条约》签订", "中国近代史上第一个不平等条约，割香港岛、赔款、五口通商。", 1),
        ("1851", "金田起义", "洪秀全领导太平天国运动开始。", 2),
        ("1856", "第二次鸦片战争爆发", "英法联军发动新的侵华战争，中国半殖民地化程度进一步加深。", 1),
        ("1861", "洋务运动兴起", "洋务派以“自强”“求富”为口号创办近代工业和新式海陆军。", 2),
        ("1894", "甲午中日战争爆发", "清政府战败，洋务运动受挫。", 2),
        ("1895", "《马关条约》签订", "割台湾、澎湖列岛、辽东半岛，赔款二亿两，允许日本在华设厂。", 3),
        ("1898", "戊戌维新运动", "康有为、梁启超等推动变法，因慈禧太后发动政变而失败。", 2),
        ("1900", "八国联军侵华", "义和团运动高涨，八国联军攻入北京。", 1),
        ("1901", "《辛丑条约》签订", "赔款四亿五千万两，划定使馆界，清政府成为“洋人的朝廷”。", 1),
        ("1911", "武昌起义", "辛亥革命爆发，清朝统治迅速崩溃。", 3),
        ("1912", "中华民国成立", "孙中山在南京就任临时大总统，《中华民国临时约法》颁布。", 3),
        ("1915", "新文化运动兴起", "以《新青年》为主要阵地，提倡民主与科学。", 4),
        ("1919", "五四运动", "彻底反帝反封建的爱国运动，新民主主义革命的开端。", 4),
        ("1921", "中国共产党成立", "中共一大在上海召开，中国共产党成立。", 4),
        ("1924", "第一次国共合作形成", "国民党一大召开，国共合作正式形成。", 4),
        ("1927", "南昌起义和八七会议", "南昌起义打响武装反抗第一枪；八七会议确定土地革命和武装反抗总方针。", 5),
        ("1928", "井冈山会师", "朱德、毛泽东领导的部队在井冈山会师，组成红四军。", 5),
        ("1931", "九一八事变", "日本关东军进攻沈阳，中国人民局部抗战开始。", 5),
        ("1934", "红军长征开始", "中央红军被迫进行战略转移。", 5),
        ("1935", "遵义会议", "党的历史上生死攸关的转折点，开始确立毛泽东的领导地位。", 5),
        ("1936", "西安事变", "张学良、杨虎城发动“兵谏”，和平解决后促成抗日民族统一战线初步形成。", 5),
        ("1937", "七七事变", "全民族抗日战争开始；同年9月抗日民族统一战线正式形成。", 6),
        ("1945", "抗日战争胜利", "8月15日日本宣布无条件投降，9月2日签署投降书；中共七大召开。", 6),
        ("1946", "全面内战爆发", "国民党军进攻中原解放区，解放战争开始。", 7),
        ("1949", "中华人民共和国成立", "10月1日新中国成立，新民主主义革命取得基本胜利。", 7),
        ("1956", "社会主义改造基本完成", "社会主义基本制度在我国建立起来。", 8),
        ("1978", "十一届三中全会", "作出改革开放的历史性决策，实现伟大历史转折。", 9),
        ("1992", "南方谈话", "邓小平发表南方谈话，推动改革开放和现代化建设进入新阶段。", 9),
        ("1997", "香港回归", "7月1日中国对香港恢复行使主权。", 9),
        ("1999", "澳门回归", "12月20日中国对澳门恢复行使主权。", 9),
        ("2001", "加入世界贸易组织", "12月中国正式加入世界贸易组织。", 9),
        ("2008", "北京奥运会", "第29届夏季奥林匹克运动会在北京举办。", 9),
        ("2012", "党的十八大", "中国特色社会主义进入新时代。", 10),
        ("2017", "党的十九大", "确立习近平新时代中国特色社会主义思想为党的指导思想。", 10),
        ("2020", "全面建成小康社会", "脱贫攻坚战取得全面胜利，全面建成小康社会。", 10),
        ("2022", "党的二十大", "提出以中国式现代化全面推进中华民族伟大复兴。", 10),
    ]
    out = []
    for i, (year, title, text, n) in enumerate(rows, 1):
        out.append({
            "id": f"tl-{i:02d}",
            "year": year,
            "title": title,
            "text": text,
            "chapter": ch_label(n),
            "source": "自建时间轴（依据《中国近现代史纲要》2023 年版章节主题与学习通作业范围整理）",
        })
    return out

def comparisons():
    return [
        {
            "id": "cmp-01",
            "title": "三次侵华战争与主要不平等条约",
            "left": "战争",
            "right": "主要条约/影响",
            "rows": [
                {"a": "鸦片战争（1840—1842）", "b": "《南京条约》——割香港岛、赔款、五口通商", "note": "中国开始沦为半殖民地半封建社会"},
                {"a": "甲午中日战争（1894—1895）", "b": "《马关条约》——割台湾、赔二亿两、允许设厂", "note": "民族危机空前严重，列强掀起瓜分狂潮"},
                {"a": "八国联军侵华（1900）", "b": "《辛丑条约》——赔四亿五千万两、使馆界、严禁反帝", "note": "清政府完全成为列强统治中国的工具"},
            ],
            "source": "自建对比表（依据教材章节主题整理）",
        },
        {
            "id": "cmp-02",
            "title": "旧三民主义与新三民主义",
            "left": "旧三民主义",
            "right": "新三民主义",
            "rows": [
                {"a": "民族主义：推翻清朝统治", "b": "民族主义：对外反对帝国主义，对内各民族平等", "note": "新三民主义增加了反帝内容"},
                {"a": "民权主义：建立资产阶级共和国", "b": "民权主义：民权为一般平民所共有", "note": "强调平民政权"},
                {"a": "民生主义：平均地权", "b": "民生主义：平均地权、节制资本，提出耕者有其田", "note": "新民生主义更具反封建色彩"},
            ],
            "source": "自建对比表（依据第一次国共合作相关章节整理）",
        },
        {
            "id": "cmp-03",
            "title": "旧民主主义革命与新民主主义革命",
            "left": "旧民主主义革命",
            "right": "新民主主义革命",
            "rows": [
                {"a": "领导阶级：资产阶级", "b": "领导阶级：无产阶级", "note": "五四运动是转折点"},
                {"a": "指导思想：资产阶级民主主义", "b": "指导思想：马克思主义", "note": "中国共产党成立后有了坚强领导核心"},
                {"a": "革命前途：建立资本主义共和国", "b": "革命前途：建立新民主主义国家，继而走向社会主义", "note": "革命范畴属于世界无产阶级革命的一部分"},
            ],
            "source": "自建对比表（依据五四运动与中国共产党成立章节整理）",
        },
        {
            "id": "cmp-04",
            "title": "中共一大与中共二大",
            "left": "中共一大（1921）",
            "right": "中共二大（1922）",
            "rows": [
                {"a": "宣告中国共产党正式成立", "b": "制定党的最低纲领和最高纲领", "note": "二大首次明确提出反帝反封建的民主革命纲领"},
                {"a": "确定党的名称和奋斗目标", "b": "提出统一战线思想", "note": "为中国革命指明方向"},
            ],
            "source": "自建对比表（依据中共创建相关章节整理）",
        },
        {
            "id": "cmp-05",
            "title": "八七会议与遵义会议",
            "left": "八七会议（1927）",
            "right": "遵义会议（1935）",
            "rows": [
                {"a": "纠正陈独秀右倾机会主义错误", "b": "集中解决军事和组织问题，结束左倾教条主义统治", "note": "两次会议都是党的历史上的重要转折"},
                {"a": "确定土地革命和武装反抗的总方针", "b": "开始确立毛泽东在党和红军中的领导地位", "note": "遵义会议是生死攸关的转折点"},
            ],
            "source": "自建对比表（依据中国革命新道路章节整理）",
        },
        {
            "id": "cmp-06",
            "title": "两次国共合作",
            "left": "第一次国共合作（1924—1927）",
            "right": "第二次国共合作（1937—1945）",
            "rows": [
                {"a": "以北伐战争、国民革命为主要内容", "b": "以全民族抗日战争为主要内容", "note": "第二次国共合作是抗日民族统一战线的基础"},
                {"a": "合作方式：党内合作", "b": "合作方式：党外合作，没有统一组织形式", "note": "统一战线内部存在复杂斗争"},
                {"a": "1927年大革命失败，合作破裂", "b": "抗战胜利后国民党发动内战，合作破裂", "note": "两次合作都对中国革命产生重大影响"},
            ],
            "source": "自建对比表（依据国共合作相关章节整理）",
        },
        {
            "id": "cmp-07",
            "title": "三大战役",
            "left": "战役",
            "right": "时间与结果",
            "rows": [
                {"a": "辽沈战役", "b": "1948.9—11，解放东北全境", "note": "三大战役 first 进行"},
                {"a": "淮海战役", "b": "1948.11—1949.1，解放长江以北广大地区", "note": "歼灭国民党军主力"},
                {"a": "平津战役", "b": "1948.11—1949.1，华北基本解放，北平和平解放", "note": "保护了古都北平"},
            ],
            "source": "自建对比表（依据解放战争章节整理）",
        },
        {
            "id": "cmp-08",
            "title": "“五位一体”总体布局与“四个全面”战略布局",
            "left": "“五位一体”总体布局",
            "right": "“四个全面”战略布局",
            "rows": [
                {"a": "经济建设、政治建设、文化建设、社会建设、生态文明建设", "b": "全面建设社会主义现代化国家、全面深化改革、全面依法治国、全面从严治党", "note": "二者相互配合、内在统一"},
            ],
            "source": "自建对比表（依据新时代章节整理）",
        },
    ]

def cards():
    rows = [
        ("会议", "中共一大", "1921年7月 · 上海", "宣告中国共产党正式成立，确定党的名称和奋斗目标。", 4, "《中国近现代史纲要》2023 年版第4章"),
        ("会议", "中共二大", "1922年7月 · 上海", "制定党的最高纲领和最低纲领，首次明确提出反帝反封建的民主革命纲领。", 4, "《中国近现代史纲要》2023 年版第4章"),
        ("会议", "八七会议", "1927年8月7日 · 汉口", "纠正陈独秀右倾机会主义错误，确定土地革命和武装反抗国民党反动派的总方针。", 5, "《中国近现代史纲要》2023 年版第5章"),
        ("会议", "古田会议", "1929年12月 · 福建上杭古田", "确立思想建党、政治建军原则，强调党对军队的绝对领导。", 5, "《中国近现代史纲要》2023 年版第5章"),
        ("会议", "遵义会议", "1935年1月 · 贵州遵义", "结束左倾教条主义在党中央的统治，开始确立毛泽东的领导地位，是生死攸关的转折点。", 5, "《中国近现代史纲要》2023 年版第5章"),
        ("会议", "中共七大", "1945年4—6月 · 延安", "确立毛泽东思想为党的指导思想，是团结的大会、胜利的大会。", 6, "《中国近现代史纲要》2023 年版第6章"),
        ("会议", "中共七届二中全会", "1949年3月 · 河北西柏坡", "决定党的工作重心由乡村转移到城市，提出“两个务必”。", 7, "《中国近现代史纲要》2023 年版第7章"),
        ("会议", "十一届三中全会", "1978年12月 · 北京", "重新确立解放思想、实事求是的思想路线，作出改革开放的历史性决策。", 9, "《中国近现代史纲要》2023 年版第9章"),
        ("会议", "党的十八大", "2012年11月 · 北京", "中国特色社会主义进入新时代，提出全面建成小康社会和全面深化改革开放的目标。", 10, "《中国近现代史纲要》2023 年版第10章"),
        ("会议", "党的十九大", "2017年10月 · 北京", "确立习近平新时代中国特色社会主义思想为党的指导思想。", 10, "《中国近现代史纲要》2023 年版第10章"),
        ("会议", "党的二十大", "2022年10月 · 北京", "提出以中国式现代化全面推进中华民族伟大复兴。", 10, "《中国近现代史纲要》2023 年版第10章"),
        ("条约", "《南京条约》", "1842年 · 中国近代第一个不平等条约", "割香港岛给英国，赔款2100万银元，开放广州、厦门、福州、宁波、上海五处为通商口岸，协定关税。", 1, "《中国近现代史纲要》2023 年版第1章"),
        ("条约", "《马关条约》", "1895年 · 甲午战后", "割台湾岛及其附属岛屿、澎湖列岛、辽东半岛给日本，赔款二亿两白银，开放沙市、重庆、苏州、杭州为商埠，允许日本在通商口岸开设工厂。", 3, "《中国近现代史纲要》2023 年版第3章"),
        ("条约", "《辛丑条约》", "1901年 · 八国联军侵华后", "赔款四亿五千万两白银，划定北京东交民巷为使馆界，清政府保证严禁人民参加反帝活动。", 1, "《中国近现代史纲要》2023 年版第1章"),
        ("人物", "孙中山", "1866—1925 · 中国民主革命先行者", "提出三民主义，领导辛亥革命，建立中华民国，推动第一次国共合作。", 3, "《中国近现代史纲要》2023 年版第3、4章"),
        ("人物", "李大钊", "1889—1927 · 中国共产主义运动先驱", "系统介绍马克思主义，参与创建中国共产党，1927年被军阀杀害。", 4, "《中国近现代史纲要》2023 年版第4章"),
        ("人物", "毛泽东", "1893—1976 · 中国共产党和中华人民共和国主要领导人", "领导新民主主义革命、社会主义革命和建设，毛泽东思想是中国共产党集体智慧的结晶。", 4, "《中国近现代史纲要》2023 年版相关章节"),
        ("人物", "邓小平", "1904—1997 · 改革开放和社会主义现代化建设总设计师", "领导改革开放，提出“一国两制”等重大构想，创立邓小平理论。", 9, "《中国近现代史纲要》2023 年版第9章"),
        ("文件", "《天朝田亩制度》", "1853年 · 太平天国", "以解决土地问题为中心，主张绝对平均分配土地和产品，反映了农民要求获得土地的愿望。", 2, "《中国近现代史纲要》2023 年版第2章"),
        ("文件", "《资政新篇》", "1859年 · 洪仁玕", "提出发展资本主义工商业、兴办近代交通和学校等主张，具有资本主义色彩，但未能实施。", 2, "《中国近现代史纲要》2023 年版第2章"),
        ("文件", "《中华民国临时约法》", "1912年3月 · 南京临时政府", "规定主权属于国民全体，实行三权分立和责任内阁制，是中国历史上第一部具有资产阶级共和国宪法性质的重要文献。", 3, "《中国近现代史纲要》2023 年版第3章"),
        ("文件", "《论持久战》", "1938年 · 毛泽东", "分析中日双方特点，预见抗日战争三个阶段，强调人民战争。", 6, "《中国近现代史纲要》2023 年版第6章"),
        ("文件", "《新民主主义论》", "1940年 · 毛泽东", "系统阐明新民主主义的政治、经济和文化纲领。", 6, "《中国近现代史纲要》2023 年版第6章"),
        ("文件", "《共同纲领》", "1949年9月 · 中国人民政治协商会议", "起临时宪法作用，规定中华人民共和国的国家性质和各项基本政策。", 7, "《中国近现代史纲要》2023 年版第7章"),
    ]
    out = []
    for i, (typ, title, subtitle, body, n, src) in enumerate(rows, 1):
        out.append({
            "id": f"card-{i:02d}",
            "type": typ,
            "title": title,
            "subtitle": subtitle,
            "body": body,
            "source": src,
        })
    return out

def pick_balanced(items, typ, n):
    pool = [q for q in items if q["type"] == typ]
    if len(pool) < n:
        raise ValueError(f"not enough {typ}: {len(pool)} < {n}")
    # spread across the ordered pool; this also spreads across chapters
    step = len(pool) / n
    picked = []
    seen = set()
    i = 0
    while len(picked) < n and i < len(pool) * 2:
        idx = int(i * step) % len(pool)
        q = pool[idx]
        if q["id"] not in seen:
            seen.add(q["id"])
            picked.append(q)
        i += 1
    return picked

def build_mock(items):
    sections = []
    specs = [
        ("single", "单项选择题", 20, 1.5, 30),
        ("multi", "多项选择题", 10, 2.0, 20),
        ("judge", "判断题", 20, 1.5, 30),
        ("fill", "填空题", 10, 2.0, 20),
    ]
    for typ, name, n, per, score in specs:
        qs = pick_balanced(items, typ, n)
        sections.append({
            "name": name,
            "type": typ,
            "perItem": per,
            "scoreMax": score,
            "items": [q["id"] for q in qs],
        })
    return {
        "title": "纲要模拟卷（100 分制 · 暂定结构）",
        "total": 100,
        "pass": 60,
        "suggestMinutes": 60,
        "note": "按学习通作业题型自拟的本地模拟卷，不是南华大学官方试卷；学校实际题型、分值以任课老师通知为准。",
        "sections": sections,
    }

def main():
    raw = load_raw()
    items = []
    for q in raw:
        # preserve source fields and fill explanation/keywords later
        items.append(dict(q))
    formal = read_formal()
    overviews = overview_terms()
    excerpts = build_excerpts(items, formal)
    all_terms = formal + overviews + excerpts
    t_index = term_map(all_terms)
    # sort index: formal first, then excerpt, longer names first
    index = []
    for t in all_terms:
        if t["id"].startswith("overview-"):
            continue
        for n in [t["name"]] + t["aliases"]:
            if n:
                index.append((n, t))
    index.sort(key=lambda x: (0 if x[1]["category"] == "formal" else 1, -len(x[0])))

    # source objective items: explanations + keywords
    for q in items:
        matched = find_terms(q, index)
        q["explanation"] = make_explanation(q, matched)
        if matched:
            q["keywords"] = [t["id"] for t in matched]
            q["keywordFallback"] = False
        else:
            q["keywords"] = [{"中国近代史（1840—1949）": "overview-中国近代史（1840—1949）", "中国现代史（1949—至今）": "overview-中国现代史（1949—至今）"}.get(q.get("period"), "overview-中国近代史（1840—1949）")]
            q["keywordFallback"] = True

    # excerpt-derived fill questions (one per excerpt title where a usable sentence exists)
    excerpt_fills = []
    excerpt_by_id = {t["id"]: t for t in excerpts}
    used_stems = set()
    for i, ex in enumerate(excerpts, 1):
        src_q = next((q for q in items if q["id"] == ex.get("_fromId")), None)
        if not src_q:
            continue
        fq = build_excerpt_fill(ex, src_q, i, excerpt_by_id)
        if fq and fq["stem"] not in used_stems:
            excerpt_fills.append(fq)
            used_stems.add(fq["stem"])
    # renumber excerpt fills consecutively
    for i, q in enumerate(excerpt_fills, 1):
        q["id"] = f"mh-x-{i:03d}"

    # term questions (formal terms only; overview terms are fallback only)
    term_qs = []
    for i, t in enumerate(formal, 1):
        term_qs.append(build_term_question(t, i))

    # short questions
    formal_by_name = {t["name"]: t for t in formal}
    short_qs = build_short_questions(formal_by_name)
    term_fill_qs = build_term_fills(formal, 80)

    all_items = items + term_qs + excerpt_fills + term_fill_qs + short_qs

    # notes/timeline/etc
    note_list = notes()
    tl = timeline()
    cmps = comparisons()
    cds = cards()
    mock = build_mock(items)

    # sources (keep existing nanhua report sources + add xuexitong)
    existing_sources = [
        {
            "id": "nanhua-jwc-course",
            "year": "2019",
            "title": "中国近现代史纲要 - 教务部",
            "url": "https://jwc.usc.edu.cn/info/2100/5639.htm",
            "sourceType": "官方",
            "publisher": "南华大学教务部",
            "checkedAt": "2026-12-19",
            "directUse": "仅作课程沿革与历史考核方式参考，不能当作当前考试安排",
            "privacy": "原页面含教师联系方式，本站只摘要课程信息，不转载联系方式",
            "credibility": "官方课程介绍；发布时间较早",
            "summary": "课程 40 学时理论 + 8 学时实践，共 3 学分；面向普通高校一年级学生必修；内容自 1840 年至当下；2019 年页面写明开卷考试、平时 70% + 期末 30%。",
        },
        {
            "id": "nanhua-jwc-showcase-2025",
            "year": "2025",
            "title": "南华大学“标杆课堂”教学展示预告之79｜《中国近现代史纲要》",
            "url": "https://jwc.usc.edu.cn/info/2227/8396.htm",
            "sourceType": "官方",
            "publisher": "南华大学教务部",
            "checkedAt": "2026-12-19",
            "directUse": "可佐证 2025 年课程仍在开设；不含题型、分值与考试范围",
            "privacy": "公开教学通知，无隐私内容",
            "credibility": "官方、较新",
            "summary": "2025 年 3 月教学展示；课程面向大一学生，内容围绕近现代中国社会与革命发展规律，强调“四个选择”。",
        },
        {
            "id": "wenku-2025-clue",
            "year": "2025/2026",
            "title": "南华大学《中国近现代史纲要》2025—2026 学年第一学期相关文档",
            "url": "https://wenku.baidu.com/view/d6e2647c740abb68a98271fe910ef12d2bf9a930.html",
            "sourceType": "网络回忆/公开文档",
            "publisher": "百度文库（上传者不明）",
            "checkedAt": "2026-12-19",
            "directUse": "不可直接使用；仅作搜索线索",
            "privacy": "未打开下载，无法确认全文；未收录内容",
            "credibility": "低：无法核验是否为南华官方试卷，疑似上传或自动生成",
            "summary": "标题含南华大学与学年信息，搜索摘要含选择/判断题片段；但页面需要登录或付费，未绕过。",
        },
        {
            "id": "wenku-2026-clue",
            "year": "2026/2027",
            "title": "南华大学《中国近现代史纲要专题》2026—2027 学年第一学期期末试卷（含答案）",
            "url": "https://wenku.baidu.com/view/9585f7575cfb770bf78a6529647d27284a73376f.html",
            "sourceType": "网络回忆/公开文档",
            "publisher": "百度文库（上传者不明）",
            "checkedAt": "2026-12-19",
            "directUse": "不可直接使用；仅作搜索线索",
            "privacy": "未打开下载，无法确认全文；未收录内容",
            "credibility": "低：标题与年份高度可疑，不能证明为南华真题",
            "summary": "标题指向未来学年，未获得官方来源佐证；已排除作为真题使用。",
        },
        {
            "id": "quark-2017-clue",
            "year": "2017/2018",
            "title": "南华大学《中国近现代史纲要》2017—2018 学年第一学期相关文档",
            "url": "https://doc.quark.cn/preview/8846328ECED00DE8F92F21D49EBF7DEE",
            "sourceType": "网络回忆/公开文档",
            "publisher": "夸克文档（上传者不明）",
            "checkedAt": "2026-12-19",
            "directUse": "明确排除；不可作为南华资料",
            "privacy": "未收录内容",
            "credibility": "无效：搜索摘要出现“合肥学院”“2023—2024”等不一致信息",
            "summary": "标题声称南华 2017—2018，摘要却指向合肥学院另一学年，属于明显错配，不作为依据。",
        },
    ]
    sources = existing_sources + [
        {
            "id": "xuexitong-assignments",
            "year": "2026—2027 学年第一学期",
            "title": "学习通《中国近现代史纲要》课程作业（用户本人账号可见）",
            "url": "https://mooc1.chaoxing.com/（课程内作业，具体链接不公开）",
            "sourceType": "校内课程平台 / 用户提供",
            "publisher": "超星学习通",
            "checkedAt": "2026-12-19",
            "directUse": "可作个人复习原题；不能冒充南华大学期末真题",
            "privacy": "已去除姓名、学号、账号、enc 参数；作业链接与截图不放入公开仓库",
            "credibility": "课程作业原题（用户本人账号可见）；不是官方考试卷",
            "summary": "已整理第1—7、9—10章作业及洋务运动随堂测试，共 1407 道客观题；第8章学习通内无作业。原始资料仅保存在本地 private 目录，不提交公开仓库。",
        },
        {
            "id": "self-terminology",
            "year": "2026",
            "title": "自建名词解释与简答题",
            "url": "",
            "sourceType": "人工整理",
            "publisher": "本项目作者",
            "checkedAt": "2026-12-19",
            "directUse": "可作复习参考；定义以教材和老师课堂为准",
            "privacy": "无个人信息",
            "credibility": "自拟，依据学习通作业主题与教材章节范围整理；不是官方标准答案",
            "summary": "正式名词解释、资料原句词条、简答题参考答案；不确定处请以任课老师资料核对。",
        },
    ]

    meta = {
        "title": "中国近现代史纲要",
        "brand": "纲要刷题",
        "school": "南华大学",
        "grade": "大一",
        "major": "药学系",
        "profileText": "南华大学 · 大一 · 药学系",
        "course": "中国近现代史纲要 / 中国近代史",
        "scope": "中国近现代史（1840 年至今）",
        "textbook": "《中国近现代史纲要》（2023 年版）· 默认版本，待与任课老师确认",
        "target": 60,
        "examDate": "2026-12-28",
        "dailyQuestions": 20,
        "dailyMinutes": 30,
        "version": "1.0.0",
        "dataStatus": "ready",
        "dataStatusText": "已导入学习通课程作业原题（用户提供）与自建词条/笔记；不是南华大学官方期末真题，题型分值仍以任课老师通知为准。",
        "reportPath": "sources/nanhua/检索报告.md",
        "note": "题库含学习通作业原题、自建名词解释、资料原句词条、简答题和拓展题。学习通作业不是南华官方期末试卷；第八章程无作业，教材基础过关中仍保留第八章知识点。考试日期 2026-12-28 为暂定，需向老师确认。",
    }

    data = {
        "meta": meta,
        "items": all_items,
        "terms": all_terms,
        "notes": note_list,
        "timeline": tl,
        "comparisons": cmps,
        "cards": cds,
        "mock": mock,
        "sources": sources,
    }
    # remove private helper fields
    for t in data["terms"]:
        t.pop("_chapterNo", None)
        t.pop("_fromId", None)

    out = ROOT / "data.js"
    js = "/* 纲要刷题 · 本地题库文件（自动生成，请勿手改） */\n" + \
         "window.__DATA__ = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n"
    out.write_text(js, encoding="utf-8")

    print("items", len(data["items"]), Counter(q["type"] for q in data["items"]))
    print("origins", Counter(q.get("origin") for q in data["items"]))
    print("terms", len(data["terms"]), Counter(t.get("category") for t in data["terms"]))
    print("notes", len(data["notes"]), "timeline", len(tl), "comparisons", len(cmps), "cards", len(cds))
    print("fallback", sum(1 for q in data["items"] if q.get("keywordFallback")))
    print("excerpt fills", len(excerpt_fills), "short", len(short_qs), "term questions", len(term_qs))
    print("mock", [(s["type"], len(s["items"]), s["scoreMax"]) for s in mock["sections"]])
    # hard checks
    ids = [q["id"] for q in data["items"]]
    assert len(ids) == len(set(ids)), "duplicate item ids"
    assert all(q["stem"] and str(q["ans"]).strip() for q in data["items"]), "empty stem/ans"
    term_ids = {t["id"] for t in data["terms"]}
    badkw = [k for q in data["items"] for k in q.get("keywords", []) if k not in term_ids]
    assert not badkw, f"bad keywords: {badkw[:5]}"
    for s in mock["sections"]:
        assert all(i in set(ids) for i in s["items"]), "mock missing item"
    print("wrote", out, out.stat().st_size, "bytes")

if __name__ == "__main__":
    main()
