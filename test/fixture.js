/* 仅用于自动化测试的合成夹具；不是南华大学真题，也不会进入正式 data.js。 */
window.__FIXTURE__ = {
  meta: {
    title: "中国近现代史纲要",
    brand: "纲要刷题",
    school: "南华大学",
    grade: "大一",
    major: "药学系",
    profileText: "南华大学 · 大一 · 药学系",
    scope: "中国近现代史（1840 年至今）· 测试夹具",
    textbook: "《中国近现代史纲要》（2023 年版）· 测试夹具",
    target: 60,
    examDate: "",
    dailyQuestions: 2,
    version: "test",
    dataStatus: "fixture",
    dataStatusText: "自动化测试夹具，不是正式题库。"
  },
  items: [
    {
      id: "q1", type: "single", chapter: "第一章", period: "1840—1919 旧民主主义革命时期", topic: "鸦片战争",
      stem: "近代中国第一个不平等条约是", options: ["《南京条约》", "《北京条约》", "《马关条约》", "《辛丑条约》"],
      ans: "A", explanation: "1842 年鸦片战争结束后签订《南京条约》，是中国近代史上第一个不平等条约。",
      source: "测试夹具（自拟题，非真题）", origin: "资料原题", keywords: ["南京条约"]
    },
    {
      id: "q2", type: "single", chapter: "第四章", period: "1919—1949 新民主主义革命时期", topic: "五四运动",
      stem: "五四运动爆发于", options: ["1915 年", "1919 年", "1921 年", "1927 年"],
      ans: "B", explanation: "1919 年 5 月 4 日，北京学生举行游行示威，五四运动爆发。",
      source: "测试夹具（自拟题，非真题）", origin: "资料原题", keywords: ["五四运动"]
    },
    {
      id: "q3", type: "multi", chapter: "第四章", period: "1919—1949 新民主主义革命时期", topic: "中国共产党成立",
      stem: "下列属于中共一大内容的有", options: ["确定党的名称为中国共产党", "通过中国共产党第一个纲领", "选举产生中央局，陈独秀任书记", "提出反帝反封建的民主革命纲领"],
      ans: "ABC", explanation: "A、B、C 均为中共一大内容；反帝反封建的民主革命纲领由中共二大提出，D 不选。",
      source: "测试夹具（自拟题，非真题）", origin: "资料原题", keywords: ["中共一大"]
    },
    {
      id: "q4", type: "judge", chapter: "第三章", period: "1840—1919 旧民主主义革命时期", topic: "辛亥革命",
      stem: "辛亥革命推翻了清王朝统治，结束了中国两千多年的君主专制制度。", options: ["正确", "错误"],
      ans: "正确", explanation: "辛亥革命推翻清朝统治，结束了两千多年的君主专制制度，但并未改变半殖民地半封建社会性质。",
      source: "测试夹具（自拟题，非真题）", origin: "资料原题", keywords: ["辛亥革命"]
    },
    {
      id: "q5", type: "fill", chapter: "第十一章", period: "1949 年以后", topic: "改革开放",
      stem: "1978 年 12 月召开的中共十一届三中全会，作出把党和国家工作中心转移到________上来、实行改革开放的历史性决策。",
      ans: "经济建设", accepted: ["经济建设"], explanation: "中共十一届三中全会把党和国家工作中心转移到经济建设上来。",
      source: "测试夹具（自拟题，非真题）", origin: "人工拓展", keywords: ["中共十一届三中全会"]
    },
    {
      id: "q6", type: "term", chapter: "第一章", period: "1840—1919 旧民主主义革命时期", topic: "鸦片战争",
      stem: "名词解释：南京条约", ans: "1842 年签订，是近代中国第一个不平等条约。", points: ["时间：1842 年", "地位：中国近代第一个不平等条约", "内容要点：割香港岛、赔款、五口通商、协定关税"],
      explanation: "答题时先交代时间与地位，再写主要内容和影响。", source: "测试夹具（自拟题，非真题）", origin: "人工拓展", keywords: ["南京条约"]
    },
    {
      id: "q7", type: "short", chapter: "第四章", period: "1919—1949 新民主主义革命时期", topic: "五四运动",
      stem: "简述五四运动的历史意义。", ans: "五四运动是中国旧民主主义革命走向新民主主义革命的转折点，促进了马克思主义在中国的传播及其与工人运动的结合，为中国共产党的成立作了思想上和干部上的准备。",
      points: ["新民主主义革命的开端", "促进马克思主义传播", "促进马克思主义与工人运动结合", "为中国共产党成立作了思想上和干部上的准备"],
      explanation: "按“性质转折—思想传播—阶级力量—建党准备”四个层次记忆。", source: "测试夹具（自拟题，非真题）", origin: "人工拓展", keywords: ["五四运动"]
    },
    {
      id: "q8", type: "material", chapter: "第四章", period: "1919—1949 新民主主义革命时期", topic: "中国共产党成立",
      stem: "根据材料，说明中国共产党成立的历史意义。",
      material: "中国共产党的诞生，是开天辟地的大事变，深刻改变了近代以后中华民族发展的方向和进程，深刻改变了中国人民和中华民族的前途和命运。",
      materialSource: "《中共中央关于党的百年奋斗重大成就和历史经验的决议》",
      ans: "中国共产党的成立，使中国革命有了坚强的领导核心，有了科学指导思想，有了新的革命方法，中国革命面貌焕然一新。",
      points: ["坚强领导核心", "科学指导思想", "新的革命方法", "中国革命面貌焕然一新"],
      explanation: "材料题先从材料提取“开天辟地的大事变”，再结合教材从领导核心、指导思想、革命方法三个方面作答。",
      source: "测试夹具（自拟题，非真题）", origin: "人工拓展", keywords: ["中国共产党成立"]
    }
  ],
  terms: [
    { id: "t1", name: "南京条约", aliases: ["《南京条约》"], category: "formal", definition: "1842 年清政府与英国签订，是中国近代史上第一个不平等条约。", source: "测试夹具 · 教材常识", chapter: "第一章" },
    { id: "t2", name: "五四运动", category: "formal", definition: "1919 年 5 月 4 日爆发的反帝反封建爱国运动，是新民主主义革命的开端。", source: "测试夹具 · 教材常识", chapter: "第四章" },
    { id: "t3", name: "辛亥革命", category: "formal", definition: "1911 年爆发的资产阶级民主革命，推翻了清王朝统治，结束了中国两千多年的君主专制制度。", source: "测试夹具 · 教材常识", chapter: "第三章" },
    { id: "t4", name: "中共一大", aliases: ["中国共产党第一次全国代表大会"], category: "formal", definition: "1921 年 7 月在上海召开，宣告中国共产党正式成立。", source: "测试夹具 · 教材常识", chapter: "第四章" },
    { id: "t5", name: "中共十一届三中全会", category: "formal", definition: "1978 年 12 月召开，作出把党和国家工作中心转移到经济建设上来、实行改革开放的历史性决策。", source: "测试夹具 · 教材常识", chapter: "第十一章" },
    { id: "t6", name: "师夷长技以制夷", category: "excerpt", definition: "魏源在《海国图志》中提出的主张。", source: "测试夹具 · 资料原句", chapter: "第一章" },
    { id: "t7", name: "中国共产党成立", category: "formal", definition: "1921 年中共一大宣告中国共产党正式成立，是开天辟地的大事变。", source: "测试夹具 · 教材常识", chapter: "第四章" }
  ],
  notes: [
    { id: "n1", title: "鸦片战争与《南京条约》", chapter: "第一章", body: "1842 年《南京条约》签订，中国开始沦为半殖民地半封建社会。", source: "测试夹具", kind: "textbook" },
    { id: "n2", title: "五四运动", chapter: "第四章", body: "1919 年五四运动是新民主主义革命的开端。", source: "测试夹具", kind: "textbook" },
    { id: "n3", title: "速记：一大", chapter: "第四章", body: "1921 年中共一大：上海、嘉兴南湖；宣告成立。", source: "测试夹具", kind: "memory" }
  ],
  timeline: [
    { id: "tl1", year: "1842", title: "《南京条约》签订", text: "中国近代第一个不平等条约。", chapter: "第一章" },
    { id: "tl2", year: "1919", title: "五四运动", text: "新民主主义革命的开端。", chapter: "第四章" },
    { id: "tl3", year: "1921", title: "中共一大", text: "中国共产党成立。", chapter: "第四章" }
  ],
  comparisons: [
    { id: "c1", title: "旧民主主义革命 vs 新民主主义革命", left: "旧民主主义革命", right: "新民主主义革命", rows: [
      { a: "领导阶级：资产阶级", b: "领导阶级：无产阶级" },
      { a: "指导思想：三民主义", b: "指导思想：马克思主义" },
      { a: "革命前途：资本主义", b: "革命前途：社会主义" }
    ] }
  ],
  cards: [
    { id: "cd1", type: "条约", title: "《南京条约》", body: "1842 年，中国近代第一个不平等条约。", source: "测试夹具" },
    { id: "cd2", type: "会议", title: "中共一大", body: "1921 年，宣告中国共产党成立。", source: "测试夹具" }
  ],
  mock: {
    title: "测试模拟卷", total: 100, suggestMinutes: 30,
    sections: [
      { name: "单项选择", type: "single", perItem: 20, items: ["q1", "q2"], scoreMax: 40 },
      { name: "多项选择", type: "multi", perItem: 20, items: ["q3"], scoreMax: 20 },
      { name: "判断", type: "judge", perItem: 20, items: ["q4"], scoreMax: 20 },
      { name: "简答", type: "short", perItem: 20, items: ["q7"], scoreMax: 20 }
    ]
  }
};
