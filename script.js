const TRO_CHOI = {
  puzzle: { ten: '8 Puzzle', thu_muc: '8_Puzzle', mo_ta: 'Xếp 8 ô số về đúng vị trí, ô trống đi U D L R.' }
};

const NHOM = [
  { id: 'tim-kiem', ten: 'Tìm kiếm', ten_dai: 'Uninformed Search',
    mo_ta: 'Các thuật toán tìm kiếm không có thông tin: đi từ trạng thái đầu đến trạng thái đích.',
    thuat_toan: [
      { id: 'bfs', ten: 'BFS', ten_dai: 'Breadth-First Search', cau_truc: 'Queue',
        mo_ta: 'Duyệt theo chiều rộng, xét hết từng lớp rồi mới xuống lớp sau. Luôn tìm được đường ngắn nhất.',
        games: ['puzzle'] },
      { id: 'dfs', ten: 'DFS', ten_dai: 'Depth-First Search', cau_truc: 'Stack',
        mo_ta: 'Duyệt theo chiều sâu, đi sâu hết một nhánh rồi mới quay lại. Đường tìm được có thể rất dài.',
        games: ['puzzle'] },
      { id: 'ucs', ten: 'UCS', ten_dai: 'Uniform Cost Search', cau_truc: 'Priority Queue',
        mo_ta: 'Luôn lấy node có PATH_COST nhỏ nhất ra xét. Tìm được đường rẻ nhất (8 Puzzle: đi U, D tốn 1; L, R tốn 2).',
        games: ['puzzle'] },
      { id: 'dls', ten: 'DLS', ten_dai: 'Depth-Limited Search', cau_truc: 'Stack + Limit',
        mo_ta: 'DFS có giới hạn độ sâu (limit). Chạm limit thì trả về cutoff. Kết quả: solution, cutoff hoặc failure.',
        games: ['puzzle'] }
    ] }
];

const view = document.getElementById('view');
const crumb = document.getElementById('crumb');

const HINH_NHO = {
  puzzle: '<span class="mini-puzzle"><i>4</i><i>1</i><i class="ok">3</i><i>7</i><i>2</i><i>5</i><i class="blank"></i><i class="ok">8</i><i>6</i></span>'
};

function dong(href, so, ten, ten_dai, mo_ta, nhan, dem) {
  return '<a class="toc-row" href="' + href + '">' +
           '<span class="no">' + so + '</span>' +
           '<span class="info"><b>' + ten + ' <em>' + ten_dai + '</em></b><span>' + mo_ta + '</span></span>' +
           '<span class="tag">' + nhan + '</span>' +
           '<span class="count">' + dem + '</span>' +
           '<span class="go">›</span>' +
         '</a>';
}

function duongDan(n, t) {
  return '#' + n.id + '/' + t.id + (t.games.length === 1 ? '/' + t.games[0] : '');
}
function so(i) { return String(i + 1).padStart(2, '0'); }

function veNhom() {
  crumb.innerHTML = '<span class="now">Mục lục</span>';
  let html = '<section class="intro"><h1>Mục lục thuật toán</h1><p>Chọn một nhóm thuật toán đã học.</p></section><div class="toc">';
  NHOM.forEach((n, i) => {
    html += dong('#' + n.id, so(i), n.ten, n.ten_dai, n.mo_ta, n.thuat_toan.length + ' thuật toán', 'Đã học');
  });
  html += '<div class="toc-row soon"><span class="no">+</span><span class="info"><b>Nhóm tiếp theo</b><span>Sẽ được thêm vào khi học xong.</span></span></div></div>';
  view.innerHTML = html;
}

function veThuatToan(n) {
  crumb.innerHTML = '<a href="#">Mục lục</a><i>/</i><span class="now">' + n.ten + '</span>';
  let html = '<section class="intro"><h1>' + n.ten + ' <em>' + n.ten_dai + '</em></h1><p>' + n.mo_ta + '</p></section><div class="toc">';
  n.thuat_toan.forEach((t, i) => {
    html += dong(duongDan(n, t), so(i), t.ten, t.ten_dai, t.mo_ta, t.cau_truc, t.games.length + ' trò chơi');
  });
  html += '<div class="toc-row soon"><span class="no">+</span><span class="info"><b>Thuật toán tiếp theo</b><span>Sẽ được thêm vào khi học xong.</span></span></div></div>';
  view.innerHTML = html;
}

function veTroChoi(n, t) {
  crumb.innerHTML = '<a href="#">Mục lục</a><i>/</i><a href="#' + n.id + '">' + n.ten + '</a><i>/</i><span class="now">' + t.ten + '</span>';
  let html = '<section class="intro"><h1>' + t.ten + ' <em>' + t.ten_dai + '</em></h1><p>' + t.mo_ta + '</p></section><div class="games">';
  t.games.forEach(g => {
    const game = TRO_CHOI[g];
    html += '<a class="game" href="#' + n.id + '/' + t.id + '/' + g + '">' +
              '<span class="game-art">' + HINH_NHO[g] + '</span>' +
              '<b>' + game.ten + '</b><span>' + game.mo_ta + '</span>' +
              '<span class="open">Chạy với ' + t.ten + ' →</span></a>';
  });
  view.innerHTML = html + '</div>';
}

function veChay(n, t, g) {
  const game = TRO_CHOI[g];
  const buoc_t = t.games.length === 1 ? '' : '<a href="#' + n.id + '/' + t.id + '">' + t.ten + '</a><i>/</i>';
  const ten_game = t.games.length === 1 ? game.ten + ' · ' + t.ten : game.ten;
  crumb.innerHTML = '<a href="#">Mục lục</a><i>/</i><a href="#' + n.id + '">' + n.ten + '</a><i>/</i>' + buoc_t + '<span class="now">' + ten_game + '</span>';
  view.innerHTML = '<iframe class="player" title="' + game.ten + ' - ' + t.ten + '" src="' +
                   game.thu_muc + '/index.html?embed=1&algo=' + t.id + '"></iframe>';
}

function chonTrang() {
  const p = location.hash.replace('#', '').split('/');
  const n = NHOM.find(x => x.id === p[0]);
  const t = n && n.thuat_toan.find(x => x.id === p[1]);
  const g = t && t.games.includes(p[2]) ? p[2] : null;
  document.body.classList.toggle('playing', !!g);
  if (!n) veNhom();
  else if (!t) veThuatToan(n);
  else if (!g && t.games.length === 1) location.replace(duongDan(n, t));
  else if (!g) veTroChoi(n, t);
  else veChay(n, t, g);
  window.scrollTo(0, 0);
}

window.addEventListener('hashchange', chonTrang);
chonTrang();
