(function (root) {
  'use strict';
  const OStat = root.OStat = root.OStat || {};
  // The cards and tables on the home page say what failed, but a visitor who arrives on a tool or a guide never sees
  // them, so every failed dataset is also named once in a notice above the page (see index.html #data-problem).
  const failedData = [];
  function noteFailure(name) { if (failedData.indexOf(name) < 0) { failedData.push(name); } }
  const GENERIC_ERROR = 'אירעה שגיאה בעיבוד הנתונים. אפשר לרענן את הדף ולנסות שוב.';
  function userMessage(error) {
    const text = error && typeof error.message === 'string' ? error.message.trim() : '';
    return /[֐-׿]/.test(text) ? text : GENERIC_ERROR;
  }
  function showDataProblems() {
    const wrap = document.getElementById('data-problem-wrap'); const box = document.getElementById('data-problem');
    if (!wrap || !box || !failedData.length) { return; }
    const lead = document.createElement('p');
    lead.textContent = 'חלק מהנתונים לא נטענו, ולכן ייתכן שחלק מהכלים לא יפעלו. אפשר לרענן את הדף ולנסות שוב.';
    const label = document.createElement('p');
    label.textContent = 'נתונים שלא נטענו:';
    const list = document.createElement('ul');
    failedData.forEach(function (name) { const item = document.createElement('li'); item.textContent = name; list.appendChild(item); });
    // The alert is shown empty first and filled on the next tick: a screen reader announces a change inside a
    // region it already knows, which is less reliable when the region appears together with its text.
    box.textContent = '';
    wrap.hidden = false;
    root.setTimeout(function () { box.appendChild(lead); box.appendChild(label); box.appendChild(list); }, 50);
  }
  function failCard(sectionId, errorId, message, valueIds) {
    valueIds.forEach(function (id) { document.getElementById(id).textContent = '—'; });
    document.getElementById(errorId).textContent = message;
    OStat.data.setState(document.getElementById(sectionId), 'error', message);
  }
  function failCpi(message) {
    noteFailure('מדד המחירים לצרכן');
    failCard('cpi-kpi', 'kpi-cpi-error', message, ['kpi-cpi-yoy', 'kpi-cpi-mom']);
    OStat.data.setState(document.getElementById('chart-section'), 'error', message);
    OStat.data.setState(document.getElementById('calculator-section'), 'error', message);
  }
  function shortMonthHe(key) { const p = key.split('-'); return p[1] + '/' + p[0].slice(2); }
  function alignKpiFootnotes() {
    const notes = document.querySelectorAll('.kpi-card .kpi-footnote');
    if (!notes.length) { return; }
    notes.forEach(function (el) { el.style.minHeight = ''; });
    let max = 0;
    notes.forEach(function (el) { max = Math.max(max, el.getBoundingClientRect().height); });
    notes.forEach(function (el) { el.style.minHeight = max + 'px'; });
  }
  function showCpi(doc, constructionDoc) {
    const map = OStat.core.buildIndexMap(doc.observations); const latest = OStat.core.latestObservation(doc, map);
    if (!latest) { throw new Error('המדד העדכני חסר'); }
    const yoy = OStat.core.yearOverYear(map, doc.last_month); const mom = OStat.core.monthOverMonth(map, doc.last_month);
    if (!yoy.ok || !mom.ok) { throw new Error('לא ניתן לחשב את השינוי במדד'); }
    document.getElementById('kpi-cpi-yoy').textContent = OStat.core.formatPercent(yoy.percent);
    document.getElementById('kpi-cpi-yoy-range').textContent = shortMonthHe(OStat.core.shiftMonth(doc.last_month, -12)) + '–' + shortMonthHe(doc.last_month);
    document.getElementById('kpi-cpi-mom').textContent = OStat.core.formatPercent(mom.percent);
    document.getElementById('kpi-cpi-mom-month').textContent = OStat.core.formatMonthHe(doc.last_month);
    document.getElementById('kpi-cpi-next').textContent = OStat.core.formatIsoDateHe(OStat.core.nextCpiPublicationDate(doc.last_month));
    OStat.data.setState(document.getElementById('cpi-kpi'), 'ready');
    OStat.data.setState(document.getElementById('calculator-section'), 'ready');
    OStat.calculator.init(doc, map);
    if (OStat.tools) { OStat.tools.init(doc, map, constructionDoc || null); }
    if (typeof root.Chart === 'function') { OStat.chart.init(doc.observations, constructionDoc ? constructionDoc.observations : null); OStat.data.setState(document.getElementById('chart-section'), 'ready'); }
    else { OStat.chart.showUnavailable(); }
  }
  function showBoi(doc) {
    if (typeof doc.current_rate !== 'number' || !isFinite(doc.current_rate)) { throw new Error('הריבית הנוכחית חסרה'); }
    document.getElementById('kpi-boi-rate').textContent = OStat.core.formatPercent(doc.current_rate);
    document.getElementById('kpi-boi-prime').textContent = OStat.core.formatPercent(OStat.core.primeRate(doc.current_rate));
    OStat.data.setState(document.getElementById('boi-kpi'), 'ready');
    if (OStat.tools) { OStat.tools.initBoi(doc); }
  }
  function failBoi(message) {
    noteFailure('ריבית בנק ישראל');
    failCard('boi-kpi', 'kpi-boi-error', message, ['kpi-boi-rate', 'kpi-boi-prime']);
  }
  function showNext(doc) {
    if (!doc.next_decision_date) { throw new Error('מועד ההחלטה הבאה אינו זמין'); }
    document.getElementById('kpi-next-decision').textContent = OStat.core.formatIsoDateHe(doc.next_decision_date);
  }
  function showNextUnavailable() { document.getElementById('kpi-next-decision').textContent = 'אינה ידועה'; }
  function showFx(doc) {
    const rates = new Map((doc.rates || []).map(function (row) { return [row.code, row]; }));
    const usd = rates.get('USD'); const eur = rates.get('EUR');
    if (!usd || !eur) { throw new Error('שערי החליפין אינם זמינים'); }
    document.getElementById('kpi-fx-usd').textContent = OStat.core.formatRate(usd.latest.rate);
    document.getElementById('kpi-fx-eur').textContent = OStat.core.formatRate(eur.latest.rate);
    document.getElementById('kpi-fx-date').textContent = OStat.core.formatIsoDateHe(usd.latest.date);
    OStat.data.setState(document.getElementById('fx-kpi'), 'ready');
    OStat.fxtable.init(doc);
    OStat.calculator.initFx(doc);
    if (OStat.tools) { OStat.tools.initFx(doc); }
  }
  function failFx(message) {
    noteFailure('שערי חליפין');
    failCard('fx-kpi', 'kpi-fx-error', message, ['kpi-fx-usd', 'kpi-fx-eur']);
    OStat.data.setState(document.getElementById('fx-table-section'), 'error', message);
  }
  function showVersion() {
    OStat.data.loadVersion().then(function (version) {
      if (!/^\d+\.\d+\.\d+$/.test(version)) { return; }
      document.getElementById('app-version').textContent = version;
      document.getElementById('app-version-line').hidden = false;
    }).catch(function () {});
  }
  function init() {
    showVersion();
    OStat.collapse.attach('fx-table-section', {collapsed: false});
    OStat.collapse.attach('chart-section', {collapsed: true, onOpen: function () { OStat.chart.activate(); }});
    OStat.data.loadAll().then(function (results) {
      const cpi = results[0], boi = results[1], next = results[2], fx = results[3], construction = results[4];
      const constructionDoc = construction && construction.status === 'fulfilled' ? construction.value : null;
      if (cpi.status === 'fulfilled') { try { showCpi(cpi.value, constructionDoc); } catch (error) { failCpi(userMessage(error)); } } else { failCpi(userMessage(cpi.reason)); }
      if (boi.status === 'fulfilled') { try { showBoi(boi.value); } catch (error) { failBoi(userMessage(error)); } }
      else { failBoi(userMessage(boi.reason)); }
      if (next.status === 'fulfilled') { try { showNext(next.value); } catch (error) { showNextUnavailable(); } } else { showNextUnavailable(); }
      if (fx.status === 'fulfilled') { try { showFx(fx.value); } catch (error) { failFx(userMessage(error)); } } else { failFx(userMessage(fx.reason)); }
      // without it the construction series is left out of the chart and its options in the tools are disabled
      if (!constructionDoc) { noteFailure('מדד תשומות הבנייה למגורים'); }
      showDataProblems();
      alignKpiFootnotes();
      root.dispatchEvent(new CustomEvent('ostat:app-ready'));
    });
  }
  document.addEventListener('DOMContentLoaded', init);
  if (OStat.i18n) { OStat.i18n.onChange(alignKpiFootnotes); }
  let kpiResizeTimer = null;
  root.addEventListener('resize', function () {
    clearTimeout(kpiResizeTimer);
    kpiResizeTimer = setTimeout(alignKpiFootnotes, 150);
  });
  OStat.app = {init: init, userMessage: userMessage};
})(window);
