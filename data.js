/* 纲要刷题 · 本地题库文件
 * 结构：window.__DATA__ = { meta, items, terms, notes, timeline, comparisons, cards, mock, sources }
 * 当前为骨架版：尚未导入可核验的南华大学近年试卷或复习资料，所以题库/词条为空。
 * 不存放聊天记录、证件、账号、联系方式等个人信息。
 */
window.__DATA__ = {
  meta: {
    title: "中国近现代史纲要",
    brand: "纲要刷题",
    school: "南华大学",
    grade: "大一",
    major: "药学系",
    profileText: "南华大学 · 大一 · 药学系",
    course: "中国近现代史纲要 / 中国近代史",
    scope: "中国近现代史（1840 年至今）· 待确认",
    textbook: "《中国近现代史纲要》（2023 年版）· 默认版本，待确认",
    target: 60,
    examDate: "",
    dailyQuestions: 20,
    dailyMinutes: 30,
    version: "0.1.0",
    dataStatus: "empty",
    dataStatusText: "骨架已就绪，尚未导入南华大学近年可核验资料。",
    reportPath: "sources/nanhua/检索报告.md",
    note: "2023 年版教材与 60 分目标为暂定设置；课程范围、考试日期、题型分值等待你确认。"
  },
  items: [],
  terms: [],
  notes: [],
  timeline: [],
  comparisons: [],
  cards: [],
  mock: null,
  sources: [
    {
      id: "nanhua-jwc-course",
      year: "2019",
      title: "中国近现代史纲要 - 教务部",
      url: "https://jwc.usc.edu.cn/info/2100/5639.htm",
      sourceType: "官方",
      publisher: "南华大学教务部",
      checkedAt: "2026-12-19",
      directUse: "仅作课程沿革与历史考核方式参考，不能当作当前考试安排",
      privacy: "原页面含教师联系方式，本站只摘要课程信息，不转载联系方式",
      credibility: "官方课程介绍；发布时间较早",
      summary: "课程 40 学时理论 + 8 学时实践，共 3 学分；面向普通高校一年级学生必修；内容自 1840 年至当下；2019 年页面写明开卷考试、平时 70% + 期末 30%。"
    },
    {
      id: "nanhua-jwc-showcase-2025",
      year: "2025",
      title: "南华大学“标杆课堂”教学展示预告之79｜《中国近现代史纲要》",
      url: "https://jwc.usc.edu.cn/info/2227/8396.htm",
      sourceType: "官方",
      publisher: "南华大学教务部",
      checkedAt: "2026-12-19",
      directUse: "可佐证 2025 年课程仍在开设；不含题型、分值与考试范围",
      privacy: "公开教学通知，无隐私内容",
      credibility: "官方、较新",
      summary: "2025 年 3 月教学展示；课程面向大一学生，内容围绕近现代中国社会与革命发展规律，强调“四个选择”。"
    },
    {
      id: "wenku-2025-clue",
      year: "2025/2026",
      title: "南华大学《中国近现代史纲要》2025—2026 学年第一学期相关文档",
      url: "https://wenku.baidu.com/view/d6e2647c740abb68a98271fe910ef12d2bf9a930.html",
      sourceType: "网络回忆/公开文档",
      publisher: "百度文库（上传者不明）",
      checkedAt: "2026-12-19",
      directUse: "不可直接使用；仅作搜索线索",
      privacy: "未打开下载，无法确认全文；未收录内容",
      credibility: "低：无法核验是否为南华官方试卷，疑似上传或自动生成",
      summary: "标题含南华大学与学年信息，搜索摘要含选择/判断题片段；但页面需要登录或付费，未绕过。"
    },
    {
      id: "wenku-2026-clue",
      year: "2026/2027",
      title: "南华大学《中国近现代史纲要专题》2026—2027 学年第一学期期末试卷（含答案）",
      url: "https://wenku.baidu.com/view/9585f7575cfb770bf78a6529647d27284a73376f.html",
      sourceType: "网络回忆/公开文档",
      publisher: "百度文库（上传者不明）",
      checkedAt: "2026-12-19",
      directUse: "不可直接使用；仅作搜索线索",
      privacy: "未打开下载，无法确认全文；未收录内容",
      credibility: "低：标题与年份高度可疑，不能证明为南华真题",
      summary: "标题指向未来学年，未获得官方来源佐证；已排除作为真题使用。"
    },
    {
      id: "quark-2017-clue",
      year: "2017/2018",
      title: "南华大学《中国近现代史纲要》2017—2018 学年第一学期相关文档",
      url: "https://doc.quark.cn/preview/8846328ECED00DE8F92F21D49EBF7DEE",
      sourceType: "网络回忆/公开文档",
      publisher: "夸克文档（上传者不明）",
      checkedAt: "2026-12-19",
      directUse: "明确排除；不可作为南华资料",
      privacy: "未收录内容",
      credibility: "无效：搜索摘要出现“合肥学院”“2023—2024”等不一致信息",
      summary: "标题声称南华 2017—2018，摘要却指向合肥学院另一学年，属于明显错配，不作为依据。"
    }
  ]
};
