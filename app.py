from flask import Flask, request, redirect, session
from werkzeug.security import check_password_hash, generate_password_hash
from markupsafe import escape
from datetime import date
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")
DB_PATH = os.environ.get("DB_PATH", "tuition.db")


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        present INTEGER NOT NULL,
        UNIQUE (student_id, date)
    );
    CREATE TABLE IF NOT EXISTS fees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        month TEXT NOT NULL,
        amount INTEGER NOT NULL,
        paid INTEGER NOT NULL DEFAULT 0,
        UNIQUE (student_id, month)
    );
    """)
    # Admin user environment variables mathi banse (password code ma nathi)
    admin_user = os.environ.get("ADMIN_USER")
    admin_pass = os.environ.get("ADMIN_PASSWORD")
    if admin_user and admin_pass:
        cur.execute("SELECT 1 FROM users WHERE username = ?", (admin_user,))
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (admin_user, generate_password_hash(admin_pass)),
            )
    conn.commit()
    conn.close()


init_db()


def logged_in():
    return "user" in session


STYLE = """
<style>
  :root {
    --bg: #0a1028;
    --glass: rgba(255,255,255,0.07);
    --border: rgba(255,255,255,0.16);
    --text: #eef1ff;
    --muted: #9aa6d1;
    --primary: #7c5cff;
    --cyan: #22d3ee;
    --green: #10e5a0;
    --red: #ff5d7a;
    --amber: #ffc857;
    --chalk: 'Segoe Print', 'Bradley Hand', 'Comic Sans MS', cursive;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; color: var(--text);
    font-family: 'Segoe UI', system-ui, -apple-system, Arial, sans-serif;
    background:
      radial-gradient(900px 500px at 15% -10%, rgba(124,92,255,.35), transparent 60%),
      radial-gradient(800px 500px at 100% 10%, rgba(255,200,87,.16), transparent 60%),
      var(--bg);
    background-attachment: fixed;
    overflow-x: hidden;
  }

  /* moving grid floor */
  .floor {
    position: fixed; left: -50%; right: -50%; bottom: -10vh; height: 70vh; z-index: 0;
    background-image:
      linear-gradient(rgba(124,92,255,.4) 1px, transparent 1px),
      linear-gradient(90deg, rgba(34,211,238,.3) 1px, transparent 1px);
    background-size: 60px 60px;
    transform: perspective(500px) rotateX(68deg);
    animation: floorMove 6s linear infinite;
    mask-image: linear-gradient(to top, #000 10%, transparent 85%);
    -webkit-mask-image: linear-gradient(to top, #000 10%, transparent 85%);
    pointer-events: none;
  }
  @keyframes floorMove { to { background-position: 0 60px, 60px 0; } }

  .orb { position: fixed; border-radius: 50%; filter: blur(70px); opacity: .45; z-index: 0; pointer-events: none; }
  .orb.o1 { width: 320px; height: 320px; background: #7c5cff; top: 8%; left: -80px; animation: float1 14s ease-in-out infinite; }
  .orb.o2 { width: 260px; height: 260px; background: #ffc857; top: 50%; right: -90px; opacity: .25; animation: float2 17s ease-in-out infinite; }
  @keyframes float1 { 0%,100% { transform: translate(0,0) } 50% { transform: translate(60px,-50px) } }
  @keyframes float2 { 0%,100% { transform: translate(0,0) } 50% { transform: translate(-60px,60px) } }

  /* floating school symbols */
  .sym {
    position: fixed; bottom: -60px; z-index: 1; pointer-events: none;
    font-family: var(--chalk); font-size: 2rem; color: rgba(255,255,255,.22);
    text-shadow: 0 0 14px rgba(124,92,255,.6);
    animation: drift linear infinite;
  }
  @keyframes drift {
    from { transform: translateY(0) rotate(-10deg); opacity: 0; }
    10%  { opacity: 1; }
    90%  { opacity: 1; }
    to   { transform: translateY(-115vh) rotate(14deg); opacity: 0; }
  }

  .wrap { position: relative; z-index: 2; max-width: 820px; margin: 0 auto; padding: 30px 16px 90px; }

  /* header with 3D alphabet block */
  .brand { display: flex; align-items: center; justify-content: center; gap: 26px; margin: 6px 0 4px; perspective: 600px; }
  .cube { position: relative; width: 46px; height: 46px; transform-style: preserve-3d; animation: spin 10s linear infinite; }
  .cube i {
    position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
    font-style: normal; font-weight: 900; font-size: 1.5rem; color: #fff; font-family: var(--chalk);
    border: 2px solid rgba(255,255,255,.55);
    box-shadow: 0 0 14px rgba(255,255,255,.25) inset;
  }
  .cube i:nth-child(1) { transform: translateZ(23px); background: rgba(255,93,122,.75); }
  .cube i:nth-child(2) { transform: rotateY(180deg) translateZ(23px); background: rgba(255,200,87,.75); }
  .cube i:nth-child(3) { transform: rotateY(90deg) translateZ(23px); background: rgba(34,211,238,.75); }
  .cube i:nth-child(4) { transform: rotateY(-90deg) translateZ(23px); background: rgba(16,229,160,.75); }
  .cube i:nth-child(5) { transform: rotateX(90deg) translateZ(23px); background: rgba(124,92,255,.75); }
  .cube i:nth-child(6) { transform: rotateX(-90deg) translateZ(23px); background: rgba(255,140,66,.75); }
  @keyframes spin { from { transform: rotateX(-25deg) rotateY(0deg); } to { transform: rotateX(-25deg) rotateY(360deg); } }
  .title {
    font-family: var(--chalk); font-size: 2.2rem; font-weight: 800; margin: 0;
    background: linear-gradient(90deg, #fff, #ffe49a 50%, #9be7ff);
    -webkit-background-clip: text; background-clip: text; color: transparent;
    filter: drop-shadow(0 6px 18px rgba(124,92,255,.55));
  }
  .subtitle { text-align: center; color: var(--muted); letter-spacing: 3px; font-size: .78rem;
              text-transform: uppercase; margin: 6px 0 26px; }

  /* nav */
  nav { display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; margin-bottom: 30px; }
  nav a {
    color: var(--text); text-decoration: none; font-weight: 600; font-size: .92rem;
    padding: 10px 18px; border-radius: 999px;
    background: var(--glass); border: 1px solid var(--border);
    backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
    transition: transform .2s, box-shadow .2s, border-color .2s;
  }
  nav a:hover { transform: translateY(-3px); border-color: var(--amber); box-shadow: 0 8px 25px rgba(255,200,87,.3); }
  nav a.logout { color: var(--red); }
  nav a.logout:hover { border-color: var(--red); box-shadow: 0 8px 25px rgba(255,93,122,.3); }

  /* glass surfaces with 3D tilt */
  .panel, .card, .total {
    position: relative; overflow: hidden;
    background: linear-gradient(145deg, rgba(255,255,255,.11), rgba(255,255,255,.03));
    border: 1px solid var(--border); border-radius: 20px;
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    box-shadow: 0 20px 50px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.18);
    transform-style: preserve-3d; will-change: transform;
    transition: transform .15s ease-out, box-shadow .3s, border-color .3s;
    animation: rise .7s cubic-bezier(.2,.8,.2,1) both;
  }
  /* notebook paper: ruled lines + red margin */
  .panel {
    padding: 24px 24px 24px 54px; margin-bottom: 26px;
    background-image:
      linear-gradient(90deg, transparent 38px, rgba(255,93,122,.65) 38px, rgba(255,93,122,.65) 40px, transparent 40px),
      repeating-linear-gradient(transparent 0, transparent 31px, rgba(255,255,255,.07) 31px, rgba(255,255,255,.07) 32px),
      linear-gradient(145deg, rgba(255,255,255,.11), rgba(255,255,255,.03));
  }
  .panel h2 { margin: 0 0 14px; font-family: var(--chalk); font-size: 1.3rem; color: #ffe49a; }
  /* student ID card look */
  .card {
    display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
    padding: 16px 18px; margin: 16px 0; border-left: 6px solid var(--amber);
  }
  ul li.card:nth-child(3n+2) { border-left-color: var(--cyan); }
  ul li.card:nth-child(3n+3) { border-left-color: var(--red); }
  .card:hover, .panel:hover { border-color: rgba(255,200,87,.6); box-shadow: 0 30px 70px rgba(0,0,0,.55), 0 0 35px rgba(124,92,255,.35); }
  .card::after, .panel::after {
    content: ""; position: absolute; inset: 0; pointer-events: none;
    background: radial-gradient(260px circle at var(--mx, 50%) var(--my, 50%), rgba(255,255,255,.16), transparent 60%);
    opacity: 0; transition: opacity .3s;
  }
  .card:hover::after, .panel:hover::after { opacity: 1; }
  ul { list-style: none; padding: 0; margin: 0; }
  ul .card:nth-child(1) { animation-delay: .05s; } ul .card:nth-child(2) { animation-delay: .12s; }
  ul .card:nth-child(3) { animation-delay: .19s; } ul .card:nth-child(4) { animation-delay: .26s; }
  ul .card:nth-child(5) { animation-delay: .33s; } ul .card:nth-child(n+6) { animation-delay: .4s; }
  @keyframes rise { from { opacity: 0; transform: translateY(40px) rotateX(-18deg); } to { opacity: 1; } }

  .avatar {
    width: 54px; height: 54px; border-radius: 50%; flex: none;
    display: flex; align-items: center; justify-content: center;
    font-family: var(--chalk); font-size: 1.5rem; font-weight: 800; color: #fff;
    background: radial-gradient(circle at 30% 25%, #ffd97a, #ff9f43 60%, #e8741c);
    border: 3px solid rgba(255,255,255,.75);
    box-shadow: 0 10px 25px rgba(255,159,67,.5), inset 0 2px 0 rgba(255,255,255,.4);
    transform: translateZ(30px);
  }
  .info { flex: 1; min-width: 150px; transform: translateZ(20px); }
  .name { font-size: 1.12rem; font-weight: 700; margin-bottom: 4px; }
  .phone { color: var(--muted); font-size: .88rem; }
  .actions { display: flex; flex-wrap: wrap; align-items: center; margin: 0; transform: translateZ(25px); }

  input {
    padding: 12px 15px; margin: 4px 3px; border-radius: 12px; font-size: .98rem; color: var(--text);
    background: rgba(5,8,22,.55); border: 1px solid var(--border); outline: none;
    transition: border-color .2s, box-shadow .2s;
  }
  input::placeholder { color: var(--muted); }
  input:focus { border-color: var(--amber); box-shadow: 0 0 0 3px rgba(255,200,87,.2), 0 0 18px rgba(255,200,87,.25); }

  button, .btn {
    position: relative; overflow: hidden; cursor: pointer; border: none; display: inline-block;
    padding: 11px 20px; margin: 4px 3px; border-radius: 12px;
    font-size: .92rem; font-weight: 700; color: #fff; text-decoration: none; letter-spacing: .3px;
    background: linear-gradient(135deg, #7c5cff, #5b8cff);
    box-shadow: 0 10px 24px rgba(124,92,255,.45), inset 0 1px 0 rgba(255,255,255,.3);
    transition: transform .15s, box-shadow .2s;
  }
  button::after {
    content: ""; position: absolute; top: 0; left: -120%; width: 60%; height: 100%;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,.45), transparent);
    transform: skewX(-20deg);
  }
  button:hover::after { left: 140%; transition: left .7s; }
  button:hover, .btn:hover { transform: translateY(-3px) scale(1.04); box-shadow: 0 16px 32px rgba(124,92,255,.6); }
  button:active, .btn:active { transform: translateY(1px) scale(.97); }
  .green  { background: linear-gradient(135deg, #10e5a0, #0fb981); box-shadow: 0 10px 24px rgba(16,229,160,.4), inset 0 1px 0 rgba(255,255,255,.3); }
  .red    { background: linear-gradient(135deg, #ff5d7a, #e0365a); box-shadow: 0 10px 24px rgba(255,93,122,.4), inset 0 1px 0 rgba(255,255,255,.3); }
  .orange { background: linear-gradient(135deg, #ffc857, #ff9f43); color: #2b1600; box-shadow: 0 10px 24px rgba(255,200,87,.4), inset 0 1px 0 rgba(255,255,255,.4); }

  .badge { display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: .75rem; font-weight: 800; letter-spacing: .6px;
           text-transform: uppercase; border: 1px solid; }
  .b-present, .b-paid { color: var(--green); background: rgba(16,229,160,.12); border-color: rgba(16,229,160,.5); }
  .b-absent  { color: var(--red);   background: rgba(255,93,122,.12); border-color: rgba(255,93,122,.5); }
  .b-pending { color: var(--amber); background: rgba(255,200,87,.12); border-color: rgba(255,200,87,.5); }
  .b-none    { color: var(--muted); background: rgba(143,155,199,.1);  border-color: rgba(143,155,199,.35); }

  .error { background: rgba(255,93,122,.12); border: 1px solid rgba(255,93,122,.5); color: #ffb3c0; padding: 11px 14px; border-radius: 12px; margin-bottom: 12px; font-weight: 600; }
  .empty { text-align: center; color: var(--muted); padding: 22px; font-weight: 600; font-family: var(--chalk); }
  .date  { text-align: center; color: var(--amber); font-family: var(--chalk); font-size: 1.2rem; margin-bottom: 14px; }
  .total { padding: 20px; text-align: center; font-family: var(--chalk); font-size: 1.4rem; font-weight: 800; color: var(--amber); text-shadow: 0 0 22px rgba(255,200,87,.6); margin-bottom: 8px; }

  @media (max-width: 560px) { .title { font-size: 1.5rem; } .brand { gap: 16px; } .panel { padding-left: 50px; } }
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
"""

NAV = """
<nav>
  <a href="/">Students</a>
  <a href="/attendance">Attendance</a>
  <a href="/fees">Fees</a>
  <a href="/pending">Pending</a>
  <a class="logout" href="/logout">Logout</a>
</nav>
"""

TILT_JS = """
<script>
document.querySelectorAll('.card, .panel').forEach(function (el) {
  el.addEventListener('mousemove', function (e) {
    var r = el.getBoundingClientRect();
    var x = e.clientX - r.left, y = e.clientY - r.top;
    var rx = ((y / r.height) - 0.5) * -10;
    var ry = ((x / r.width) - 0.5) * 10;
    el.style.transform = 'perspective(900px) rotateX(' + rx + 'deg) rotateY(' + ry + 'deg) translateZ(8px)';
    el.style.setProperty('--mx', x + 'px');
    el.style.setProperty('--my', y + 'px');
  });
  el.addEventListener('mouseleave', function () { el.style.transform = ''; });
});
</script>
"""

# 3D school objects: books, pencils, graduation caps, globes
THREE_BG = """
<canvas id="bg3d" style="position:fixed;inset:0;z-index:1;pointer-events:none"></canvas>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function () {
  if (typeof THREE === 'undefined') { return; }
  var canvas = document.getElementById('bg3d');
  var renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  var scene = new THREE.Scene();
  var camera = new THREE.PerspectiveCamera(60, 1, 0.1, 100);
  camera.position.z = 9;

  scene.add(new THREE.AmbientLight(0xffffff, 0.75));
  var sun = new THREE.DirectionalLight(0xffffff, 0.9);
  sun.position.set(4, 6, 8);
  scene.add(sun);
  var glow = new THREE.PointLight(0x9b7bff, 0.8, 30);
  glow.position.set(-6, 2, 4);
  scene.add(glow);

  function mat(c) { return new THREE.MeshStandardMaterial({ color: c, roughness: 0.45, metalness: 0.1 }); }

  function makeBook(color) {
    var g = new THREE.Group();
    var cover = new THREE.Mesh(new THREE.BoxGeometry(1, 1.35, 0.3), mat(color));
    var pages = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.27, 0.2), mat(0xf8f4e8));
    pages.position.x = 0.07;
    g.add(cover); g.add(pages);
    return g;
  }
  function makePencil() {
    var g = new THREE.Group();
    var body = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 1.6, 6), mat(0xffc400));
    var wood = new THREE.Mesh(new THREE.ConeGeometry(0.08, 0.3, 6), mat(0xf0c9a0));
    wood.position.y = 0.95;
    var lead = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.1, 6), mat(0x333333));
    lead.position.y = 1.15;
    var band = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.12, 12), mat(0xb0b7c3));
    band.position.y = -0.85;
    var eraser = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.16, 12), mat(0xff7aa2));
    eraser.position.y = -0.99;
    g.add(body); g.add(wood); g.add(lead); g.add(band); g.add(eraser);
    return g;
  }
  function makeCap() {
    var g = new THREE.Group();
    var board = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.07, 1.4), mat(0x1c1c2b));
    board.position.y = 0.2; board.rotation.y = Math.PI / 4;
    var base = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.45, 0.32, 20), mat(0x24243a));
    var cord = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.6, 6), mat(0xffc857));
    cord.position.set(0.62, -0.1, 0);
    var tassel = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 10), mat(0xffc857));
    tassel.position.set(0.62, -0.42, 0);
    g.add(board); g.add(base); g.add(cord); g.add(tassel);
    return g;
  }
  function makeGlobe() {
    var g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.SphereGeometry(0.6, 20, 16), mat(0x2f7bf5)));
    g.add(new THREE.Mesh(new THREE.SphereGeometry(0.62, 12, 10),
      new THREE.MeshBasicMaterial({ color: 0x9be7ff, wireframe: true, transparent: true, opacity: 0.6 })));
    var ring = new THREE.Mesh(new THREE.TorusGeometry(0.82, 0.03, 8, 40), mat(0xffc857));
    ring.rotation.x = 1.2;
    g.add(ring);
    return g;
  }

  var group = new THREE.Group();
  scene.add(group);
  var items = [];
  var bookColors = [0xff5d7a, 0x22d3ee, 0x10e5a0, 0x7c5cff, 0xffb547];
  var makers = [
    function () { return makeBook(bookColors[Math.floor(Math.random() * bookColors.length)]); },
    makePencil, makeCap, makeGlobe
  ];
  for (var i = 0; i < 16; i++) {
    var obj = makers[i % 4]();
    obj.position.set((Math.random() - 0.5) * 18, (Math.random() - 0.5) * 10, (Math.random() - 0.5) * 6 - 1);
    obj.rotation.set(Math.random() * 3, Math.random() * 3, Math.random() * 3);
    obj.userData = { rx: (Math.random() - 0.5) * 0.012, ry: (Math.random() * 0.01) + 0.003,
                     phase: Math.random() * 6.28, baseY: obj.position.y };
    group.add(obj);
    items.push(obj);
  }

  function resize() {
    renderer.setSize(window.innerWidth, window.innerHeight, false);
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', resize);
  resize();
  var mx = 0, my = 0, t = 0;
  window.addEventListener('mousemove', function (e) {
    mx = e.clientX / window.innerWidth - 0.5;
    my = e.clientY / window.innerHeight - 0.5;
  });
  function tick() {
    t += 0.01;
    items.forEach(function (o) {
      o.rotation.x += o.userData.rx;
      o.rotation.y += o.userData.ry;
      o.position.y = o.userData.baseY + Math.sin(t + o.userData.phase) * 0.35;
    });
    group.rotation.y += (mx * 0.5 - group.rotation.y) * 0.03;
    group.rotation.x += (my * 0.3 - group.rotation.x) * 0.03;
    renderer.render(scene, camera);
    requestAnimationFrame(tick);
  }
  tick();
})();
</script>
"""

SYMBOLS = ["A+", "&pi;", "&sum;", "&radic;x", "E=mc&sup2;", "2+2=4", "ABC",
           "&#9998;", "&infin;", "x&sup2;", "H&#8322;O", "1 2 3"]


def floaters():
    out = ""
    for i, s in enumerate(SYMBOLS):
        left = 4 + (i * 8) % 92
        delay = -(i * 2.7)
        dur = 18 + (i % 5) * 4
        out += (f"<span class='sym' style='left:{left}%;"
                f"animation-duration:{dur}s;animation-delay:{delay}s'>{s}</span>")
    return out


def page(body, show_nav=True):
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>Tuition Class Manager</title>" + STYLE + "</head><body>"
        "<div class='floor'></div>"
        "<div class='orb o1'></div><div class='orb o2'></div>"
        + floaters() +
        "<div class='wrap'>"
        "<div class='brand'>"
        "<div class='cube'><i>A</i><i>B</i><i>C</i><i>1</i><i>2</i><i>3</i></div>"
        "<h1 class='title'>Tuition Class Manager</h1></div>"
        "<div class='subtitle'>Students &bull; Attendance &bull; Fees</div>"
        + (NAV if show_nav else "") + body + "</div>" + THREE_BG + TILT_JS + "</body></html>"
    )


def avatar(name):
    return "<div class='avatar'>" + str(escape(str(name)[:1].upper())) + "</div>"


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        conn.close()
        if row and check_password_hash(row[0], password):
            session["user"] = username
            return redirect("/")
        error = "<div class='error'>Wrong username or password</div>"
    body = f"""
    <div class="panel">
      <h2>Teacher Login</h2>
      {error}
      <form method="POST">
        <input name="username" placeholder="Username" required>
        <input name="password" type="password" placeholder="Password" required>
        <button type="submit">Login</button>
      </form>
    </div>
    """
    return page(body, show_nav=False)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/")
def home():
    if not logged_in():
        return redirect("/login")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name, phone FROM students ORDER BY name")
    rows = cur.fetchall()
    conn.close()

    body = """
    <div class="panel">
      <h2>Add New Student</h2>
      <form method="POST" action="/add">
        <input name="name" placeholder="Student name" required>
        <input name="phone" placeholder="Phone" required>
        <button type="submit" class="green">Add Student</button>
      </form>
    </div>
    <ul>
    """
    for sid, name, phone in rows:
        body += f"""
        <li class="card">
          {avatar(name)}
          <div class="info">
            <div class="name">{escape(name)}</div>
            <div class="phone">{escape(phone)}</div>
          </div>
          <form method="POST" action="/delete/{sid}" class="actions"
                onsubmit="return confirm('Delete this student?')">
            <button class="red" type="submit">Delete</button>
          </form>
        </li>"""
    if not rows:
        body += "<li class='empty'>No students yet. Add your first one!</li>"
    body += "</ul>"
    return page(body)


@app.route("/add", methods=["POST"])
def add():
    if not logged_in():
        return redirect("/login")
    name = request.form["name"].strip()
    phone = request.form["phone"].strip()
    if name and phone:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO students (name, phone) VALUES (?, ?)", (name, phone))
        conn.commit()
        conn.close()
    return redirect("/")


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete(student_id):
    if not logged_in():
        return redirect("/login")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE id = ?", (student_id,))
    cur.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
    cur.execute("DELETE FROM fees WHERE student_id = ?", (student_id,))
    conn.commit()
    conn.close()
    return redirect("/")


@app.route("/attendance")
def attendance():
    if not logged_in():
        return redirect("/login")
    today = date.today().isoformat()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, s.name, a.present
        FROM students s
        LEFT JOIN attendance a ON a.student_id = s.id AND a.date = ?
        ORDER BY s.name
    """, (today,))
    rows = cur.fetchall()
    conn.close()

    body = f"<div class='date'>{today}</div><ul>"
    for sid, name, present in rows:
        if present == 1:
            badge = "<span class='badge b-present'>Present</span>"
        elif present == 0:
            badge = "<span class='badge b-absent'>Absent</span>"
        else:
            badge = "<span class='badge b-none'>Not marked</span>"
        body += f"""
        <li class="card">
          {avatar(name)}
          <div class="info">
            <div class="name">{escape(name)}</div>
            {badge}
          </div>
          <form method="POST" action="/mark" class="actions">
            <input type="hidden" name="student_id" value="{sid}">
            <button name="present" value="1" class="green">Present</button>
            <button name="present" value="0" class="red">Absent</button>
          </form>
        </li>"""
    if not rows:
        body += "<li class='empty'>No students yet.</li>"
    body += "</ul>"
    return page(body)


@app.route("/mark", methods=["POST"])
def mark():
    if not logged_in():
        return redirect("/login")
    student_id = int(request.form["student_id"])
    present = 1 if request.form["present"] == "1" else 0
    today = date.today().isoformat()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO attendance (student_id, date, present)
        VALUES (?, ?, ?)
        ON CONFLICT(student_id, date) DO UPDATE SET present = excluded.present
    """, (student_id, today, present))
    conn.commit()
    conn.close()
    return redirect("/attendance")


@app.route("/fees")
def fees():
    if not logged_in():
        return redirect("/login")
    month = date.today().strftime("%Y-%m")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, s.name, f.amount, f.paid
        FROM students s
        LEFT JOIN fees f ON f.student_id = s.id AND f.month = ?
        ORDER BY s.name
    """, (month,))
    rows = cur.fetchall()
    conn.close()

    body = f"<div class='date'>{month}</div><ul>"
    for sid, name, amount, paid in rows:
        if paid == 1:
            badge = f"<span class='badge b-paid'>Paid &bull; Rs {amount}</span>"
        elif paid == 0:
            badge = f"<span class='badge b-pending'>Pending &bull; Rs {amount}</span>"
        else:
            badge = "<span class='badge b-none'>Fees not set</span>"
        body += f"""
        <li class="card">
          {avatar(name)}
          <div class="info">
            <div class="name">{escape(name)}</div>
            {badge}
          </div>
          <form method="POST" action="/fees/save" class="actions">
            <input type="hidden" name="student_id" value="{sid}">
            <input name="amount" type="number" min="1" placeholder="Amount" required style="width:110px">
            <button name="paid" value="1" class="green">Paid</button>
            <button name="paid" value="0" class="orange">Pending</button>
          </form>
        </li>"""
    if not rows:
        body += "<li class='empty'>No students yet.</li>"
    body += "</ul>"
    return page(body)


@app.route("/fees/save", methods=["POST"])
def fees_save():
    if not logged_in():
        return redirect("/login")
    student_id = int(request.form["student_id"])
    amount = int(request.form["amount"])
    paid = 1 if request.form["paid"] == "1" else 0
    month = date.today().strftime("%Y-%m")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO fees (student_id, month, amount, paid)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(student_id, month)
        DO UPDATE SET amount = excluded.amount, paid = excluded.paid
    """, (student_id, month, amount, paid))
    conn.commit()
    conn.close()
    return redirect("/fees")


@app.route("/pending")
def pending():
    if not logged_in():
        return redirect("/login")
    month = date.today().strftime("%Y-%m")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.name, s.phone, f.amount
        FROM students s
        JOIN fees f ON f.student_id = s.id
        WHERE f.month = ? AND f.paid = 0
        ORDER BY s.name
    """, (month,))
    rows = cur.fetchall()
    conn.close()

    total = sum(r[2] for r in rows)
    body = f"<div class='date'>Pending fees &bull; {month}</div>"
    body += f"<div class='total'>Total pending: Rs {total}</div><ul>"
    for name, phone, amount in rows:
        body += f"""
        <li class="card">
          {avatar(name)}
          <div class="info">
            <div class="name">{escape(name)}</div>
            <div class="phone">{escape(phone)}</div>
          </div>
          <span class="badge b-pending">Rs {amount}</span>
        </li>"""
    if not rows:
        body += "<li class='empty'>Koi fees baki nathi!</li>"
    body += "</ul>"
    return page(body)


if __name__ == "__main__":
    app.run(debug=True)