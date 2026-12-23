"use strict";

// The boat owns the transmitting timers. Browser polling only reads their status.
function buildFramePanel(schema) {
  const host = byId('wire-fields');
  const tabs = element('nav', '', 'tabs frame-tabs');
  tabs.setAttribute('aria-label', '遥测帧选择');
  const allStop = element('button', '停止全部周期');
  const sendAll = element('button', '各帧发送一次');
  const bar = element('div', '', 'toolbar');
  const actions = element('div', '', 'toolbar-group');
  actions.append(sendAll, allStop);
  bar.append(element('p', '按协议字节顺序填写。发送前可先停止全部周期，逐帧核对上位机。'), actions);
  host.append(bar, tabs);
  const pages = new Map();
  const readyButtons = [sendAll, allStop];
  let busy = false;

  function choose(kind) {
    for (const [key, page] of pages) {
      page.tab.setAttribute('aria-pressed', String(key === kind));
      page.card.hidden = key !== kind;
    }
  }
  function setAvailability(page) {
    const automatic = page.source?.value === 'auto';
    const count = Number(page.editors.get('count')?.input.value);
    const code = Number(page.editors.get('code')?.input.value);
    for (const {spec, input, label} of page.editors.values()) {
      label.hidden = spec.point !== undefined && spec.point > count;
      const emptyParam = page.kind === 146 && spec.key.startsWith('P') && (code === 0 || code >= 96);
      input.disabled = automatic || label.hidden || emptyParam;
    }
  }
  function update(page, state) {
    page.state = state;
    if (!page.rateDirty) page.rate.value = state.interval;
    if (page.source && !page.sourceDirty) page.source.value = state.automatic ? 'auto' : 'manual';
    for (const [key, entry] of page.editors) {
      if (!entry.dirty && entry.input !== document.activeElement) entry.input.value = state.values[key] ?? '';
    }
    setAvailability(page);
    const timing = state.running ? `周期发送中 · ${state.interval} ms` : state.enabled ? `待上位机连接 · ${state.interval} ms` : '周期已停止';
    page.indicator.textContent = `${timing}　|　已发 ${state.sent} 帧　|　最近循环码 ${state.counter ?? '—'}　|　CRC16 ${state.crc ?? '—'}`;
    page.indicator.dataset.running = state.running;
    page.start.textContent = state.running ? '更新周期' : '启动周期';
    page.stop.disabled = busy || !state.enabled;
  }
  function prepare(page, operation) {
    if (!page.state) throw new Error('正在读取艇端字段');
    const packet = {kind: page.kind, operation};
    if (operation === 'stop') return packet;
    if (operation === 'start') {
      if (!page.rate.reportValidity()) throw new Error('请填写有效的毫秒周期');
      packet.interval = page.rate.valueAsNumber;
    }
    packet.automatic = page.source?.value === 'auto';
    packet.values = {};
    if (!packet.automatic) {
      for (const [key, {input, spec, dirty, label}] of page.editors) {
        if (label.hidden) continue;
        if (input.disabled) {
          if (key.startsWith('P')) packet.values[key] = 0;
          continue;
        }
        if (!dirty && !page.sourceDirty) continue;
        if (!input.reportValidity()) throw new Error(`请检查 ${spec.slot} ${spec.label}`);
        packet.values[key] = Number(input.value);
      }
    }
    return packet;
  }
  async function transact(fn) {
    if (busy) return;
    busy = true;
    for (const button of readyButtons) button.disabled = true;
    try { await fn(); } catch (error) { feedback(error.message, true); }
    finally {
      busy = false;
      for (const button of readyButtons) button.disabled = false;
      for (const p of pages.values()) if (p.state) p.stop.disabled = !p.state.enabled;
      await refresh();
    }
  }
  async function transmit(page, packet) {
    const result = await request('frame', packet);
    if (packet.operation !== 'stop') {
      for (const [key, value] of Object.entries(packet.values)) {
        const entry = page.editors.get(key);
        if (entry.input.disabled || Number(entry.input.value) === value) entry.dirty = false;
      }
      if (packet.automatic) for (const entry of page.editors.values()) entry.dirty = false;
      if (page.source && (page.source.value === 'auto') === packet.automatic) page.sourceDirty = false;
      if (page.rate.valueAsNumber === packet.interval) page.rateDirty = false;
    }
    update(page, result);
    const message = {once: `已发送一帧 · 循环码 ${result.counter} · CRC16 ${result.crc}`,
                     start: `发送周期 ${result.interval} ms`, stop: '周期已停止'};
    feedback(`${page.title}　${message[packet.operation]}`);
  }
  for (const frame of schema.frames) {
    const {kind, title} = frame;
    const tab = element('button', title);
    const card = element('section', '', 'card frame-card');
    const header = element('div', '', 'card-head');
    const indicator = element('output', '读取艇端状态…', 'frame-indicator');
    header.append(element('h3', title), indicator);
    const controls = element('div', '', 'toolbar frame-controls');
    const settings = element('div', '', 'toolbar-group');
    const buttons = element('div', '', 'toolbar-group');
    const rateLabel = element('label', '周期（ms）', 'interval');
    const rate = element('input');
    Object.assign(rate, {type: 'number', min: 1, max: 2147483647, step: 1, required: true});
    rateLabel.append(rate);
    const once = element('button', '发送一次', 'accent');
    const start = element('button', '启动周期');
    const stop = element('button', '停止周期');
    const page = {kind, title, tab, card, rate, start, stop, indicator, editors: new Map()};
    if (kind === 146 || kind === 147) {
      const label = element('label', '数据来源', 'interval');
      const source = element('select');
      source.append(option('manual', kind === 146 ? '手动回报' : '手动分包'));
      if (kind === 146 || schema.hasPath) source.append(option('auto', kind === 146 ? '自动回报遥控' : '轮发艇端路径'));
      source.addEventListener('change', () => { page.sourceDirty = true; setAvailability(page); });
      label.append(source); settings.append(label); page.source = source;
    }
    rate.addEventListener('input', () => { page.rateDirty = true; });
    settings.append(rateLabel);
    const example = element('button', '载入本帧演示值');
    example.addEventListener('click', () => {
      if (page.source) { page.source.value = 'manual'; page.sourceDirty = true; }
      for (const entry of page.editors.values()) { entry.input.value = entry.spec.example; entry.dirty = true; }
      setAvailability(page);
      feedback(`${title}演示值已填入，可发送一次或启动周期`);
    });
    buttons.append(example, once, start, stop); controls.append(settings, buttons);
    const fields = element('div', '', 'fields frame-fields');
    for (const spec of frame.fields) {
      const label = element('label', spec.label);
      label.prepend(element('span', spec.slot, 'field-slot'));
      const input = element(spec.codes || spec.choices ? 'select' : 'input');
      input.dataset.field = spec.key;
      if (spec.codes) {
        for (const code of spec.codes) input.append(option(code, code.toString(16).toUpperCase().padStart(2, '0')+'H'));
      } else if (spec.choices) {
        spec.choices.forEach((name, value) => input.append(option(value, `${value} · ${name}`)));
      } else {
        Object.assign(input, {type: 'number', min: spec.min, max: spec.max, step: spec.fraction ? 'any' : 1, required: true});
      }
      const entry = {input, label, spec, dirty: false};
      const edited = () => {
        entry.dirty = true;
        if (spec.key === 'count' || spec.key === 'code') setAvailability(page);
        if (spec.key === 'code') for (const [key, p] of page.editors) {
          if (key.startsWith('P') && p.input.disabled) { p.input.value = '0'; p.dirty = true; }
        }
      };
      input.addEventListener('input', edited);
      input.addEventListener('change', edited);
      label.append(input);
      fields.append(label); page.editors.set(spec.key, entry);
    }
    card.append(header, controls);
    if (kind === 147) card.append(element('p', `分包序号从 ${schema.pathBase} 起算。每个点的北、东、下分量各占两个字节，按当前配置填写十进制整数。`, 'frame-note'));
    card.append(fields); pages.set(kind, page); tabs.append(tab); host.append(card);
    tab.addEventListener('click', () => choose(kind));
    for (const [button, operation] of [[once,'once'], [start,'start'], [stop,'stop']]) {
      readyButtons.push(button);
      button.addEventListener('click', () => transact(() => transmit(page, prepare(page, operation))));
    }
  }
  sendAll.addEventListener('click', () => transact(async () => {
    const packets = [];
    for (const p of pages.values()) {
      try { packets.push([p, prepare(p, 'once')]); }
      catch (error) { choose(p.kind); throw error; }
    }
    let completed = 0;
    for (const [p, packet] of packets) {
      try { await transmit(p, packet); completed++; }
      catch (error) { choose(p.kind); throw new Error(`已发 ${completed} 帧 · ${p.title}　${error.message}`); }
    }
    feedback('四种遥测帧已各发送一次');
  }));
  allStop.addEventListener('click', () => transact(async () => {
    await request('frame', {operation: 'stopAll'});
    feedback('全部周期已停止，可逐帧发送');
  }));
  choose(schema.frames[0].kind);
  return {sync(states) { if (!busy) for (const [kind, page] of pages) update(page, states[kind]); }};
}
