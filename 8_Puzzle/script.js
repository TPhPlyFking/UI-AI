const BAN_DAU = [4, 1, 3, 7, 2, 5, 0, 8, 6];
const DICH = [1, 2, 3, 4, 5, 6, 7, 8, 0];

function khoa(bang) { return bang.join(''); }

function tim_o_trong(bang) {
  for (let i = 0; i < 9; i++) {
    if (bang[i] === 0) return i;
  }
}

function la_dich(bang) {
  if (khoa(bang) === khoa(DICH)) return true;
  else return false;
}

function cac_huong_di(bang) {
  const vi_tri = tim_o_trong(bang);
  const hang = Math.floor(vi_tri / 3);
  const cot = vi_tri % 3;
  const ds = [];
  if (hang > 0) ds.push('U');
  if (hang < 2) ds.push('D');
  if (cot > 0) ds.push('L');
  if (cot < 2) ds.push('R');
  return ds;
}

function di_chuyen(bang, huong) {
  const vi_tri = tim_o_trong(bang);
  let vi_tri_moi;
  if (huong === 'U') vi_tri_moi = vi_tri - 3;
  else if (huong === 'D') vi_tri_moi = vi_tri + 3;
  else if (huong === 'L') vi_tri_moi = vi_tri - 1;
  else vi_tri_moi = vi_tri + 1;
  const ds = bang.slice();
  const so_bi_doi = ds[vi_tri_moi];
  ds[vi_tri_moi] = 0;
  ds[vi_tri] = so_bi_doi;
  return ds;
}

function chi_phi_buoc(huong) {
  if (huong === 'U' || huong === 'D') return 1;
  else return 2;
}

function chi_phi_duong_di(duong_di) {
  let tong = 0;
  for (let i = 0; i < duong_di.length; i++) tong += chi_phi_buoc(duong_di[i]);
  return tong;
}

function trong_frontier(bang, tap_frontier) {
  return tap_frontier.has(khoa(bang));
}

function tao_ket_qua() {
  return { found: false, path: null, steps: [], explored: 0, maxFrontier: 0 };
}

function ghi_buoc(ket_qua, bang, duong_di, ds_huong, con, kich_thuoc_frontier, tim_thay) {
  if (kich_thuoc_frontier > ket_qua.maxFrontier) ket_qua.maxFrontier = kich_thuoc_frontier;
  ket_qua.steps.push({
    bang: bang,
    sau: duong_di.length,
    chi_phi: chi_phi_duong_di(duong_di),
    huong_ds: ds_huong,
    con: con,
    frontier: kich_thuoc_frontier,
    goal: tim_thay
  });
}

function bfs(bang_dau) {
  const ket_qua = tao_ket_qua();

  if (la_dich(bang_dau)) { ket_qua.found = true; ket_qua.path = []; return ket_qua; }

  const frontier = [[bang_dau, '']];
  let dau = 0;
  const tap_frontier = new Set([khoa(bang_dau)]);

  const explored = new Set();

  while (dau < frontier.length) {

    const phan_tu = frontier[dau++];
    const bang = phan_tu[0];
    const duong_di = phan_tu[1];
    tap_frontier.delete(khoa(bang));
    explored.add(khoa(bang));

    const ds_huong = cac_huong_di(bang);
    const con = [];
    let duong_dich = null;

    for (const huong of ds_huong) {
      const bang_con = di_chuyen(bang, huong);

      const moi = !explored.has(khoa(bang_con)) && !trong_frontier(bang_con, tap_frontier);
      con.push({ huong: huong, bang: khoa(bang_con), moi: moi });
      if (moi) {
        const duong_con = duong_di + huong;

        if (la_dich(bang_con)) { duong_dich = duong_con; break; }
        frontier.push([bang_con, duong_con]);
        tap_frontier.add(khoa(bang_con));
      }
    }

    ghi_buoc(ket_qua, bang, duong_di, ds_huong, con, frontier.length - dau, duong_dich !== null);
    if (duong_dich !== null) {
      ket_qua.found = true;
      ket_qua.path = duong_dich.split('');
      ket_qua.explored = explored.size;
      return ket_qua;
    }
  }

  ket_qua.explored = explored.size;
  return ket_qua;
}

function dfs(bang_dau) {
  const ket_qua = tao_ket_qua();
  if (la_dich(bang_dau)) { ket_qua.found = true; ket_qua.path = []; return ket_qua; }

  const frontier = [[bang_dau, '']];
  const tap_frontier = new Set([khoa(bang_dau)]);
  const explored = new Set();

  while (frontier.length > 0) {

    const phan_tu = frontier.pop();
    const bang = phan_tu[0];
    const duong_di = phan_tu[1];
    tap_frontier.delete(khoa(bang));
    explored.add(khoa(bang));

    const ds_huong = cac_huong_di(bang);
    const con = [];
    let duong_dich = null;

    for (const huong of ds_huong.slice().reverse()) {
      const bang_con = di_chuyen(bang, huong);
      const moi = !explored.has(khoa(bang_con)) && !trong_frontier(bang_con, tap_frontier);
      con.unshift({ huong: huong, bang: khoa(bang_con), moi: moi });
      if (moi) {
        const duong_con = duong_di + huong;
        if (la_dich(bang_con)) { duong_dich = duong_con; break; }
        frontier.push([bang_con, duong_con]);
        tap_frontier.add(khoa(bang_con));
      }
    }

    ghi_buoc(ket_qua, bang, duong_di, ds_huong, con, frontier.length, duong_dich !== null);
    if (duong_dich !== null) {
      ket_qua.found = true;
      ket_qua.path = duong_dich.split('');
      ket_qua.explored = explored.size;
      return ket_qua;
    }
  }
  ket_qua.explored = explored.size;
  return ket_qua;
}

function nho_hon(a, b) {
  return a[0] < b[0] || (a[0] === b[0] && a[1] < b[1]);
}
function heap_them(heap, phan_tu) {
  heap.push(phan_tu);
  let i = heap.length - 1;
  while (i > 0) {
    const cha = (i - 1) >> 1;
    if (!nho_hon(heap[i], heap[cha])) break;
    const tam = heap[i]; heap[i] = heap[cha]; heap[cha] = tam;
    i = cha;
  }
}
function heap_lay(heap) {
  const dau = heap[0];
  const cuoi = heap.pop();
  if (heap.length > 0) {
    heap[0] = cuoi;
    let i = 0;
    while (true) {
      const trai = 2 * i + 1, phai = trai + 1;
      let nho = i;
      if (trai < heap.length && nho_hon(heap[trai], heap[nho])) nho = trai;
      if (phai < heap.length && nho_hon(heap[phai], heap[nho])) nho = phai;
      if (nho === i) break;
      const tam = heap[i]; heap[i] = heap[nho]; heap[nho] = tam;
      i = nho;
    }
  }
  return dau;
}

function ucs(bang_dau) {
  const ket_qua = tao_ket_qua();
  const heap = [];
  let so_thu_tu = 0;
  const tap_frontier = new Map();
  const explored = new Set();

  heap_them(heap, [0, so_thu_tu++, bang_dau, '']);
  tap_frontier.set(khoa(bang_dau), 0);

  while (tap_frontier.size > 0) {

    const phan_tu = heap_lay(heap);
    const g = phan_tu[0], bang = phan_tu[2], duong_di = phan_tu[3];
    if (tap_frontier.get(khoa(bang)) !== g) continue;
    tap_frontier.delete(khoa(bang));

    if (la_dich(bang)) {
      ghi_buoc(ket_qua, bang, duong_di, [], [], tap_frontier.size, true);
      ket_qua.found = true;
      ket_qua.path = duong_di.split('');
      ket_qua.explored = explored.size;
      return ket_qua;
    }
    explored.add(khoa(bang));

    const ds_huong = cac_huong_di(bang);
    const con = [];
    for (const huong of ds_huong) {
      const bang_con = di_chuyen(bang, huong);
      const k = khoa(bang_con);
      const g_con = g + chi_phi_buoc(huong);
      const duong_con = duong_di + huong;
      let moi = false, thay = false;
      if (!explored.has(k) && !tap_frontier.has(k)) {

        moi = true;
        heap_them(heap, [g_con, so_thu_tu++, bang_con, duong_con]);
        tap_frontier.set(k, g_con);
      } else if (tap_frontier.has(k) && tap_frontier.get(k) > g_con) {

        thay = true;
        heap_them(heap, [g_con, so_thu_tu++, bang_con, duong_con]);
        tap_frontier.set(k, g_con);
      }
      con.push({ huong: huong, bang: k, moi: moi || thay, g: g_con, thay: thay });
    }
    ghi_buoc(ket_qua, bang, duong_di, ds_huong, con, tap_frontier.size, false);
  }
  ket_qua.explored = explored.size;
  return ket_qua;
}

function dls(bang_dau, limit) {
  const ket_qua = tao_ket_qua();
  let dem_nut = 0;
  let so_lan_goi = 0;

  function ten_nut(so) {
    let ten = String.fromCharCode(65 + so % 26);
    if (so >= 26) ten += Math.floor(so / 26);
    return ten;
  }

  function tao_ten_moi() {
    dem_nut++;
    return ten_nut(dem_nut);
  }

  function ghi_dong(ten, bang, duong_di, huong, ten_moi, bang_moi, ket) {
    const dang_mo = duong_di.length + 1;
    if (dang_mo > ket_qua.maxFrontier) ket_qua.maxFrontier = dang_mo;
    const con = [];
    if (huong !== '') con.push({ huong: huong, bang: khoa(bang_moi), moi: true, g: chi_phi_duong_di(duong_di.concat([huong])) });
    ket_qua.steps.push({
      bang: bang,
      sau: duong_di.length,
      chi_phi: chi_phi_duong_di(duong_di),
      huong_ds: cac_huong_di(bang),
      con: con,
      frontier: dang_mo,
      goal: ket === 'Success',
      ten: ten,
      huong: huong,
      ten_moi: ten_moi,
      bang_moi: bang_moi,
      ket: ket
    });
  }

  function recursive_dls(bang, ten, duong_di, limit) {
    so_lan_goi++;
    if (la_dich(bang)) {
      ghi_dong(ten, bang, duong_di, '', '', null, 'Success');
      return duong_di;
    }
    const ds = cac_huong_di(bang);
    if (limit === 0) {
      ghi_dong(ten, bang, duong_di, ds[0], tao_ten_moi(), di_chuyen(bang, ds[0]), 'Cutoff');
      return 'cutoff';
    }
    let cutoff_occurred = false;
    for (const huong of ds) {
      const bang_con = di_chuyen(bang, huong);
      const ten_con = tao_ten_moi();
      ghi_dong(ten, bang, duong_di, huong, ten_con, bang_con, 'Gọi đệ quy');
      const result = recursive_dls(bang_con, ten_con, duong_di.concat([huong]), limit - 1);
      if (result === 'cutoff') {
        cutoff_occurred = true;
      } else if (result !== 'failure') {
        return result;
      }
    }
    if (cutoff_occurred) return 'cutoff';
    return 'failure';
  }

  const result = recursive_dls(bang_dau, 'A', [], limit);
  ket_qua.explored = so_lan_goi;
  if (Array.isArray(result)) {
    ket_qua.found = true;
    ket_qua.path = result;
    ket_qua.trang_thai = 'solution';
  } else {
    ket_qua.trang_thai = result;
  }
  return ket_qua;
}

function giai_puzzle(ten_thuat_toan, bang_dau, limit) {
  if (ten_thuat_toan === 'DLS') return dls(bang_dau, limit);
  if (ten_thuat_toan === 'BFS') return bfs(bang_dau);
  if (ten_thuat_toan === 'UCS') return ucs(bang_dau);
  return dfs(bang_dau);
}

function giai_duoc(bang) {
  let nghich_the = 0;
  for (let i = 0; i < 9; i++)
    for (let j = i + 1; j < 9; j++)
      if (bang[i] !== 0 && bang[j] !== 0 && bang[i] > bang[j]) nghich_the++;
  return nghich_the % 2 === 0;
}

const BAN_MOI_NHIP = [1, 1, 3, 10, 30, 80, 200, 500, 1200, 3000, 8000];

function taoBangNgauNhien() {
  while (true) {
    const bang = [0, 1, 2, 3, 4, 5, 6, 7, 8];
    for (let i = 8; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [bang[i], bang[j]] = [bang[j], bang[i]];
    }
    if (giai_duoc(bang) && !la_dich(bang)) return bang;
  }
}

function docBang(chuoi) {
  const s = String(chuoi).replace(/[\s,]/g, '');
  if (!/^[0-8]{9}$/.test(s)) return null;
  const bang = s.split('').map(Number);
  if (new Set(bang).size !== 9) return null;
  return bang;
}

class PuzzleSimulation {
  constructor(onChange) {
    this.onChange = onChange || function () {};
    this.algorithm = 'BFS';
    this.delay = 400;
    this.perTick = 1;
    this.limit = 2;
    this.timer = null;
    this.setStart(BAN_DAU);
  }

  setStart(bang) {
    this.startBoard = bang.slice();
    this.reset();
  }

  reset() {
    clearTimeout(this.timer);
    this.board = this.startBoard.slice();
    this.status = 'Ready';
    this.started = false;
    this.planned = false;
    this.actions = [];
    this.result = null;
    this.current = null;
    this.currentStep = null;
    this.phase = 'start';
    this.currentDepth = 0;
    this.currentCost = 0;
    this.solutionCost = null;
    this.moveCost = 0;
    this.explored = 0;
    this.frontier = 0;
    this.maxFrontier = 0;
    this.solutionLength = null;
    this.moves = 0;
    this.lastMove = '—';
    this.tick = 0;
    this.logs = [];
    this.addLog('S = ' + khoa(this.startBoard) + ' | Đích = 123456780');
    this.onChange();
  }

  setAlgorithm(name) {
    if (this.status === 'Ready') { this.algorithm = name; this.onChange(); }
  }
  setDelay(ms) { this.delay = ms; }
  setLimit(n) { if (this.status === 'Ready') { this.limit = n; this.onChange(); } }
  setPerTick(n) { this.perTick = n; }

  addLog(text) {
    const m = String(Math.floor(this.tick / 60)).padStart(2, '0');
    const s = String(this.tick % 60).padStart(2, '0');
    this.logs.push('[' + m + ':' + s + '] ' + text);
  }

  start() {
    if (this.status !== 'Ready') return;
    this.begin();
    this.status = 'Running';
    this.onChange();
    this.run();
  }
  pause() {
    if (this.status !== 'Running') return;
    clearTimeout(this.timer);
    this.status = 'Paused';
    this.onChange();
  }
  resume() {
    if (this.status !== 'Paused') return;
    this.status = 'Running';
    this.onChange();
    this.run();
  }
  step() {
    if (this.status === 'Running' || this.status === 'Completed') return;
    this.begin();
    this.status = 'Paused';
    this.executeNextAction(true);
    this.onChange();
  }
  begin() {
    if (this.started) return;
    this.started = true;
    this.addLog('Thuật toán: ' + this.algorithm);
  }
  run() {
    clearTimeout(this.timer);
    this.timer = setTimeout(() => {
      if (this.status !== 'Running') return;

      const kieu = this.actions.length ? this.actions[0].type : 'explore';
      const tong = this.result ? (kieu === 'explore' ? this.result.steps.length : this.result.path.length) : 1;
      const k = Math.min(this.perTick, Math.max(1, Math.ceil(tong / 25)));
      for (let i = 0; i < k && this.status === 'Running'; i++)
        this.executeNextAction(i === k - 1);
      this.onChange();
      if (this.status === 'Running') this.run();
    }, this.delay);
  }
  finish(message) {
    clearTimeout(this.timer);
    this.status = 'Completed';
    this.actions = [];
    this.addLog(message);
  }

  plan() {
    this.planned = true;
    const t0 = (typeof performance !== 'undefined' ? performance : Date).now();
    this.result = giai_puzzle(this.algorithm, this.startBoard, this.limit);
    const ms = Math.round((typeof performance !== 'undefined' ? performance : Date).now() - t0);
    const r = this.result;

    if (!r.found && this.algorithm !== 'DLS') {
      this.finish('Không có lời giải | đã duyệt ' + r.explored + ' bảng');
      return;
    }
    if (r.found) {
      this.solutionLength = r.path.length;
      this.solutionCost = chi_phi_duong_di(r.path);
      this.addLog('Xét ' + r.steps.length + ' bảng | lời giải ' + r.path.length + ' bước | PATH_COST ' + this.solutionCost + ' | ' + ms + ' ms');
    } else {
      this.addLog('DLS limit = ' + this.limit + ': ' + r.steps.length + ' dòng | kết quả ' + r.trang_thai);
    }

    const n = r.steps.length;
    for (let i = 0; i < n; i++)
      this.actions.push({ type: 'explore', from: i, to: i + 1 });

    const len = r.path.length;
    for (let i = 0; i < len; i++)
      this.actions.push({ type: 'move', from: i, to: i + 1 });
  }

  executeNextAction(ghi_log) {
    if (this.status === 'Completed') return;
    if (ghi_log) this.tick++;

    if (!this.planned) {
      this.plan();
      if (this.status === 'Completed') return;
      if (this.actions.length === 0) {
        this.finish('S đã là đích | 0 bước');
        return;
      }
    }

    const a = this.actions.shift();
    const steps = this.result.steps;

    if (a.type === 'explore') {
      for (let i = a.from; i < a.to; i++)
        if (steps[i].frontier > this.maxFrontier) this.maxFrontier = steps[i].frontier;
      const last = steps[a.to - 1];
      this.current = last.bang;
      this.currentStep = last;
      this.phase = 'search';
      this.currentDepth = last.sau;
      this.currentCost = last.chi_phi;
      this.explored = a.to;
      this.frontier = last.frontier;
      if (last.ket) {
        this.addLog('Dòng ' + a.to + '/' + steps.length + ' | ' + last.ten + ' = ' + khoa(last.bang) + ' | sâu ' + last.sau + ' | ' + (last.huong || '-') + ' | ' + (last.ten_moi ? last.ten_moi + ' = ' + khoa(last.bang_moi) : '-') + ' | ' + last.ket);
      } else if (ghi_log || last.goal)
        this.addLog('Xét thứ ' + a.to + '/' + steps.length + ' | ' + khoa(last.bang) + ' | sâu ' + last.sau + ' | cost ' + last.chi_phi + ' | chờ ' + last.frontier + (last.goal ? ' | ĐÍCH' : ''));
      if (this.actions.length === 0) {
        if (this.result.found) this.finish('Xong: ' + khoa(this.board) + ' | 0 bước | xét ' + this.explored + ' bảng');
        else if (this.result.trang_thai === 'cutoff') this.finish('Kết quả: cutoff | bị cắt do limit = ' + this.limit + ', chưa kết luận được, thử tăng limit');
        else this.finish('Kết quả: failure | không có lời giải');
      }
    } else {
      const path = this.result.path;
      this.phase = 'move';
      for (let i = a.from; i < a.to; i++) {
        this.board = di_chuyen(this.board, path[i]);
        this.moves++;
        this.moveCost += chi_phi_buoc(path[i]);
      }
      this.lastMove = path[a.to - 1];
      if (ghi_log) this.addLog('Đi ' + this.lastMove + ' → ' + khoa(this.board) + ' (' + a.to + '/' + path.length + ')');
      if (this.moves === path.length) {
        this.finish('Xong: ' + khoa(this.board) + ' | ' + path.length + ' bước | PATH_COST ' + this.solutionCost + ' | xét ' + this.explored + ' bảng');
      }
    }
  }

  nextActionText() {
    if (!this.planned) return 'chạy ' + this.algorithm;
    const a = this.actions[0];
    if (!a) return '—';
    return a.type === 'explore' ? 'xét bảng thứ ' + (a.from + 1) : 'đi bước ' + (a.from + 1);
  }
}

const sim = new PuzzleSimulation();

const $ = (id) => document.getElementById(id);
const tileEls = {};
const miniEls = [];
const TEN_HUONG = { U: 'Up', D: 'Down', L: 'Left', R: 'Right' };

const TILE = 118;
const GAP = 6;

function buildBoard() {
  const board = $('board');
  for (let n = 1; n <= 8; n++) {
    const el = document.createElement('div');
    el.className = 'tile';
    el.textContent = n;
    board.appendChild(el);
    tileEls[n] = el;
  }
  const mini = $('mini');
  for (let i = 0; i < 9; i++) {
    const el = document.createElement('div');
    el.className = 'mcell';
    mini.appendChild(el);
    miniEls.push(el);
  }
}

function renderBoard() {
  for (let i = 0; i < 9; i++) {
    const n = sim.board[i];
    if (n === 0) continue;
    const el = tileEls[n];
    const r = Math.floor(i / 3), c = i % 3;
    el.style.transform = 'translate(calc(' + c + ' * (100% + ' + GAP + 'px)), calc(' + r + ' * (100% + ' + GAP + 'px)))';
    el.className = 'tile' + (DICH[i] === n ? ' ok' : '');
  }
}

function renderMini() {
  for (let i = 0; i < 9; i++) {
    const n = sim.current ? sim.current[i] : '';
    miniEls[i].textContent = (n === 0 || n === '') ? '' : n;
    miniEls[i].className = 'mcell' + (n === 0 ? ' blank' : '');
  }
}

function renderInfo() {
  $('infoNext').textContent = sim.status === 'Completed' ? '—' : sim.nextActionText();
  $('infoDepth').textContent = sim.currentDepth;
  $('infoCost').textContent = sim.currentCost;
  $('infoFrontierLabel').textContent = sim.algorithm === 'BFS' ? 'Queue đang chờ' : (sim.algorithm === 'UCS' ? 'Priority queue đang chờ' : (sim.algorithm === 'DLS' ? 'Lần gọi đang mở' : 'Stack đang chờ'));
  $('infoFrontier').textContent = sim.frontier;
  $('infoMove').textContent = sim.lastMove;
}

function renderStats() {
  $('statExplored').textContent = sim.explored;
  $('statMaxFrontier').textContent = sim.maxFrontier;
  $('statLength').textContent = sim.solutionLength === null ? '—' : sim.solutionLength;
  $('statCost').textContent = sim.solutionCost === null ? '—' : sim.solutionCost;
  $('statMoves').textContent = sim.moves;
  $('statMoveCost').textContent = sim.moveCost;
  $('statFrontier').textContent = sim.frontier;
  const st = $('statStatus');
  st.textContent = sim.status;
  st.className = 'status-' + sim.status;
}

function renderLogs() {
  const box = $('logBox');
  box.textContent = sim.logs.join('\n');
  box.scrollTop = box.scrollHeight;
}

function renderButtons() {
  const s = sim.status;
  $('btnStart').disabled = (s !== 'Ready');
  $('btnPause').disabled = (s !== 'Running');
  $('btnResume').disabled = (s !== 'Paused');
  $('btnStep').disabled = (s === 'Running' || s === 'Completed');
  document.querySelectorAll('input[name="algo"]').forEach(rb => {
    rb.disabled = (s !== 'Ready');
    rb.checked = (rb.value === sim.algorithm);
  });
  $('btnApply').disabled = (s !== 'Ready' && s !== 'Completed') && false;
}

function renderFormal() {
  const st = sim.currentStep;
  let a, t, g, c;
  $('fS').textContent = khoa(sim.startBoard);

  if (sim.phase === 'search' && st) {

    a = st.huong_ds.join(', ');
    t = st.con.map(x => x.huong + ' → ' + x.bang + (x.g === undefined ? (x.moi ? '' : ' (đã có)') : ' (g=' + x.g + (x.thay ? ', thay' : (x.moi ? '' : ', đã có')) + ')')).join('\n');
    if (st.con.length === 0) t = '—';
    g = st.goal ? 'True' : 'False';
    c = st.chi_phi;
  } else if (sim.phase === 'move') {

    a = cac_huong_di(sim.board).join(', ');
    t = sim.lastMove + ' → ' + khoa(sim.board);
    g = la_dich(sim.board) ? 'True' : 'False';
    c = sim.moveCost + '/' + sim.solutionCost;
  } else {

    a = cac_huong_di(sim.startBoard).join(', ');
    t = cac_huong_di(sim.startBoard).map(h => h + ' → ' + khoa(di_chuyen(sim.startBoard, h))).join('\n');
    g = la_dich(sim.startBoard) ? 'True' : 'False';
    c = 0;
  }
  $('fA').textContent = a;
  $('fT').textContent = t;
  $('fG').textContent = g;
  $('fC').textContent = c;
}

function renderMoves() {
  const path = sim.result && sim.result.found ? sim.result.path : null;
  if (!path) {
    $('mDone').textContent = '';
    $('mTodo').textContent = '—';
    $('movesCount').textContent = '';
    return;
  }
  const done = path.slice(0, sim.moves).join(' ');
  const todo = path.slice(sim.moves).join(' ');
  $('mDone').textContent = done + (done && todo ? ' ' : '');
  $('mTodo').textContent = todo || (path.length === 0 ? '(không cần đi)' : '');
  $('movesCount').textContent = sim.moves + '/' + path.length;
}

function renderBar() {
  let ok = 0;
  for (let i = 0; i < 9; i++) if (sim.board[i] !== 0 && sim.board[i] === DICH[i]) ok++;
  $('bar').style.width = (ok / 8 * 100) + '%';
}

function renderDone() {
  const done = sim.status === 'Completed' && sim.result && sim.result.found;
  $('done').classList.toggle('show', !!done);
  if (done) $('doneText').textContent = sim.solutionLength + ' bước · cost ' + sim.solutionCost + ' · xét ' + sim.explored + ' bảng';
  document.body.dataset.state = sim.status;
}

function renderBangDls() {
  const la_dls = sim.algorithm === 'DLS';
  $('cardDls').style.display = la_dls ? '' : 'none';
  $('limitRow').style.display = la_dls ? '' : 'none';
  $('limitInput').disabled = sim.status !== 'Ready';
  if (!la_dls) return;
  const steps = sim.result ? sim.result.steps : [];
  const so_dong = Math.min(sim.explored, steps.length);
  let html = '<thead><tr><th>STT</th><th>State</th><th>Depth</th><th>Action</th><th>Next state</th><th>Result</th></tr></thead><tbody>';
  for (let i = 0; i < so_dong; i++) {
    const d = steps[i];
    html += '<tr class="' + (i === so_dong - 1 ? 'last' : '') + '"><td>' + (i + 1) + '</td><td>' + d.ten + ' = ' + khoa(d.bang) + '</td><td>' + d.sau + '</td><td>' + (d.huong ? TEN_HUONG[d.huong] : '') + '</td><td>' + (d.ten_moi ? d.ten_moi + ' = ' + khoa(d.bang_moi) : '') + '</td><td class="kq-' + d.ket.charAt(0) + '">' + d.ket + '</td></tr>';
  }
  if (so_dong === 0) html += '<tr><td colspan="6" class="trong">Bấm Start hoặc Step để bắt đầu</td></tr>';
  $('bangDls').innerHTML = html + '</tbody>';
  const box = $('bangDlsBox');
  box.scrollTop = box.scrollHeight;
}

function render() {
  renderBangDls();
  renderBar();
  renderDone();
  renderFormal();
  renderMoves();
  renderBoard();
  renderMini();
  renderInfo();
  renderStats();
  renderLogs();
  renderButtons();
}

function sliderToDelay(v) { return 1050 - v * 100; }

function applyStart(bang, message) {
  $('startInput').value = khoa(bang);
  $('startMsg').textContent = message || '';
  sim.setStart(bang);
}

function bindEvents() {
  document.querySelectorAll('input[name="algo"]').forEach(rb => {
    rb.addEventListener('change', () => sim.setAlgorithm(rb.value));
  });
  $('btnStart').addEventListener('click', () => sim.start());
  $('btnPause').addEventListener('click', () => sim.pause());
  $('btnResume').addEventListener('click', () => sim.resume());
  $('btnStep').addEventListener('click', () => sim.step());
  $('btnReset').addEventListener('click', () => sim.reset());
  $('btnRandom').addEventListener('click', () => applyStart(taoBangNgauNhien(), 'Đã tạo bảng ngẫu nhiên (giải được).'));
  $('btnApply').addEventListener('click', () => {
    const bang = docBang($('startInput').value);
    if (!bang) { $('startMsg').textContent = 'Cần đúng 9 chữ số khác nhau từ 0 đến 8.'; return; }
    if (!giai_duoc(bang)) { $('startMsg').textContent = 'Bảng này không có lời giải (số nghịch thế lẻ).'; return; }
    applyStart(bang, 'Đã áp dụng bảng mới.');
  });
  $('limitInput').addEventListener('change', () => {
    const n = Number($('limitInput').value);
    if ($('limitInput').value === '' || n < 0) { $('limitInput').value = sim.limit; return; }
    sim.setLimit(n);
  });
  $('speed').addEventListener('input', (e) => {
    sim.setDelay(sliderToDelay(Number(e.target.value)));
    sim.setPerTick(BAN_MOI_NHIP[Number(e.target.value)]);
    $('speedLabel').textContent = e.target.value + '/10';
  });
}

buildBoard();
bindEvents();
sim.onChange = render;
sim.setDelay(sliderToDelay(Number($('speed').value)));
sim.setPerTick(BAN_MOI_NHIP[Number($('speed').value)]);

const thamSo = new URLSearchParams(location.search);
if (thamSo.get('embed')) document.body.classList.add('embed');
if (thamSo.get('algo')) sim.setAlgorithm(thamSo.get('algo').toUpperCase());
if (thamSo.get('algo') === 'dls') applyStart([1, 2, 3, 4, 0, 6, 7, 5, 8], 'DLS mở với bảng mẫu giống bài của cô, limit = 2.');
$('limitInput').value = sim.limit;
render();
