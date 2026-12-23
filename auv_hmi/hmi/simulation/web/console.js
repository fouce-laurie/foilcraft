"use strict";

const byId = (id) => document.getElementById(id);
const token = document.querySelector('meta[name="simulator-token"]').content;
const groups = new Map();
const commandEditors = new Map();
const modeCurrent = byId("mode-current");
const modeTarget = byId("mode-target");
const connection = byId("connection");
let activeMode = null;
let cycle = null;
let firstFrameAfterStop = false;
let telemetryBusy = false;
let refreshing = false;
let historyRevision = -1;
let modeDirty = false;
let framePanel = null;

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function feedback(text, error = false) {
  byId("feedback").textContent = text;
  byId("feedback").dataset.state = error ? "error" : "ok";
}

function connected(online) {
  connection.dataset.state = online ? "online" : "error";
  connection.textContent = online ? "已连接 · 本机模拟" : "模拟服务未连接";
}

async function request(action, data = {}) {
  let response;
  try {
    response = await fetch("/api/session", {
      method: "POST",
      headers: {"Content-Type": "application/json", "X-Simulator-Token": token},
      body: JSON.stringify({action, ...data}),
    });
  } catch (error) {
    connected(false);
    if (cycle) stopCycle();
    throw new Error("无法连接上位机，请确认程序正在运行");
  }
  const payload = await response.json();
  connected(response.status !== 403 && response.status < 500);
  if (!response.ok) throw new Error(payload.error || "模拟请求失败");
  return payload;
}

function option(value, text = value) {
  const node = element("option", text);
  node.value = value;
  return node;
}

function buildFields(fields, container) {
  const editors = new Map();
  for (const field of fields) {
    const select = field.options.length > 0;
    const editor = element(select ? "select" : "input");
    if (select) {
      editor.append(option("", "—"));
      for (const item of field.options) editor.append(Array.isArray(item) ? option(...item) : option(item));
    } else {
      editor.type = field.text ? "text" : "number";
      editor.placeholder = "—";
      if (field.text) editor.maxLength = 160;
      else {
        editor.step = "any";
        if (field.minimum !== null) editor.min = field.minimum;
        if (field.maximum !== null) editor.max = field.maximum;
      }
    }
    editor.dataset.field = field.key;
    const label = element("label", field.label, field.text ? "field-text" : "");
    if (field.unit) label.append(element("span", field.unit, "field-unit"));
    const live = element("small", "", "field-live");
    live.hidden = true;
    label.append(editor, live);
    container.append(label);
    const entry = {field, editor, label, live, reported: null, dirty: false};
    editors.set(field.key, entry);
    const markDraft = () => { entry.dirty = true; showReading(entry); };
    editor.addEventListener("input", markDraft);
    editor.addEventListener("change", markDraft);
  }
  const refresh = () => {
    for (const {field, editor, label} of editors.values()) {
      if (!field.when.length) continue;
      const [on, match] = field.when;
      const mode = editors.get(on).editor.value;
      label.hidden = Boolean(mode && mode !== match);
      editor.disabled = label.hidden;
    }
  };
  container.addEventListener("change", refresh);
  return {editors, refresh};
}

function readInputs(entries) {
  const values = {};
  for (const [key, {editor}] of entries) {
    editor.removeAttribute("aria-invalid");
    if (editor.disabled) continue;
    if (editor.validity.badInput) {
      editor.setAttribute("aria-invalid", "true");
      throw new Error("请检查高亮的数值输入");
    }
    if (!editor.value.trim()) continue;
    values[key] = editor.type === "number" ? editor.valueAsNumber : editor.value;
  }
  return values;
}

function showReading({editor, field, live, reported, dirty}) {
  live.hidden = !dirty || reported == null || editor.value === String(reported);
  if (live.hidden) return;
  const display = field.options.find(item => Array.isArray(item) && item[0] === reported)?.[1] ?? reported;
  live.textContent = `艇端 ${display}${field.unit ? " " + field.unit : ""}`;
}

function syncFields(entries, values) {
  for (const [key, entry] of entries.editors) {
    entry.reported = values[key] ?? null;
    const shown = entry.reported == null ? "" : String(entry.reported);
    if (!entry.dirty && entry.editor.value !== shown) entry.editor.value = shown;
    showReading(entry);
  }
  entries.refresh();
}

function finishEdits(entries, sent, accepted) {
  for (const key of accepted) {
    const entry = entries.get(key);
    if (!entry || !(key in sent)) continue;
    const current = entry.editor.type === "number" ? entry.editor.valueAsNumber : entry.editor.value;
    if (current === sent[key]) entry.dirty = false;
  }
}

function loadDrafts(entries, example) {
  for (const entry of entries.editors.values()) {
    const {field, editor} = entry;
    editor.value = example ? field.example ?? "" : "";
    entry.dirty = true;
    showReading(entry);
    editor.removeAttribute("aria-invalid");
  }
  entries.refresh();
}

function modeDraft() {
  if (!modeCurrent.value) return null;
  if (!modeTarget.value) return {current: modeCurrent.value};
  return {current: modeCurrent.value, target: modeTarget.value};
}

function updateModeControls() {
  modeTarget.disabled = !modeCurrent.value;
  for (const item of modeTarget.options) item.disabled = Boolean(item.value && item.value === modeCurrent.value);
  if (modeCurrent.value === modeTarget.value) modeTarget.value = "";
  byId("complete-mode").disabled = !activeMode?.target;
}

function renderMode(mode, rawCode = null) {
  activeMode = mode;
  if (!modeDirty) {
    modeCurrent.value = mode?.current ?? "";
    modeTarget.value = mode?.target ?? "";
  }
  const output = byId("active-mode");
  output.textContent = mode?.target ? `${mode.current} → ${mode.target}` : mode?.current ||
    (rawCode == null ? "待回报" : `模态码 ${rawCode}`);
  output.classList.toggle("transition", Boolean(mode?.target));
  updateModeControls();
}

async function sendTelemetry(entries, mode, {repeatKeys, quiet = false, intervalMs} = {}) {
  if (telemetryBusy) {
    if (!quiet) feedback("正在发送上一帧，请稍候。");
    return false;
  }
  telemetryBusy = true;
  try {
    const inputs = repeatKeys ? {} : readInputs(entries);
    const values = Object.fromEntries(Object.entries(inputs).filter(([key]) => entries.get(key).dirty));
    const repeat = repeatKeys ?? Object.keys(inputs).filter(key => !(key in values));
    if (mode) values.mode = mode;
    const restarting = firstFrameAfterStop;
    const result = await request("telemetry", {values, repeat, intervalMs: restarting ? 0 : intervalMs});
    if (restarting && result.accepted.length) firstFrameAfterStop = false;
    finishEdits(entries, values, result.accepted);
    if (result.accepted.includes("mode")) {
      modeDirty = JSON.stringify(modeDraft()) !== JSON.stringify(mode);
      renderMode(mode);
    }
    const errors = Object.entries(result.errors);
    for (const [key] of errors) entries.get(key)?.editor.setAttribute("aria-invalid", "true");
    if (!quiet || errors.length) {
      const details = errors.map(([key, reason]) => `${entries.get(key)?.field.label ?? key}（${reason}）`).join("，");
      feedback(`第 ${result.sequence} 帧 · 已发送 ${result.accepted.length} 项${details ? ` · ${details}` : ""}`, Boolean(errors.length));
    }
    if (!quiet) await refresh();
    return errors.length === 0;
  } catch (error) {
    feedback(error.message, true);
    return false;
  } finally {
    telemetryBusy = false;
  }
}

function allTelemetry() {
  return new Map([...groups.values()].flatMap(({editors}) => [...editors]));
}

function stopCycle() {
  if (cycle !== null) firstFrameAfterStop = true;
  clearInterval(cycle);
  cycle = null;
  byId("cycle").setAttribute("aria-pressed", "false");
  byId("cycle").textContent = "开始周期发送";
  byId("interval").disabled = false;
}

function buildTelemetry(schema) {
  for (const group of schema) {
    const card = element("section", "", "card");
    const header = element("div", "", "card-head");
    const button = element("button", "发送本组");
    button.type = "button";
    button.setAttribute("aria-label", `发送${group.label}遥测`);
    header.append(element("h3", group.label), button);
    const fields = element("div", "", "fields");
    const entries = buildFields(group.fields, fields);
    groups.set(group.key, entries);
    button.addEventListener("click", () => sendTelemetry(entries.editors, null));
    card.append(header, fields);
    byId("telemetry-groups").append(card);
  }
}

function buildCommands(schema) {
  const sections = new Map();
  for (const group of schema) {
    if (!sections.has(group.section)) {
      const section = element("section", "", "command-section");
      const grid = element("div", "", "command-grid");
      section.append(element("h2", group.section), grid);
      byId("command-groups").append(section);
      sections.set(group.section, grid);
    }
    const panel = element("details", "", "command");
    panel.dataset.group = group.key;
    panel.append(element("summary", group.label));
    const fields = element("div", "", "fields");
    const entries = buildFields(group.fields, fields);
    commandEditors.set(group.key, entries);
    const actions = element("div", "", "command-actions");
    const resultLabel = element("span", "", "command-feedback");
    resultLabel.setAttribute("role", "status");
    const save = element("button", "写入艇端参数");
    save.type = "button";
    save.addEventListener("click", async () => {
      save.disabled = true;
      try {
        const inputs = readInputs(entries.editors);
        const changed = Object.fromEntries(Object.entries(inputs).filter(([key]) => entries.editors.get(key).dirty));
        const values = Object.keys(changed).length ? changed : inputs;
        const result = await request("parameters", {group: group.key, values});
        finishEdits(entries.editors, values, result.accepted);
        syncFields(entries, result.values);
        resultLabel.textContent = `已写入 ${result.accepted.length} 项`;
        resultLabel.dataset.state = "ok";
        feedback(`${group.label}已写入 ${result.accepted.length} 项艇端参数`);
      } catch (error) {
        resultLabel.textContent = error.message;
        resultLabel.dataset.state = "error";
        feedback(error.message, true);
      } finally {
        save.disabled = false;
      }
    });
    actions.append(resultLabel, save);
    panel.append(fields, actions);
    sections.get(group.section).append(panel);
  }
  byId("command-groups").querySelector("details").open = true;
}

async function refresh() {
  if (refreshing) return;
  refreshing = true;
  try {
    const result = await request("overview", {history: !byId("history").hidden, after: historyRevision});
    if (result.control) {
      connection.textContent = result.peer ? '上位机已连接' : '等待上位机连接';
      connection.dataset.state = result.peer ? 'online' : 'waiting';
      const {axes, counter, code, crc, crcErrors, rejected} = result.control;
      const command = code == null ? "等待遥控帧" : `遥控 #${counter} · 功能码 ${code.toString(16).padStart(2, "0").toUpperCase()}H · CRC16 ${crc}`;
      byId("wire-control").textContent = `${command} · 四轴 ${axes.join(", ")} · CRC 错误 ${crcErrors} · 拒收 ${rejected}`;
    }
    if (framePanel && result.frames) framePanel.sync(result.frames);
    for (const entries of groups.values()) syncFields(entries, result.telemetry);
    for (const [key, entries] of commandEditors) syncFields(entries, result.parameters[key] ?? {});
    renderMode(result.mode, result.telemetry["raw.mode_code"]);
    if (!result.events) return;
    historyRevision = result.eventRevision;
    const list = byId("history-list");
    const rows = result.events.filter((event) => event["来源"] === "模拟").map((event) => {
      const row = element("li");
      const details = element("details");
      const time = event["时间"].slice(11, 23);
      const data = event["内容"];
      const group = data?.["参数组"]?.[0];
      const groupTitle = group && document.querySelector(`[data-group="${CSS.escape(group)}"] summary`)?.textContent;
      details.append(element("summary", [time, event["方向"], event["类型"], groupTitle].filter(Boolean).join(" · ")),
                     element("pre", JSON.stringify(data, null, 2)));
      row.append(details);
      return row;
    });
    list.replaceChildren(...(rows.length ? rows : [element("li", "暂时没有模拟收发记录")]));
  } catch (error) {
    feedback(error.message, true);
  } finally {
    refreshing = false;
  }
}

async function initialise() {
  try {
    const response = await fetch("/schema.json");
    if (!response.ok) throw new Error("无法读取参数配置");
    const schema = await response.json();
    if (schema.wire) {
      byId("wire-control").hidden = false;
      byId("wire-fields").hidden = false;
      document.querySelector(".mode-body").hidden = true;
      document.querySelector(".mode-panel").classList.add("wire-header");
      document.querySelector('[data-panel="mission"]').hidden = true;
      document.querySelector('[data-panel="telemetry"]').textContent = '遥测帧';
      document.querySelector('#telemetry > .toolbar').hidden = true;
      byId('telemetry-groups').hidden = true;
      framePanel = buildFramePanel(schema);
    } else {
      buildTelemetry(schema.telemetry);
    }
    for (const mode of schema.modes) {
      modeCurrent.append(option(mode));
      modeTarget.append(option(mode));
    }
    buildCommands(schema.commands);
    feedback(schema.wire ? "参数使用十进制，功能码和 CRC16 使用十六进制。" :
                          "已连接。第二屏下发后自动回报，也可以在此手动发送实测值。");
    await refresh();
    setInterval(() => { if (!document.hidden) refresh(); }, 700);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
  } catch (error) {
    connected(false);
    feedback(error.message, true);
  }
}

for (const selector of [modeCurrent, modeTarget]) {
  selector.addEventListener("change", () => { modeDirty = true; updateModeControls(); });
}
byId("send-mode").addEventListener("click", () => {
  const mode = modeDraft();
  if (mode) sendTelemetry(new Map(), mode);
  else feedback("请先选择当前模态。", true);
});
byId("complete-mode").addEventListener("click", async () => {
  if (!activeMode?.target) return;
  const completed = {current: activeMode.target};
  if (await sendTelemetry(new Map(), completed)) {
    modeDirty = false;
    modeCurrent.value = completed.current;
    modeTarget.value = "";
    updateModeControls();
  }
});
byId("example").addEventListener("click", () => {
  for (const entries of groups.values()) loadDrafts(entries, true);
  if (!modeCurrent.value && [...modeCurrent.options].some(item => item.value === "水翼")) {
    modeCurrent.value = "水翼"; modeDirty = true;
  }
  updateModeControls();
  feedback("演示值已填入，发送后在第一屏查看。");
});
byId("clear").addEventListener("click", () => {
  stopCycle();
  for (const entries of groups.values()) loadDrafts(entries, false);
  modeDirty = true;
  modeCurrent.value = modeTarget.value = "";
  updateModeControls();
  feedback("已清空遥测草稿。");
});
byId("example-commands").addEventListener("click", () => {
  for (const entries of commandEditors.values()) loadDrafts(entries, true);
  feedback("组合示例已填入，展开指令组后可修改和写入。");
});
byId("send-all").addEventListener("click", () => sendTelemetry(allTelemetry(), modeDirty ? modeDraft() : null));
byId("cycle").addEventListener("click", async () => {
  if (cycle) {
    stopCycle();
    feedback("周期发送已停止。");
    return;
  }
  const entries = allTelemetry();
  const repeatKeys = [...entries].filter(([, {editor}]) => editor.value !== "").map(([key]) => key);
  const intervalMs = Number(byId("interval").value);
  if (!(await sendTelemetry(entries, null, {intervalMs: 0}))) return;
  byId("cycle").setAttribute("aria-pressed", "true");
  byId("cycle").textContent = "停止周期发送";
  byId("interval").disabled = true;
  cycle = setInterval(() => sendTelemetry(entries, null, {repeatKeys, quiet: true, intervalMs}), intervalMs);
  feedback("正在周期回报艇端最新值。修改草稿后可点击发送本组。");
});
for (const tab of document.querySelectorAll("[data-panel]")) {
  tab.addEventListener("click", () => {
    for (const item of document.querySelectorAll("[data-panel]")) {
      item.setAttribute("aria-pressed", String(item === tab));
      byId(item.dataset.panel).hidden = item !== tab;
    }
    if (tab.dataset.panel === "history") refresh();
  });
}
byId("refresh").addEventListener("click", refresh);
initialise();
async function sendMissionReport(clear) {
  const value = key => byId('mission-' + key).value.trim();
  const ids = key => value(key).split(/[，,、\s]+/).filter(Boolean);
  const frame = clear ? {clear: true} : {
    task: value('task'), route: value('route'), target: value('target'),
    reached: ids('reached'), pending: ids('pending'), radius: value('radius') ? Number(value('radius')) : null
  };
  try {
    await request('mission', {feedback: frame});
    feedback(clear ? '模拟艇端已结束本次执行反馈' : '模拟艇端已回报当前任务和航点状态');
  } catch (error) { feedback(error.message, true); }
}
byId('send-mission').addEventListener('click', () => sendMissionReport(false));
byId('clear-mission').addEventListener('click', () => sendMissionReport(true));

async function sendMapSample(arrived) {
  const origin = [121.06, 37.05];
  const task = byId('mission-task').value.trim() || '演练01';
  const waypoint = byId('mission-target').value.trim() || '02';
  const scope = {task, path_id: 1, origin};
  const points = [[-800,-400,0], [-520,-350,0], [-220,-260,0], [0,-100,0], [180,120,0], [250,380,0], [250,600,0]];
  const [longitude, latitude] = arrived ? [121.066745, 37.052253] : [121.058089, 37.047928];
  try {
    await request('mission_path', {feedback: {...scope, points}});
    await request('telemetry', {values: {longitude, latitude, fix_valid:'有效'}});
    await request('mission_guidance', {feedback: {...scope, waypoint, path_type:'曲线', guidance_mode:'LOS 曲线',
      guidance:arrived ? '到点' : '有效', arrival:arrived ? '已到达' : '未到达', cross_track:arrived ? 0 : 78.9,
      start_n:-800, start_e:-400, end_n:250, end_e:600, look_n:0, look_e:-100}});
    feedback(arrived ? '已回报到点，地图航点显示对勾' : '已发送模拟艇位、目标航迹和前视点，可在第三屏点击「复位」查看');
  } catch (error) { feedback(error.message, true); }
}
byId('send-los-sample').onclick = () => sendMapSample(false);
byId('send-arrival-sample').onclick = () => sendMapSample(true);
