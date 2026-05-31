const $ = (id) => document.getElementById(id);

const VOICE_CATALOG = [
  {"voice": "Cherry", "name": "芊悦", "gender": "女声", "description": "阳光积极、亲切自然小姐姐", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash", "qwen-tts"]},
  {"voice": "Serena", "name": "苏瑶", "gender": "女声", "description": "温柔小姐姐", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash", "qwen-tts"]},
  {"voice": "Ethan", "name": "晨煦", "gender": "男声", "description": "标准普通话，带部分北方口音。阳光、温暖、活力、朝气", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash", "qwen-tts"]},
  {"voice": "Chelsie", "name": "千雪", "gender": "女声", "description": "二次元虚拟女友", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash", "qwen-tts"]},
  {"voice": "Momo", "name": "茉兔", "gender": "女声", "description": "撒娇搞怪，逗你开心", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Vivian", "name": "十三", "gender": "女声", "description": "拽拽的、可爱的小暴躁", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Moon", "name": "月白", "gender": "男声", "description": "率性帅气的月白", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Maia", "name": "四月", "gender": "女声", "description": "知性与温柔的碰撞", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Kai", "name": "凯", "gender": "男声", "description": "耳朵的一场SPA", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Nofish", "name": "不吃鱼", "gender": "男声", "description": "不会翘舌音的设计师", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Bella", "name": "萌宝", "gender": "女声", "description": "喝酒不打醉拳的小萝莉", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Jennifer", "name": "詹妮弗", "gender": "女声", "description": "品牌级、电影质感般美语女声", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Ryan", "name": "甜茶", "gender": "男声", "description": "节奏拉满，戏感炸裂，真实与张力共舞", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Katerina", "name": "卡捷琳娜", "gender": "女声", "description": "御姐音色，韵律回味十足", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Aiden", "name": "艾登", "gender": "男声", "description": "精通厨艺的美语大男孩", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Eldric Sage", "name": "沧明子", "gender": "男声", "description": "沉稳睿智的老者，沧桑如松却心明如镜", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Mia", "name": "乖小妹", "gender": "女声", "description": "温顺如春水，乖巧如初雪", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Mochi", "name": "沙小弥", "gender": "男声", "description": "聪明伶俐的小大人，童真未泯却早慧如禅", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Bellona", "name": "燕铮莺", "gender": "女声", "description": "声音洪亮，吐字清晰，人物鲜活，听得人热血沸腾；金戈铁马入梦来，字正腔圆间尽显千面人声的江湖", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Vincent", "name": "田叔", "gender": "男声", "description": "一口独特的沙哑烟嗓，一开口便道尽了千军万马与江湖豪情", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Bunny", "name": "萌小姬", "gender": "女声", "description": "“萌属性”爆棚的小萝莉", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Neil", "name": "阿闻", "gender": "男声", "description": "平直的基线语调，字正腔圆的咬字发音，这就是最专业的新闻主持人", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Elias", "name": "墨讲师", "gender": "女声", "description": "既保持学科严谨性，又通过叙事技巧将复杂知识转化为可消化的认知模块", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Arthur", "name": "徐大爷", "gender": "男声", "description": "被岁月和旱烟浸泡过的质朴嗓音，不疾不徐地摇开了满村的奇闻异事", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Nini", "name": "邻家妹妹", "gender": "女声", "description": "糯米糍一样又软又黏的嗓音，那一声声拉长了的“哥哥”，甜得能把人的骨头都叫酥了", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Seren", "name": "小婉", "gender": "女声", "description": "温和舒缓的声线，助你更快地进入睡眠，晚安，好梦", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Pip", "name": "顽屁小孩", "gender": "男声", "description": "调皮捣蛋却充满童真的他来了，这是你记忆中的小新吗", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Stella", "name": "少女阿月", "gender": "女声", "description": "平时是甜到发腻的迷糊少女音，但在喊出“代表月亮消灭你”时，瞬间充满不容置疑的爱与正义", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-instruct-flash", "qwen3-tts-flash"]},
  {"voice": "Bodega", "name": "博德加", "gender": "男声", "description": "热情的西班牙大叔", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Sonrisa", "name": "索尼莎", "gender": "女声", "description": "热情开朗的拉美大姐", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Alek", "name": "阿列克", "gender": "男声", "description": "一开口，是战斗民族的冷，也是毛呢大衣下的暖", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Dolce", "name": "多尔切", "gender": "男声", "description": "慵懒的意大利大叔", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Sohee", "name": "素熙", "gender": "女声", "description": "温柔开朗，情绪丰富的韩国欧尼", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Ono Anna", "name": "小野杏", "gender": "女声", "description": "鬼灵精怪的青梅竹马", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Lenn", "name": "莱恩", "gender": "男声", "description": "理性是底色，叛逆藏在细节里——穿西装也听后朋克的德国青年", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Emilien", "name": "埃米尔安", "gender": "男声", "description": "浪漫的法国大哥哥", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Andre", "name": "安德雷", "gender": "男声", "description": "声音磁性，自然舒服、沉稳男生", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Radio Gol", "name": "拉迪奥·戈尔", "gender": "男声", "description": "足球诗人Rádio Gol！今天我要用名字为你们解说足球", "languages": "中文（普通话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Jada", "name": "上海-阿珍", "gender": "女声", "description": "风风火火的沪上阿姐", "languages": "中文（上海话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Dylan", "name": "北京-晓东", "gender": "男声", "description": "北京胡同里长大的少年", "languages": "中文（北京话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Li", "name": "南京-老李", "gender": "男声", "description": "耐心的瑜伽老师", "languages": "中文（南京话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Marcus", "name": "陕西-秦川", "gender": "男声", "description": "面宽话短，心实声沉——老陕的味道", "languages": "中文（陕西话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Roy", "name": "闽南-阿杰", "gender": "男声", "description": "诙谐直爽、市井活泼的台湾哥仔形象", "languages": "中文（闽南语）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Peter", "name": "天津-李彼得", "gender": "男声", "description": "天津相声，专业捧哏", "languages": "中文（天津话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Sunny", "name": "四川-晴儿", "gender": "女声", "description": "甜到你心里的川妹子", "languages": "中文（四川话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Eric", "name": "四川-程川", "gender": "男声", "description": "一个跳脱市井的四川成都男子", "languages": "中文（四川话）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Rocky", "name": "粤语-阿强", "gender": "男声", "description": "幽默风趣的阿强，在线陪聊", "languages": "中文（粤语）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
  {"voice": "Kiki", "name": "粤语-阿清", "gender": "女声", "description": "甜美的港妹闺蜜", "languages": "中文（粤语）、英语、法语、德语、俄语、意大利语、西班牙语、葡萄牙语、日语、韩语", "models": ["qwen3-tts-flash"]},
];

const serviceForm = $("serviceForm");
const ttsForm = $("ttsForm");
const startBtn = $("startBtn");
const restartBtn = $("restartBtn");
const stopBtn = $("stopBtn");
const jsonBtn = $("jsonBtn");
const audioBtn = $("audioBtn");
const refreshBtn = $("refreshBtn");
const resetUsageBtn = $("resetUsageBtn");
const output = $("output");
const player = $("player");
const statusDot = $("statusDot");
const statusText = $("statusText");
const serviceUrl = $("serviceUrl");
const voice = $("voice");
const customVoiceWrap = $("customVoiceWrap");

let state = {
  running: false,
  url: "http://127.0.0.1:8000",
};

let totals = loadTotals();
let balance = loadBalance();

function pretty(data) {
  return JSON.stringify(data, null, 2);
}

function show(data) {
  output.textContent = typeof data === "string" ? data : pretty(data);
}

function loadTotals() {
  try {
    const data = JSON.parse(localStorage.getItem("qwen_tts_usage_totals") || "{}");
    return {
      requests: Number(data.requests || 0),
      billedCharacters: Number(data.billedCharacters || 0),
      costCny: Number(data.costCny || 0),
    };
  } catch {
    return { requests: 0, billedCharacters: 0, costCny: 0 };
  }
}

function saveTotals() {
  localStorage.setItem("qwen_tts_usage_totals", JSON.stringify(totals));
}

function loadBalance() {
  const value = Number(localStorage.getItem("qwen_tts_aliyun_balance") || "");
  return Number.isFinite(value) && value >= 0 ? value : null;
}

function saveBalance(value) {
  if (value === null) {
    localStorage.removeItem("qwen_tts_aliyun_balance");
    return;
  }
  localStorage.setItem("qwen_tts_aliyun_balance", String(value));
}

function isHanCharacter(char) {
  const code = char.codePointAt(0);
  return (
    (code >= 0x3400 && code <= 0x4dbf) ||
    (code >= 0x4e00 && code <= 0x9fff) ||
    (code >= 0xf900 && code <= 0xfaff) ||
    (code >= 0x20000 && code <= 0x2a6df) ||
    (code >= 0x2a700 && code <= 0x2b73f) ||
    (code >= 0x2b740 && code <= 0x2b81f) ||
    (code >= 0x2b820 && code <= 0x2ceaf) ||
    (code >= 0x2ceb0 && code <= 0x2ebef) ||
    (code >= 0x30000 && code <= 0x3134f)
  );
}

function billedCharacters(text) {
  let total = 0;
  for (const char of text) {
    total += isHanCharacter(char) ? 2 : 1;
  }
  return total;
}

function unitPrice() {
  const value = Number($("unitPrice").value);
  return Number.isFinite(value) && value >= 0 ? value : 0.8;
}

function costForCharacters(chars) {
  return (chars / 10000) * unitPrice();
}

function maxSegmentChars() {
  const value = Number($("maxSegmentChars").value);
  if (!Number.isFinite(value)) {
    return 600;
  }
  return Math.max(1, Math.min(600, Math.floor(value)));
}

function currency(value) {
  return `¥${Number(value || 0).toFixed(6)}`;
}

function balanceCurrency(value) {
  return `¥${Number(value || 0).toFixed(2)}`;
}

function currentEstimate() {
  const chars = billedCharacters($("text").value || "");
  return {
    billed_characters: chars,
    estimated_segments: Math.max(1, Math.ceil(chars / maxSegmentChars())),
    estimated_cost_cny: costForCharacters(chars),
    unit_price_cny_per_10k_characters: unitPrice(),
  };
}

function renderUsage(current = currentEstimate()) {
  $("currentChars").textContent = String(current.billed_characters || 0);
  $("currentSegments").textContent = String(current.estimated_segments || current.segment_count || 1);
  $("currentCost").textContent = currency(current.estimated_cost_cny || 0);
  $("totalRequests").textContent = String(totals.requests);
  $("totalChars").textContent = String(totals.billedCharacters);
  $("totalCost").textContent = currency(totals.costCny);
  $("displayBalance").textContent = balance === null ? "未填写" : balanceCurrency(balance);
  $("remainingBalance").textContent = balance === null ? "未填写" : balanceCurrency(balance - totals.costCny);
}

function addUsage(current) {
  totals.requests += 1;
  totals.billedCharacters += Number(current.billed_characters || 0);
  totals.costCny += Number(current.estimated_cost_cny || 0);
  saveTotals();
  renderUsage(current);
}

function voiceLabel(item) {
  return `${item.voice}｜${item.name}｜${item.gender}`;
}

function selectedVoiceItem() {
  return VOICE_CATALOG.find((entry) => entry.voice === voice.value);
}

function preferredModelFor(item) {
  if (!item?.models?.length) {
    return $("model").value.trim() || "qwen3-tts-instruct-flash";
  }
  return (
    item.models.find((model) => model === "qwen3-tts-instruct-flash") ||
    item.models.find((model) => model === "qwen3-tts-flash") ||
    item.models[0]
  );
}

function ensureCompatibleModel(item, silent = false) {
  if (!item?.models?.length) {
    return $("model").value.trim() || "qwen3-tts-instruct-flash";
  }
  const current = $("model").value.trim();
  if (item.models.includes(current)) {
    return current;
  }
  const next = preferredModelFor(item);
  $("model").value = next;
  if (!silent) {
    show({
      notice: "已根据所选音色自动切换模型。",
      voice: item.voice,
      model: next,
      supported_models: item.models,
    });
  }
  return next;
}

function renderVoiceOptions() {
  const query = $("voiceSearch").value.trim().toLowerCase();
  const selected = voice.value || "Cherry";
  const matches = VOICE_CATALOG.filter((item) => {
    const haystack = `${item.voice} ${item.name} ${item.gender} ${item.description}`.toLowerCase();
    return !query || haystack.includes(query);
  });

  voice.innerHTML = "";
  for (const item of matches) {
    const option = document.createElement("option");
    option.value = item.voice;
    option.textContent = voiceLabel(item);
    voice.appendChild(option);
  }
  const custom = document.createElement("option");
  custom.value = "custom";
  custom.textContent = "自定义｜输入 voice id";
  voice.appendChild(custom);

  if ([...voice.options].some((option) => option.value === selected)) {
    voice.value = selected;
  } else {
    voice.value = matches[0]?.voice || "custom";
  }
  updateVoiceInfo();
}

function updateVoiceInfo() {
  const item = selectedVoiceItem();
  customVoiceWrap.classList.toggle("hidden", voice.value !== "custom");
  if (!item) {
    $("voiceInfo").innerHTML = "<strong>自定义音色</strong><span>请输入阿里云文档中的 voice 参数或你的复刻/设计音色 ID。</span>";
    return;
  }
  ensureCompatibleModel(item, true);
  $("voiceInfo").innerHTML = `<strong>${item.voice}｜${item.name}｜${item.gender}</strong><span>${item.description}</span><span>支持模型：${item.models.join("、")}</span>`;
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const text = await response.text();
  const data = text ? JSON.parse(text) : {};
  if (!response.ok) {
    throw data;
  }
  return data;
}

function servicePayload() {
  return {
    api_key: $("apiKey").value.trim(),
    host: $("host").value.trim() || "127.0.0.1",
    port: Number($("port").value || 8000),
    region: $("region").value,
    base_url: $("baseUrl").value.trim(),
  };
}

function parseObjectField(id, label) {
  const value = $(id).value.trim();
  if (!value) {
    return undefined;
  }
  try {
    const parsed = JSON.parse(value);
    if (!parsed || Array.isArray(parsed) || typeof parsed !== "object") {
      throw new Error(`${label} 必须是 JSON 对象`);
    }
    return parsed;
  } catch (error) {
    throw new Error(`${label}: ${error.message}`);
  }
}

function ttsPayload() {
  const selectedVoice = voice.value === "custom" ? $("customVoice").value.trim() : voice.value;
  if (!selectedVoice) {
    throw new Error("请填写自定义音色。");
  }
  const item = selectedVoiceItem();
  const model = voice.value === "custom" ? $("model").value.trim() || "qwen3-tts-instruct-flash" : ensureCompatibleModel(item, true);

  const payload = {
    text: $("text").value,
    voice: selectedVoice,
    model,
    language_type: $("languageType").value,
    instructions: $("instructions").value.trim() || undefined,
    optimize_instructions: $("optimizeInstructions").checked,
    download: $("download").checked,
    stream: $("stream").checked,
    audio_format: $("audioFormat").value,
    unit_price_cny_per_10k: unitPrice(),
    max_segment_chars: maxSegmentChars(),
  };

  const extraInput = parseObjectField("extraInput", "额外 input");
  const extraPayload = parseObjectField("extraPayload", "额外顶层参数");
  if (extraInput) {
    payload.extra_input = extraInput;
  }
  if (extraPayload) {
    payload.extra_payload = extraPayload;
  }
  return payload;
}

function applyStatus(next) {
  state = next;
  const config = next.config || {};
  $("host").value = config.host || "127.0.0.1";
  $("port").value = config.port || 8000;
  $("region").value = config.region || "cn";
  $("baseUrl").value = config.base_url || "";
  $("unitPrice").value = $("unitPrice").value || "0.8";
  serviceUrl.textContent = next.url || "http://127.0.0.1:8000";

  const processAlive = Boolean(next.process_alive || next.running);
  statusDot.classList.toggle("running", Boolean(next.running));
  statusDot.classList.toggle("stopped", !next.running);
  statusText.textContent = next.running ? `运行中 PID ${next.pid}` : processAlive ? `未响应 PID ${next.pid}` : "已关闭";
  const version = next.health?.response?.version || (next.running ? "旧版本或未知" : "未启动");
  $("serviceVersion").textContent = `后台版本：${version}`;
  startBtn.disabled = processAlive;
  restartBtn.disabled = false;
  stopBtn.disabled = !processAlive;
  jsonBtn.disabled = false;
  audioBtn.disabled = false;
}

function assertServiceRunning() {
  if (!state.running) {
    throw new Error("TTS 服务还没有启动。请先在左侧填写 API Key 并点击“启动”。");
  }
}

async function refreshStatus(showOutput = false) {
  const next = await api("/api/status");
  applyStatus(next);
  if (showOutput) {
    show(next);
  }
}

async function startService(event) {
  event.preventDefault();
  startBtn.disabled = true;
  statusText.textContent = "启动中";
  try {
    const next = await api("/api/start", {
      method: "POST",
      body: JSON.stringify(servicePayload()),
    });
    applyStatus(next);
    show(next);
  } catch (error) {
    await refreshStatus(false).catch(() => {});
    show(error);
  }
}

async function restartService() {
  restartBtn.disabled = true;
  statusText.textContent = "重启中";
  try {
    const next = await api("/api/restart", {
      method: "POST",
      body: JSON.stringify(servicePayload()),
    });
    applyStatus(next);
    show(next);
  } catch (error) {
    await refreshStatus(false).catch(() => {});
    show(error);
  } finally {
    restartBtn.disabled = false;
  }
}

async function stopService() {
  stopBtn.disabled = true;
  statusText.textContent = "关闭中";
  try {
    const next = await api("/api/stop", {
      method: "POST",
      body: JSON.stringify({}),
    });
    applyStatus(next);
    show(next);
  } catch (error) {
    await refreshStatus(false).catch(() => {});
    show(error);
  }
}

async function generateJson() {
  jsonBtn.disabled = true;
  show({ status: "生成中", mode: "返回 URL", voice: voice.value, model: $("model").value });
  try {
    assertServiceRunning();
    const response = await fetch(`${state.url}/v1/tts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(ttsPayload()),
    });
    const data = await response.json();
    if (!response.ok) {
      show(data);
      return;
    }
    const usage = data.local_usage_estimate || currentEstimate();
    addUsage(usage);
    show(data);
    const audioUrl = data?.output?.audio?.url;
    if (audioUrl) {
      player.src = audioUrl;
    }
  } catch (error) {
    show({ error: error.message || error });
  } finally {
    jsonBtn.disabled = false;
  }
}

async function generateAudio(event) {
  event.preventDefault();
  audioBtn.disabled = true;
  show({ status: "生成中", mode: "直接返回音频", voice: voice.value, model: $("model").value });
  try {
    assertServiceRunning();
    const response = await fetch(`${state.url}/v1/tts/audio`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(ttsPayload()),
    });
    if (!response.ok) {
      const data = await response.json();
      show(data);
      return;
    }
    const blob = await response.blob();
    const usage = currentEstimate();
    addUsage(usage);
    const url = URL.createObjectURL(blob);
    player.src = url;
    player.play().catch(() => {});
    show({
      ok: true,
      content_type: response.headers.get("Content-Type"),
      bytes: blob.size,
      local_usage_estimate: usage,
    });
  } catch (error) {
    show({ error: error.message || error });
  } finally {
    audioBtn.disabled = false;
  }
}

voice.addEventListener("change", updateVoiceInfo);
$("voiceSearch").addEventListener("input", renderVoiceOptions);

$("text").addEventListener("input", () => renderUsage());
$("unitPrice").addEventListener("input", () => renderUsage());
$("maxSegmentChars").addEventListener("input", () => renderUsage());
resetUsageBtn.addEventListener("click", () => {
  totals = { requests: 0, billedCharacters: 0, costCny: 0 };
  saveTotals();
  renderUsage();
});
$("aliyunBalance").addEventListener("input", () => {
  const raw = $("aliyunBalance").value.trim();
  balance = raw === "" ? null : Math.max(0, Number(raw));
  if (!Number.isFinite(balance)) {
    balance = null;
  }
  saveBalance(balance);
  renderUsage();
});

serviceForm.addEventListener("submit", startService);
restartBtn.addEventListener("click", restartService);
stopBtn.addEventListener("click", stopService);
ttsForm.addEventListener("submit", generateAudio);
jsonBtn.addEventListener("click", generateJson);
refreshBtn.addEventListener("click", () => refreshStatus(true).catch(show));

refreshStatus(true).catch(show);
if (balance !== null) {
  $("aliyunBalance").value = String(balance);
}
renderVoiceOptions();
renderUsage();
setInterval(() => refreshStatus(false).catch(() => {}), 5000);
