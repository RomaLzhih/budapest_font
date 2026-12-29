# Budapest Mono Beitie（碑帖）Implementation Plan

> 2026-12-28 起家族改名为 Grand Mono：Beitie（碑帖）现在叫 Grand Mono Prague，原版（后来的 Plaque）现在叫 Grand Mono Budapest。下文保留当时的名字和路径。

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 给 Budapest Mono 家族加上第二个成员 Beitie（碑帖）：四个三合一字体 `BudapestMonoBeitie-*.ttf`，从仓库源码构建，通过仓库的 QA，原版成员一个字节不变。

**Architecture:** 新字形放进 `src/budapest/beitie/` 包，由 `builder.assemble_glyphs` 按 `StyleConfig.design` 分派。绘图层 `drawing.py` 增加一个构建期的笔形开关（圆点或菱形、圆头或平切、软接或尖角斜接），共享的符号和连字模块通过它自动换形，不做运行时打补丁。中文和图标由 `merger.py` 里碑帖自己的一条路径并入。新增 `tests/`（pytest）承担每个任务的自动检查，其中一条测试把原版的拉丁构建与碑帖之前的最后一个提交逐字节比较。

**Tech Stack:** Python 3.10，fontTools 4.65.0，brotli，Pillow 12.3.0（raqm 靠 FontForge 自带的 fribidi），pytest，uharfbuzz（只用于测试）。

**Spec:** `docs/superpowers/specs/2026-12-10-beitie-mono-design.md`。执行者先读它，再读本计划。

## Global Constraints

- 不新建分支，不 commit，不 push。直接在 `main` 的工作区里做。每个任务以“存档”结束，不以提交结束。
- 绝不运行会写 `dist/ttf/BudapestMono-*` 或 `dist/woff2/BudapestMono-*` 的命令。任务 1 到 12 的所有构建都写到 `$OUT`。只有任务 13 把碑帖写进 `dist/`，并且带 `--member beitie`。
- 绝不重新生成 `specimen/renders/` 下已有的六张原版图片。过程中的证明图一律写成 `specimen/renders/_beitie_<主题>.png`，这个前缀已被 `.gitignore` 忽略。
- 原版的拉丁构建必须与基线提交逐字节相同。每个任务结束前都跑“回归”。
- QA 阈值不变：正体 62 个字母数字的左右留白不小于 30（Bold 24）设计单位，左右之差不大于 36；g 宽是 a 宽的 0.85–1.20 倍；字宽只能是 1200 或 2400。
- 斜体大写越格不设上限，只打印数值（作者的决定）。
- 成品轮廓里不得有折线近似的曲线。不得给别的模块的属性赋值来换行为。
- 命名：字体名 `Budapest Mono Beitie`；PostScript 名 `BudapestMonoBeitie-Regular|Bold|Italic|BoldItalic`；不写 name ID 16、17、21、22。原版仍是 `Budapest Mono`。
- `__version__` 保持 `0.3.1`。
- 碑帖字重（设计单位，`v_stem/h_stem/thin_stem`）：Regular 96/62/58，Bold 132/88/76，Italic 92/60/57，Bold Italic 126/84/74。
- 工程常量与原版相同：1000 UPM 设计，编译乘 2；`head.flags = 0x0003`；`gasp = {0xFFFF: 0x000A}`；OS/2 v4 加 `USE_TYPO_METRICS`；`panose.bProportion = 9`；`isFixedPitch = 1`；`Cu2QuPen(max_err=0.45)`。
- 三合一成品不存字形名（`post` 3.0）。凡是对成品做的检查都按码位经 cmap 取字形。只含拉丁的构建带名字，可以直接用 `uni2500`、`zero.ss01`、`hyphen_greater.liga` 这类名字。
- donor 文件不进 git。README 和 AGENTS.md 的新增内容用英文。
- 观感基准是 `<预览目录>\beitie-specimen.png`。规格 6.2 列的签名字形一个都不能丢。

## 公用设置和命令

每个 Bash 调用都是新 shell，先执行这段：

```bash
cd /d/CODES/budapest_font
export PATH="/c/Program Files/FontForgeBuilds/bin:$PATH"     # gives Pillow raqm
PY=.venv/Scripts/python.exe
REF="<预览目录>"                                            # approved look, draft sources and fonts, checkpoints
OUT=$REF/out                                                  # every trial build goes here, never into dist/
```

`$REF` 里的参考物：`beitie-specimen.png` 和 `.html` 是作者认可的效果；`draft-fonts/BudapestMono-*.ttf` 是试作稿的四个字体（只含拉丁）；`spike-source.zip` 是试作稿源码，任务 1 把它解到 `$REF/src/`。

三条公用命令，后文用名字引用：

```bash
# 回归：原版拉丁构建与基线提交逐字节相同
$PY -m pytest tests/test_original_unchanged.py -q          # 期望：1 passed

# 成品：已提交的八个文件原样
sha256sum -c - <<'EOF'                                      # 期望：8 行 OK
9975aae8d2c67d0ef3cb2cdcef255e6170bb7241c8b7941ef862d25dc1895b76 *dist/ttf/BudapestMono-Regular.ttf
b7dd544d9254be74c690d748f9015381a7012376be5e82fa8bbf008219c8e663 *dist/ttf/BudapestMono-Bold.ttf
9806bc298123a731a8f203f244b45d614ffaa32a6ec7ec234cb4c8817208133d *dist/ttf/BudapestMono-Italic.ttf
f3679fa8ce92ec0261065a36c2b25202c8826bb448a9881863691b63b404b48e *dist/ttf/BudapestMono-BoldItalic.ttf
9d6083c5af10f4c10ac6adbed297b80020ebe6ba31dac05ab8c4eff8680c6b5b *dist/woff2/BudapestMono-Regular.woff2
b2d19cca111e0ef3a2ab2d8e7c58e6f430c5a745cc11a23dcaaad0ac0ea4955d *dist/woff2/BudapestMono-Bold.woff2
1881aa63df9f8bf7dbd72bd040a74ea4787dbcbb4cd473997d4d73447bab4306 *dist/woff2/BudapestMono-Italic.woff2
8a00032fc448063d4a3b13a63721b451eac1805158c0f0c1a1756ba9fb1c7d79 *dist/woff2/BudapestMono-BoldItalic.woff2
EOF

# 存档 NN：把改过的和新增的文件打包到仓库外（不含 dist）
mkdir -p "$REF/checkpoints" && git ls-files -m -o --exclude-standard -- . ':!dist' | tar -cf "$REF/checkpoints/task-NN.tar" -T - && git status --short
```

## Review Focus

规格隐含、最容易咬到使用者、需要专门钉住的五种情况：

1. **两个成员都装上时按名字选字体会不会串。** 选 `Budapest Mono` 必须仍是原版。钉在任务 6 的 `test_names` 和任务 14 的 Windows 枚举检查。
2. **在仓库里顺手跑 AGENTS.md 推荐的 `python scripts/build.py --lite`，会把已提交的三合一成品换成纯拉丁版，现在是八个文件。** 这个既有行为不改（规格的非目标），但迭代要有安全的走法。钉在任务 8 的 `test_out_dir_leaves_dist_alone`，并在任务 14 的 AGENTS.md 里把 `--out-dir` 写成迭代的标准做法。
3. **缺 donor，或者放错了位置。** 构建必须在写任何文件之前停下，并点名缺的是哪个。钉在任务 7 的 `test_resolve_reports_all_missing`、`test_check_original_donors` 和任务 8 的 `test_missing_donors_stop_before_writing`。
4. **Pillow 没有 raqm（Windows 上默认如此）。** `qa.py` 应给出一句能照做的提示，而不是一串异常。钉在任务 8 的 `test_qa_reports_missing_raqm`。
5. **楷体缺字时没有回退，或者汉字变换后越出两格。** 钉在任务 7 的 `test_inject_sample`、`test_italic_uses_kaiti_and_falls_back_to_song` 和任务 8 的整字体扫描。

## 文件分工

| 文件 | 职责 |
|---|---|
| `src/budapest/metrics.py` | 加 `design` 字段、碑帖四个样式、成员注册表 |
| `src/budapest/drawing.py` | 笔形开关 `PenStyle`，尖角斜接的 `GlyphCanvas.strokes` |
| `src/budapest/beitie/kit.py` | 碑帖的图元：比例表、楔形、刀片、喙、带裁切的笔画、精确裁切 |
| `src/budapest/beitie/lowercase.py`、`uppercase.py`、`digits.py`、`punctuation.py` | 正体四组字形 |
| `src/budapest/beitie/italic.py` | 斜体：原版手写骨架加 `b h k l` 的覆盖，倾斜的碑帖大写和数字 |
| `src/budapest/beitie/extras.py` | `ß`、框线出血 |
| `src/budapest/beitie/assemble.py` | 把上面这些装成一个样式的全部字形 |
| `src/budapest/builder.py`、`features.py` | 按 `design` 分派；描述文字和 `ss02` 的名字按成员取 |
| `src/budapest/glyphs/latin_ext.py`、`ligatures.py` | 相接的笔画改用 `strokes`；基础字形集里有 `dotlessi`、`germandbls` 就用它 |
| `src/budapest/merger.py` | 碑帖的 donor 查找、中文并入、构建前检查 |
| `scripts/build.py`、`qa.py`、两个样张脚本 | `--member` 和输出目录开关；QA 的三项新检查 |
| `scripts/render_zoom.py` | 新增的放大校样工具 |
| `tests/` | 新增：`helpers.py`、`conftest.py`、`_lite_driver.py` 和各任务的测试 |

---

### Task 1: 环境与安全网

**Files:**
- Create: `tests/helpers.py`、`tests/conftest.py`、`tests/_lite_driver.py`、`tests/test_original_unchanged.py`、`donors/`、`.venv/`（后两个被 git 忽略）
- Modify: `.gitignore`

**Interfaces:**
- Produces:

```python
# tests/_lite_driver.py      CLI: python _lite_driver.py <src_dir> <out_dir> [member]      (member defaults to "original")
#   puts <src_dir> first on sys.path; styles = budapest.metrics.STYLES for "original", otherwise budapest.metrics.MEMBERS[member]
#   for each style: build_font(cfg, <out_dir>/ttf/<postscript_name>.ttf, <out_dir>/woff2/<postscript_name>.woff2)
# tests/helpers.py
ROOT: Path                                                                    # the repository root
def build_lite(member: str, out_dir: Path, src_dir: Path | None = None) -> dict[str, Path]
    # runs _lite_driver.py in a subprocess with SOURCE_DATE_EPOCH=1700000000; src_dir defaults to ROOT/"src"
    # returns {"Regular" | "Bold" | "Italic" | "BoldItalic": path of the .ttf}; the .woff2 sits at ../woff2/<same stem>.woff2
# tests/conftest.py           puts ROOT/"src", ROOT/"scripts" and ROOT/"tests" on sys.path
@pytest.fixture(scope="session")
def original_lite(tmp_path_factory) -> dict[str, Path]                        # build_lite("original", ...)
```

- [ ] **Step 1: 建虚拟环境并装依赖**

```bash
python -m venv .venv && $PY -m pip install "fonttools==4.65.0" brotli "pillow==12.3.0" pytest uharfbuzz
$PY -c "from PIL import features; print(features.check('raqm'))"     # 期望：True
```

- [ ] **Step 2: 放好 donor 和试作稿源码，并核对**

把六个 donor 复制到 `donors/`。前四个在 `<临时目录>/dl_shs/` 和 `<临时目录>/dl_lxgw/`，后两个在 `%LOCALAPPDATA%\Microsoft\Windows\Fonts\`。临时目录若已被清掉，按规格 6.6 的地址重新下载。在 `.gitignore` 末尾加一行 `donors/`。把 `$REF/spike-source.zip` 解到 `$REF/src/`（得到 `tools/` 和 `tools2/`）。

```bash
(cd donors && sha256sum -c - <<'EOF'
faf16caeaf207e1926e01af8d9f1a8e71b0e9d8f51bf3b5d9a78f9f30e7e3e31 *SourceHanSerifSC-SemiBold.otf
706b8c0de2deff6cbc0c87e2cdedfd33a78b7ffd76cebb4549012f197ba611fe *SourceHanSerifSC-Bold.otf
2d73eea94ad808999d90c0000c239a84a33b09d4bc6ab6c5b8bbf1eda8a7fc8b *LXGWWenKai-Regular.ttf
f4b8a34d1f838fe411540cb7c97b1c384ac9738a876c4104500bc42508b2312a *LXGWWenKai-Medium.ttf
f01031f40e48dc29e1112e6b0b0450a2c6cd097f3f35cfff05c55cb311f8034c *JetBrainsMonoNerdFontMono-Regular.ttf
5bdd4a873f3cd32f882d2c55545089123926e27707d5880fc9eaf84eb01b6686 *JetBrainsMonoNerdFontMono-Bold.ttf
EOF
)                                                   # 期望：6 行 OK
git status --short                                  # 期望：看不到 donors/
ls "$REF/src/tools2/kit.py" "$REF/src/tools/spike_overlay.py"
```

- [ ] **Step 3: 写回归测试**

`tests/test_original_unchanged.py`：

```python
BASELINE_REF = "4e494eb84995e6d80b1529bba990bfa42150d5e2"   # last commit before Beitie; move it only when the original design is changed on purpose

def test_original_lite_build_matches_baseline(original_lite, tmp_path):
    # skip when git or BASELINE_REF is unavailable (a source archive without history)
    # extract `git archive --format=tar BASELINE_REF src` into tmp_path/"base" with tarfile
    # base = build_lite("original", tmp_path/"a", src_dir=tmp_path/"base"/"src")
    # for each of the four styles: the .ttf bytes and the .woff2 bytes of base[key] equal those of original_lite[key]
```

- [ ] **Step 4: 跑“回归”，确认通过**

- [ ] **Step 5: 确认这条测试真的会报警**

此时 `src/budapest/metrics.py` 还没有别的改动。把里面 Regular 的 `v_stem=98.0` 临时改成 `98.5`，跑“回归”，期望 FAIL。然后 `git checkout -- src/budapest/metrics.py`，再跑，期望 PASS。

- [ ] **Step 6: 跑“成品”，然后“存档 01”**

### Task 2: 成员注册表

**Files:**
- Modify: `src/budapest/metrics.py`
- Test: `tests/test_members.py`

**Interfaces:**
- Produces:
  - `StyleConfig.design: str = "original"`，加在字段表的最后。
  - `BEITIE_STYLES: dict[str, StyleConfig]`，键与 `STYLES` 相同。每一项是对应原版样式的 `dataclasses.replace`，只改 `family_name="Budapest Mono Beitie"`、`postscript_name="BudapestMonoBeitie-<键>"`、`design="beitie"` 和三个字重。
  - `MEMBERS: dict[str, dict[str, StyleConfig]] = {"original": STYLES, "beitie": BEITIE_STYLES}`

- [ ] **Step 1: 写失败的测试**

```python
def test_original_untouched():
    assert MEMBERS["original"] is STYLES and list(MEMBERS) == ["original", "beitie"]
    assert all(s.design == "original" for s in STYLES.values())
    assert (STYLES["Regular"].v_stem, STYLES["Regular"].h_stem) == (98.0, 84.0)

@pytest.mark.parametrize("key,v,h,thin", [("Regular", 96, 62, 58), ("Bold", 132, 88, 76), ("Italic", 92, 60, 57), ("BoldItalic", 126, 84, 74)])
def test_beitie_weights(key, v, h, thin):
    s = BEITIE_STYLES[key]
    assert (s.v_stem, s.h_stem, s.thin_stem, s.design) == (v, h, thin, "beitie")

def test_beitie_names_and_cell():
    for key, s in BEITIE_STYLES.items():
        o = STYLES[key]
        assert s.family_name == "Budapest Mono Beitie" and s.postscript_name == "BudapestMonoBeitie-" + key
        assert (s.style_name, s.weight_class, s.is_bold, s.is_italic, s.italic_angle) == (o.style_name, o.weight_class, o.is_bold, o.is_italic, o.italic_angle)
        assert (s.advance, s.ascender, s.descender, s.cap_height, s.x_height, s.hairline, s.box_heavy) == (600, 880, -240, 725, 560, o.hairline, o.box_heavy)
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_members.py -q`，期望因 `MEMBERS` 不存在而失败**
- [ ] **Step 3: 在 `metrics.py` 里实现上面三项**
- [ ] **Step 4: 再跑，期望全过；跑“回归”**
- [ ] **Step 5: “存档 02”**

### Task 3: 绘图层的笔形开关

**Files:**
- Modify: `src/budapest/drawing.py`
- Test: `tests/test_pen_style.py`

**Interfaces:**
- Produces:

```python
@dataclass(frozen=True)
class PenStyle:
    dot: str = "oval"         # "oval" | "lozenge"   what GlyphCanvas.dot_oval draws
    soft_cap: str = "soft"    # "soft" | "butt"      what cap style "soft" resolves to in _cap_arc
    joint: str = "soft"       # "soft" | "mitre"     how GlyphCanvas.strokes joins segments

SOFT = PenStyle()
CARVED = PenStyle(dot="lozenge", soft_cap="butt", joint="mitre")      # Beitie upright
CARVED_ITALIC = PenStyle(dot="lozenge")                               # Beitie italic

def pen_style(style: PenStyle) -> ContextManager[None]    # sets the active style, restores the previous one on exit, also after an exception
def current_pen_style() -> PenStyle
GlyphCanvas.strokes(self, segments: Sequence[tuple[Point, Point]], width: float) -> None
```

- 行为：
  - `dot_oval(cx, cy, r)` 在 `dot == "lozenge"` 时画 `self.diamond(cx, cy, r * 1.16, r * 1.30)`。
  - `_cap_arc(..., style="soft")` 在 `soft_cap == "butt"` 时按 `"butt"` 处理。
  - `strokes` 在 `joint == "soft"` 时，按给定顺序对每一段调用 `self.capsule(p0, p1, width, cap="soft")`，别的什么都不做。
  - `strokes` 在 `joint == "mitre"` 时，记 r = width / 2。把端点重合（误差 1e-6 内）的线段不分方向地连起来；每个点最多连两段，否则抛 `ValueError`。连成的每一串画成一个多边形，闭合的一串再加一个内孔：
    - 两段在 T 相接：外侧的角点是 P = T + r·b，b 是背向夹角内侧的单位角平分线。尖角因此不会比原来圆头的位置更靠外。
    - 开口的一串，各个拐角的转向必须相同，否则抛 `ValueError`。自由端 A 所在那一段的外边，经过相邻的角点，并与以 A 为圆心、r 为半径的圆相切。两个角点之间的外边就是它们的连线。内边是外边向内平移 `width`，相邻内边的交点是内侧的角点。
    - 自由端用过 A 的轴向直线切平：这一段若 |dx| ≥ |dy| 就竖切，否则横切。
    - 闭合的一串：外轮廓是各角点 P 连成的多边形，内孔是它向内平移 `width`。
  - 这和任务 5 的 `kit.chevron` 是两回事，不要合并。`chevron` 是给定尖点位置的真斜接，只用于重画的 `< > ^`；`strokes` 是给共享符号代码用的，要保住它们原来的外框。

- [ ] **Step 1: 写失败的测试**

```python
A, T, B = (0.0, 100.0), (100.0, 0.0), (0.0, -100.0)

def test_default_strokes_equals_soft_capsules():
    g1, g2 = GlyphCanvas(600), GlyphCanvas(600)
    g1.capsule(A, T, 20, cap="soft"); g1.capsule(B, T, 20, cap="soft")
    g2.strokes([(A, T), (B, T)], 20)
    assert g1.contours == g2.contours

def test_mitre_chevron():
    g = GlyphCanvas(600)
    with pen_style(CARVED):
        g.strokes([(A, T), (B, T)], 20)
    assert len(g.contours) == 1 and all(c[0] in "MLZ" for c in g.contours[0])
    pts = [c[1] for c in g.contours[0] if c[0] in "ML"]
    assert len(pts) == 6
    x0, y0, x1, y1 = g.bounds()
    assert abs(x1 - 110.0) < 1e-6 and abs(x0) < 1e-6           # apex at T + r, free ends cut vertically through A and B
    assert sorted((round(x, 6), round(y, 6)) for x, y in pts) == sorted((round(x, 6), round(-y, 6)) for x, y in pts)
    assert sum(1 for x, _ in pts if abs(x) < 1e-6) == 4          # two points per arm on the cut

def test_mitre_closed_loops():
    d = [(-100.0, 0.0), (0.0, 60.0), (100.0, 0.0), (0.0, -60.0)]
    g, t = GlyphCanvas(600), GlyphCanvas(600)
    with pen_style(CARVED):
        g.strokes([(d[i], d[(i + 1) % 4]) for i in range(4)], 20)
        t.strokes([(A, T), (B, T), (B, A)], 20)                   # a triangle given in mixed directions, as ligatures.py does
    assert len(g.contours) == 2 and len(t.contours) == 2
    assert tuple(round(v, 6) for v in g.bounds()) == (-110.0, -70.0, 110.0, 70.0)

def test_mitre_rejects_a_three_way_junction():
    with pen_style(CARVED), pytest.raises(ValueError):
        GlyphCanvas(600).strokes([(A, T), (B, T), ((200.0, 0.0), T)], 20)

def test_lozenge_dot_and_butt_cap():
    g = GlyphCanvas(600)
    with pen_style(CARVED):
        g.dot_oval(300, 66, r=64)
        assert drawing._cap_arc((0, 1), (0, -1), (1, 0), "soft") == [("L", (0, -1))]
    assert g.bounds() == pytest.approx((300 - 64 * 1.16, 66 - 64 * 1.30, 300 + 64 * 1.16, 66 + 64 * 1.30))
    assert all(c[0] in "MLZ" for c in g.contours[0])

def test_style_is_restored():
    with pytest.raises(RuntimeError):
        with pen_style(CARVED):
            raise RuntimeError
    assert current_pen_style() == SOFT
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_pen_style.py -q`，期望因名字不存在而失败**
- [ ] **Step 3: 在 `drawing.py` 里实现**
- [ ] **Step 4: 再跑，期望全过；跑“回归”**
- [ ] **Step 5: “存档 03”**

### Task 4: 共享符号模块的两处接缝

**Files:**
- Modify: `src/budapest/glyphs/ligatures.py`、`src/budapest/glyphs/latin_ext.py`
- Test: `tests/test_shared_seams.py`

**Interfaces:**
- Consumes: `GlyphCanvas.strokes`、`pen_style`、`CARVED`（任务 3）。
- Produces: 这两个模块在默认笔形下的输出与原来逐字节相同。在 `CARVED` 下，相接的笔画变成尖角斜接。`build_latin_ext_and_symbols(s, base_glyphs)` 在 `base_glyphs` 里有 `"dotlessi"` 或 `"germandbls"` 时直接用它，没有时照旧自己画。

改法一，相接的笔画：凡是相邻的几次 `g.capsule(..., cap="soft")` 调用，宽度相同并且有公共端点，就合成一次 `g.strokes([...], width)`。线段的先后顺序和每段的 `(p0, p1)` 顺序都照抄原来的调用。交叉而不共端点的（乘号的两笔）和单独的一笔不动。

- `ligatures.py` 的九处：`_arrow_head_right`、`_arrow_head_left`、`_lte`、`_gte`、`_diamond_op`（四段）、`_pipe_r`（三段）、`_pipe_l`（三段）、`_shr`、`_shl`（循环里每次一对）。
- `latin_ext.py` 的十四对，按现在的行号：46–47、49–50、380–381、436–437、443–444、467–468、474–475、481–482、488–489、495–496、497–498、505–506、513–514、515–516。

改法二，两个取用点（都在 `build_latin_ext_and_symbols` 里）：

- 第 246 行改成 `dotlessi = base_glyphs["dotlessi"] if "dotlessi" in base_glyphs else _build_dotless_i(base_glyphs, s)`。
- 第 308 行改成 `glyphs["germandbls"] = base_glyphs.get("germandbls", g)`。

- [ ] **Step 1: 写失败的测试**

```python
def _base(s):
    g = {}
    for build in (build_punctuation, build_uppercase, build_lowercase, build_digits):
        g.update(build(s))
    return g

def test_latin_ext_takes_dotlessi_and_germandbls_from_the_base_set():
    s = STYLES["Regular"]; base = _base(s)
    mark_i, mark_ss = GlyphCanvas(600), GlyphCanvas(600)
    mark_i.rect(250, 0, 350, 560); mark_ss.rect(100, 0, 500, 700)
    ext, cmap = build_latin_ext_and_symbols(s, {**base, "dotlessi": mark_i, "germandbls": mark_ss})
    assert ext["dotlessi"].contours == mark_i.contours and ext["germandbls"].contours == mark_ss.contours
    assert ext["iacute"].contours[0] == mark_i.contours[0]
    assert cmap[0x0131] == "dotlessi" and cmap[0x00DF] == "germandbls"
    plain, _ = build_latin_ext_and_symbols(s, base)
    assert plain["dotlessi"].contours != mark_i.contours and plain["germandbls"].contours != mark_ss.contours

def test_joined_strokes_become_one_mitred_shape_under_the_carved_pen():
    s = STYLES["Regular"]; base = _base(s)
    with pen_style(CARVED):
        ext, _ = build_latin_ext_and_symbols(s, base)
        liga = build_ligatures(s, {**base, **ext})
    shapes = [ext["guillemotleft"], liga["less_greater.liga"], liga["bar_greater.liga"]]
    assert [len(g.contours) for g in shapes] == [2, 2, 2]            # two chevrons; a ring; a ring.  Before: 4, 4, 3 separate bars
    assert all(cmd[0] in "MLZ" for g in shapes for c in g.contours for cmd in c)
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_shared_seams.py -q`，期望两条都失败**
- [ ] **Step 3: 改 `ligatures.py`，跑“回归”，期望通过**
- [ ] **Step 4: 改 `latin_ext.py`，跑“回归”，期望通过**

回归失败说明某一处的顺序抄错了，逐处回退定位。

- [ ] **Step 5: 跑 Step 2 的命令，期望全过；“存档 04”**

### Task 5: 碑帖的图元与不留折线的裁切

**Files:**
- Create: `src/budapest/beitie/__init__.py`、`src/budapest/beitie/kit.py`
- Test: `tests/test_kit.py`

**Interfaces:**
- Consumes: `drawing.GlyphCanvas`、`drawing.arc_to_cubics`。
- Produces（从 `$REF/src/tools2/kit.py` 移植；标“unchanged”的照搬）：

```python
def clip_contour(contour: Contour, a: float, b: float, c: float) -> Contour | None
    # exact clip of a closed M/L/C/Z contour to the half-plane a*x + b*y <= c: cubics are split (de Casteljau) where they cross,
    # each stretch outside is replaced by one straight "L" along the cut; None if nothing is left; the input object itself if nothing is cut
LEFT(x), RIGHT(x), BELOW(y), ABOVE(y), SIDE(p, q)             # plane helpers, unchanged
def stroke(g, segs, sv, sh, cuts=(), ts=1.0, te=1.0, span=0.22, caps=("butt", "butt"), flare=1.0) -> None
def arc(g, cx, cy, rx, ry, a0, a1, sv, sh, cuts=(), ts=1.0, te=1.0, span=0.16, flare=1.0) -> None
def shape(g, maker, cuts=()) -> None
ctrl_for, wedge, lerp_x, meet, Bar, beak                      # unchanged
def chevron(g, tip, end_a, end_b, t, cut_axis) -> None         # the draft's punct2._chevron, moved here unchanged
class Proportions:                                              # the draft's class P: same attributes, plus .flare
    def __init__(self, s: StyleConfig)
```

- 与试作稿的三处不同：
  - `_emit` 改成对每条轮廓依次用 `clip_contour` 施加各个裁切面，再 `g.contours.append(...)` 原样放回，孔还是孔。折线版的 `flatten` 和 `clip` 删掉。
  - 模块级的可变量 `FLARE` 删掉。`flare` 成为 `stroke` 和 `arc` 的参数：`ts`、`te` 大于 1 时按 `1 + (x − 1) × flare` 缩小。
  - `Proportions.flare` 是 Bold 0.45、其余 1.0。构造函数不再有副作用。

- [ ] **Step 1: 写失败的测试**

```python
def _circle():
    g = GlyphCanvas(600); g.oval(300, 300, 100, 100); return g.contours[0]
def _pts(c): return [p for cmd in c for p in cmd[1:]]
def _count(c, op): return sum(1 for cmd in c if cmd[0] == op)

def test_clip_through_contour_vertices_keeps_curves():
    out = clip_contour(_circle(), *LEFT(300))
    assert _count(out, "L") <= 1 and _count(out, "C") >= 2
    assert all(p[0] <= 300 + 1e-3 for p in _pts(out))
    assert abs(abs(_contour_signed_area(out)) - math.pi * 100 * 100 / 2) < 60

def test_clip_through_the_middle_of_segments():
    out = clip_contour(_circle(), *LEFT(380))
    assert _count(out, "L") <= 1 and _count(out, "C") >= 4 and max(p[0] for p in _pts(out)) <= 380 + 1e-3

def test_clip_inside_returns_same_object_and_outside_none():
    c = _circle()
    assert clip_contour(c, *LEFT(500)) is c and clip_contour(c, *LEFT(100)) is None

def test_cut_arc_has_no_polyline():
    g = GlyphCanvas(600)
    arc(g, 300, 280, 200, 280, 36, 326, 96, 62, cuts=[LEFT(498)])
    assert len(g.contours) == 1 and _count(g.contours[0], "L") <= 4 and _count(g.contours[0], "C") >= 4

def test_cut_keeps_holes():
    g = GlyphCanvas(600)
    shape(g, lambda t: t.ring(300, 300, 150, 150, 40), cuts=[LEFT(360)])
    areas = sorted(_contour_signed_area(c) for c in g.contours)
    assert len(areas) == 2 and areas[0] < 0 < areas[1]

def test_wedge_and_proportions():
    g = GlyphCanvas(600); wedge(g, 100, 196, 0, 56, 56, 64, 16)
    assert g.bounds() == (44, 0, 252, 64) and len(g.contours[0]) == 7                    # six points and the close
    r, b = Proportions(BEITIE_STYLES["Regular"]), Proportions(BEITIE_STYLES["Bold"])
    assert (r.SL, r.SR, r.OL, r.OR, r.CL, r.CR, r.COL, r.COR) == (98, 502, 76, 524, 82, 518, 60, 540)
    assert (r.e, r.H, r.T, r.fr, r.dot, r.flare) == (56, 64, 16, 58, (66, 74), 1.0)
    assert (b.SL, b.OL, b.CL, b.COL, b.e, b.H, b.T, b.fr, b.dot, b.flare) == (80, 60, 66, 46, 44, 74, 20, 46, (80, 88), 0.45)
    assert (r.bt, r.bt2, r.hb, r.hv) == pytest.approx((96 * 0.64, 96 * 0.38, 62 * 0.98, 48))
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_kit.py -q`，期望因模块不存在而失败**
- [ ] **Step 3: 移植并实现 `kit.py`**

`clip_contour` 逐段处理。对每条三次曲线，在 32 个等分点上找 `a*x + b*y - c` 变号的区间，二分到 1e-9，在这些参数处用 de Casteljau 切开，保留内侧的各段。值为 0 的点算在内侧。离开和重新进入裁切面的两点之间用一条 `"L"` 连上；长度为零的 `"L"` 不输出。

- [ ] **Step 4: 再跑，期望全过；跑“回归”；“存档 05”**

### Task 6: 字形原样移植，装配成能构建的成员

**Files:**
- Create: `src/budapest/beitie/lowercase.py`、`uppercase.py`、`digits.py`、`punctuation.py`、`italic.py`、`assemble.py`、`scripts/render_zoom.py`
- Modify: `src/budapest/builder.py`、`src/budapest/features.py`、`tests/helpers.py`、`tests/conftest.py`
- Test: `tests/test_beitie_build.py`

**Interfaces:**
- Consumes: `kit`（任务 5）、`pen_style`、`CARVED`、`CARVED_ITALIC`（任务 3）、`BEITIE_STYLES`、`MEMBERS`（任务 2）、任务 4 的两处接缝。
- Produces:

```python
# beitie/lowercase.py | uppercase.py | digits.py | punctuation.py      ported from $REF/src/tools2/lower2.py, upper2.py, digits2.py, punct2.py
def build_lowercase(s: StyleConfig) -> dict[str, GlyphCanvas]     # a-z and "g.ss03"
def build_uppercase(s: StyleConfig) -> dict[str, GlyphCanvas]     # A-Z
def build_digits(s: StyleConfig) -> dict[str, GlyphCanvas]        # zero..nine, "zero.ss01", "zero.ss02"
def build_punctuation(s: StyleConfig) -> dict[str, GlyphCanvas]   # upright only: glyphs.punctuation.build_punctuation(s), then the Beitie overrides
# beitie/italic.py
def build_italic_lowercase(s) -> dict[str, GlyphCanvas]           # glyphs.italic_lower.build_italic_lowercase(s) with b, h, k, l replaced
                                                                   # (the four drawings come from $REF/src/tools/spike_overlay.py::italic_ascenders)
def build_italic_uppercase(s) -> dict[str, GlyphCanvas]           # line for line what glyphs/italic_upper.py does, but from the Beitie build_uppercase
def build_italic_digits(s) -> dict[str, GlyphCanvas]              # same, from the Beitie build_digits
# beitie/assemble.py
def assemble_beitie_glyphs(s: StyleConfig) -> tuple[dict[str, GlyphCanvas], dict[int, str]]
# features.py
def generate_fea(design: str = "original") -> str                # only difference for "beitie": the ss02 name is "Round-Dot Zero"
# tests/helpers.py
def shape(path: Path, text: str, features: dict[str, bool] | None = None) -> list[str]    # glyph names after HarfBuzz shaping (uharfbuzz)
# tests/conftest.py
@pytest.fixture(scope="session")
def beitie_lite(tmp_path_factory) -> dict[str, Path]              # build_lite("beitie", ...)
# scripts/render_zoom.py        the proofing tool used from here on
#   --ttf PATH (repeatable, one block per font)  |  --member M [--style S] [--ttf-dir DIR]
#   --text LINE (repeatable; default "aces CGS 2569 &@")   --size N (default 280)   --features a,b (optional)   --out PATH
#   --out may be left out only with --member beitie; it then writes specimen/renders/beitie_hidpi_curves_zoom.png
#   --features without raqm: print the same hint as qa.py (task 8) and exit 2
```

- `assemble_beitie_glyphs` 的顺序：
  1. 在 `pen_style(CARVED_ITALIC if s.is_italic else CARVED)` 里，按原版的先后（标点、大写、小写、数字）建四组基础字形，再调用共享的 `build_latin_ext_and_symbols(s, glyphs)` 和 `build_ligatures(s, glyphs)`。斜体的标点直接用原版的 `glyphs.italic_upper.build_italic_punctuation(s)`。
  2. 框线和 Powerline 在这个 `with` 之外、默认笔形下调用 `build_box_drawing_and_powerline(s)`。
  3. cmap 的拼法与 `builder.assemble_glyphs` 相同。
- `builder.assemble_glyphs` 的开头加分派：`s.design == "beitie"` 时返回 `assemble_beitie_glyphs(s)`，在函数内导入以免循环引用。函数其余部分一个字不动。
- `builder.build_font` 改两处：`generate_fea(s.design)`；`description` 在碑帖时是 `"Budapest Mono Beitie: a carved-roman monospace coding typeface with a written cursive italic and programming ligatures."`
- 移植时允许的改动只有这些：import 改为包内路径；`P(s)` 改为 `Proportions(s)`；每个构建函数开头用 `functools.partial` 把 `flare=p.flare` 绑到 `stroke` 和 `arc` 上，调用处不改；`punctuation.py` 不再替换 `_cap_arc`（笔形开关已经做了），`_chevron` 改用 `kit.chevron`。字形坐标一个都不改，修整留给任务 9 到 12。

- [ ] **Step 1: 写失败的测试**

```python
STYLE_KEYS = ["Regular", "Bold", "Italic", "BoldItalic"]

@pytest.mark.parametrize("key", STYLE_KEYS)
def test_same_glyph_set_and_cmap_as_original(beitie_lite, original_lite, key):
    b, o = TTFont(beitie_lite[key]), TTFont(original_lite[key])
    assert b.getGlyphOrder() == o.getGlyphOrder() and len(b.getGlyphOrder()) == 458
    assert b.getBestCmap() == o.getBestCmap()

@pytest.mark.parametrize("key", STYLE_KEYS)
def test_names(beitie_lite, original_lite, key):                                        # Review Focus 1
    n, s = TTFont(beitie_lite[key])["name"], BEITIE_STYLES[key]
    assert [n.getDebugName(i) for i in (1, 2, 5, 6)] == ["Budapest Mono Beitie", s.style_name, "Version 0.3.1", "BudapestMonoBeitie-" + key]
    assert n.getDebugName(4) == ("Budapest Mono Beitie" if key == "Regular" else "Budapest Mono Beitie " + s.style_name)
    assert all(n.getDebugName(i) is None for i in (16, 17, 21, 22))
    assert TTFont(original_lite[key])["name"].getDebugName(1) == "Budapest Mono"

@pytest.mark.parametrize("key", STYLE_KEYS)
def test_fixed_pitch_and_metrics(beitie_lite, key):
    f = TTFont(beitie_lite[key])
    assert f["post"].isFixedPitch == 1 and f["OS/2"].panose.bProportion == 9 and f["head"].flags == 3 and f["OS/2"].achVendID == "BDPT"
    assert {w for w, _ in f["hmtx"].metrics.values()} == {1200}
    assert (f["hhea"].ascent, f["hhea"].descent) == (1760, -480) and f["OS/2"].fsSelection & (1 << 7)

def test_fea_labels():
    assert generate_fea() == generate_fea("original") and '"Art Deco Diamond Zero"' in generate_fea()
    assert generate_fea("beitie") == generate_fea().replace("Art Deco Diamond Zero", "Round-Dot Zero")

@pytest.mark.parametrize("member", ["original", "beitie"])
@pytest.mark.parametrize("key", STYLE_KEYS)
def test_calt_and_stylistic_sets(request, member, key):                                 # spec acceptance 6: all 38 ligatures, ss01-ss03, zero
    path = request.getfixturevalue(member + "_lite")[key]
    char = {name: chr(cp) for cp, name in ASCII_CMAP.items()}
    for seq, target in LIGATURE_SEQUENCES:
        assert shape(path, "".join(char[n] for n in seq)) == ["LIG"] * (len(seq) - 1) + [target]
    assert shape(path, "0g") == ["zero", "g"]
    assert shape(path, "0", {"ss01": True}) == ["zero.ss01"] and shape(path, "0", {"zero": True}) == ["zero.ss01"]
    assert shape(path, "0", {"ss02": True}) == ["zero.ss02"] and shape(path, "g", {"ss03": True}) == ["g.ss03"]

def test_box_and_powerline_identical_to_original(beitie_lite, original_lite):
    b, o = TTFont(beitie_lite["Regular"])["glyf"], TTFont(original_lite["Regular"])["glyf"]
    assert all(b[n] == o[n] for n in ("uni2571", "uni2591", "uniE0B0"))

@pytest.mark.parametrize("key", ["Italic", "BoldItalic"])
def test_italic_lowercase_overrides_exactly_bhkl(key):
    s = BEITIE_STYLES[key]
    with pen_style(CARVED_ITALIC):
        mine, base = beitie.italic.build_italic_lowercase(s), glyphs.italic_lower.build_italic_lowercase(s)
    assert set(mine) == set(base)
    assert {n for n in base if mine[n].contours != base[n].contours} == {"b", "h", "k", "l"}

@pytest.mark.parametrize("key", ["Italic", "BoldItalic"])
def test_italic_dots_are_lozenges(beitie_lite, key):
    glyf = TTFont(beitie_lite[key])["glyf"]
    for name in ("i", "j", "period", "colon"):
        coords, ends, flags = glyf[name].getCoordinates(glyf)
        starts = [0] + [e + 1 for e in ends[:-1]]
        assert any(e - s == 3 and all(flags[k] & 1 for k in range(s, e + 1)) for s, e in zip(starts, ends))     # a four-point polygon
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_beitie_build.py -q`，期望失败**
- [ ] **Step 3: 移植六个模块；改 `builder.py` 和 `features.py`；加 `shape` 和 `beitie_lite`；写 `render_zoom.py`**
- [ ] **Step 4: 再跑，期望全过；跑“回归”**
- [ ] **Step 5: 看一眼，确认移植没有走样**

```bash
SOURCE_DATE_EPOCH=1700000000 $PY tests/_lite_driver.py src "$OUT" beitie
$PY scripts/render_zoom.py --ttf "$REF/draft-fonts/BudapestMono-Regular.ttf" --ttf "$OUT/ttf/BudapestMonoBeitie-Regular.ttf" \
    --text "Hamburgefonstiv 0123456789" --text "fn carve(x: &str) -> u8 { <= != }" --size 46 --out specimen/renders/_beitie_port.png
```

用 Read 工具看图。期望：上下两块的字形相同，只有连字箭头和 `<=` 从圆头变成了尖角。

- [ ] **Step 6: “存档 06”**

### Task 7: 并入中文和图标

**Files:**
- Modify: `src/budapest/merger.py`、`tests/helpers.py`
- Test: `tests/test_merger_beitie.py`

**Interfaces:**
- Consumes: `beitie_lite` 夹具、`donors/`（任务 1）。
- Produces:

```python
class DonorNotFound(FileNotFoundError): ...
BEITIE_DONORS: dict[str, tuple[str, tuple[str, ...]]] = {             # role -> (environment variable, file names to look for)
    "song_regular": ("BUDAPEST_SONG_REGULAR", ("SourceHanSerifSC-SemiBold.otf",)),
    "song_bold":    ("BUDAPEST_SONG_BOLD",    ("SourceHanSerifSC-Bold.otf",)),
    "kai_regular":  ("BUDAPEST_KAI_REGULAR",  ("LXGWWenKai-Regular.ttf",)),
    "kai_bold":     ("BUDAPEST_KAI_BOLD",     ("LXGWWenKai-Medium.ttf",)),
    "nf_regular":   ("BUDAPEST_NF_REGULAR",   ("JetBrainsMonoNerdFontMono-Regular.ttf", "SymbolsNerdFontMono-Regular.ttf")),
    "nf_bold":      ("BUDAPEST_NF_BOLD",      ("JetBrainsMonoNerdFontMono-Bold.ttf", "JetBrainsMonoNerdFontMono-Regular.ttf")),
}
def find_donor(env_var: str, filenames: Sequence[str], search_dirs: Sequence[Path] | None = None) -> Path     # raises DonorNotFound
def resolve_beitie_donors(search_dirs: Sequence[Path] | None = None) -> dict[str, Path]
    # raises one DonorNotFound that names every missing role, its file name, its environment variable and the donors/ folder
def check_donors(member: str) -> None
    # "beitie": resolve_beitie_donors().  "original": DEFAULT_NF_REGULAR, DEFAULT_NF_BOLD, DEFAULT_NOTO_SANS_REG, DEFAULT_NOTO_SANS_BOLD and
    # DEFAULT_UKAI must exist; otherwise one DonorNotFound naming each missing path with its variable
    # (BUDAPEST_NF_REGULAR, BUDAPEST_NF_BOLD, BUDAPEST_NOTO_MEDIUM, BUDAPEST_NOTO_BOLD, BUDAPEST_UKAI).  Reads only; writes nothing.
def inject_cjk_beitie(font: TTFont, s: StyleConfig, song_path: Path, kai_path: Path | None, only: Iterable[int] | None = None) -> int
def build_variant(...)          # signature unchanged; when s.design == "beitie" it runs the Beitie path, everything else is untouched
# tests/helpers.py
needs_donors = pytest.mark.skipif(...)       # skips when resolve_beitie_donors() raises
```

- `find_donor` 的查找顺序：环境变量；`<仓库根>/donors/`；`%LOCALAPPDATA%\Microsoft\Windows\Fonts`；`%WINDIR%\Fonts`；`~/.local/share/fonts`；`~/Library/Fonts`。传了 `search_dirs` 就只查环境变量和这些目录。
- `inject_cjk_beitie`：
  - 候选码位与原版同法：宋体 cmap 里落在 `CJK_PUNCT_RANGES + CJK_IDEOGRAPH_RANGES`、且字体里还没有的码位。`only` 不为空时再与它取交集。完整构建时是 21,907 个，比原版多 16 个（U+9FF0–9FFF）。
  - 宋体的矩阵：缩放 2.04，`dx = (2400 − 1000 × 2.04) / 2`，`dy = 640 − 382 × 2.04`，不倾斜，`is_cff=True`。
  - `kai_path` 不为空（两个斜体）时，楷体 cmap 里有的码位用楷体：缩放 2.06，`dx = (2400 − 1000 × 2.06) / 2`，`dy = 628 − 352 × 2.06`，倾斜 `sh = tan(5°)`，矩阵 `(sc, 0, sh*sc, sc, dx + sh*(dy − 640), dy)`，`is_cff=False`。楷体没有的码位回退到宋体的矩阵。
  - 字形命名、`hmtx`（宽 2400）、OS/2 的 CJK 位和 `post` 3.0 的处理与 `inject_cjk` 相同。
- 碑帖路径的 donor 取法：Regular 用 `song_regular`；Bold 用 `song_bold`；Italic 用 `song_regular` 加 `kai_regular`；Bold Italic 用 `song_bold` 加 `kai_bold`。图标按粗细取 `nf_regular` 或 `nf_bold`，传给现有的 `inject_nerd_font(font, s, nf_ttf_path)`。
- name 表：`_update_names` 加一个 `copyright: str | None = None` 参数，默认行为不变。碑帖传 `"Copyright (c) 2026 Budapest Mono Authors. Includes SIL OFL Nerd Fonts, Source Han Serif & LXGW WenKai CJK."`，描述是 `"Budapest Mono Beitie: carved-roman coding font with written cursive italic, 2:1 Chinese CJK (Source Han Serif SC + LXGW WenKai italic), Nerd Font v3 icons."`
- 碑帖路径每并入一个 donor，打印它的文件名、name ID 5 和 SHA-256。
- 原版的 donor 查找、变换参数和输出不动。`check_donors("original")` 只是在构建前读一下那五个路径是否存在。

- [ ] **Step 1: 写失败的测试**

```python
def test_find_donor_order(tmp_path, monkeypatch):
    (tmp_path / "d").mkdir(); f = tmp_path / "d" / "X.ttf"; f.write_bytes(b"0")
    monkeypatch.delenv("BUDAPEST_X", raising=False)
    assert find_donor("BUDAPEST_X", ["X.ttf"], [tmp_path / "d"]) == f
    g = tmp_path / "Y.ttf"; g.write_bytes(b"0"); monkeypatch.setenv("BUDAPEST_X", str(g))
    assert find_donor("BUDAPEST_X", ["X.ttf"], [tmp_path / "d"]) == g

def test_resolve_reports_all_missing(tmp_path, monkeypatch):                            # Review Focus 3
    for env, _ in BEITIE_DONORS.values(): monkeypatch.delenv(env, raising=False)
    with pytest.raises(DonorNotFound) as e:
        resolve_beitie_donors([tmp_path])
    assert all(env in str(e.value) for env, _ in BEITIE_DONORS.values()) and "donors" in str(e.value)

def test_check_original_donors(monkeypatch):                                            # Review Focus 3
    monkeypatch.setattr(merger, "DEFAULT_UKAI", Path("Z:/nowhere/ukai.ttc"))
    with pytest.raises(DonorNotFound) as e:
        check_donors("original")
    assert "BUDAPEST_UKAI" in str(e.value) and "ukai.ttc" in str(e.value)

SAMPLE = [0x5E16, 0x8FBE, 0x4F69, 0x65AF, 0xFF0C, 0x3002, 0x3031]         # 帖 达 佩 斯 ， 。 and a mark the Kaiti donor lacks

def _exact_bounds(font, cp):                                               # true outline bounds; glyf xMin/xMax also count control points
    gs = font.getGlyphSet(); pen = BoundsPen(gs); gs[font.getBestCmap()[cp]].draw(pen); return pen.bounds

@needs_donors
@pytest.mark.parametrize("key", ["Regular", "Bold", "Italic", "BoldItalic"])
def test_inject_sample(beitie_lite, key):                                               # Review Focus 5
    s = BEITIE_STYLES[key]; d = resolve_beitie_donors(); f = TTFont(beitie_lite[key])
    song = d["song_bold" if s.is_bold else "song_regular"]
    kai = d["kai_bold" if s.is_bold else "kai_regular"] if s.is_italic else None
    assert inject_cjk_beitie(f, s, song, kai, only=SAMPLE) == len(SAMPLE)
    cm = f.getBestCmap()
    assert all(f["hmtx"][cm[cp]][0] == 2400 for cp in SAMPLE)
    for cp in SAMPLE[:4]:                                                               # ideographs stay inside the double cell
        x0, y0, x1, y1 = _exact_bounds(f, cp)
        assert 0 <= x0 and x1 <= 2400 and -480 <= y0 and y1 <= 1760

@needs_donors
def test_italic_uses_kaiti_and_falls_back_to_song(beitie_lite):                         # Review Focus 5
    d = resolve_beitie_donors(); out = {}
    for key, kai in (("Regular", None), ("Italic", d["kai_regular"])):
        f = TTFont(beitie_lite[key]); inject_cjk_beitie(f, BEITIE_STYLES[key], d["song_regular"], kai, only=[0x5E16, 0x3031])
        out[key] = f
    r, i = out["Regular"], out["Italic"]
    assert r["glyf"][r.getBestCmap()[0x5E16]] != i["glyf"][i.getBestCmap()[0x5E16]]      # Song against Kaiti
    assert r["glyf"][r.getBestCmap()[0x3031]] == i["glyf"][i.getBestCmap()[0x3031]]      # the fallback is the same Song glyph, not slanted
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_merger_beitie.py -q`，期望失败**
- [ ] **Step 3: 在 `merger.py` 里实现**
- [ ] **Step 4: 再跑，期望全过，没有 skip；跑“回归”；“存档 07”**

### Task 8: 构建脚本和 QA 脚本的成员开关，QA 的新检查

**Files:**
- Modify: `scripts/build.py`、`scripts/qa.py`、`tests/helpers.py`
- Test: `tests/test_cli.py`、`tests/test_qa_checks.py`

**Interfaces:**
- Consumes: `MEMBERS`（任务 2）、`merger.check_donors`、`DonorNotFound`（任务 7）。
- Produces:

```python
# scripts/build.py
def main(argv: list[str] | None = None) -> None
#   --member {original,beitie,all} (default all)   --out-dir PATH (default ROOT/dist)   --lite and --styles as before
#   writes <out>/ttf/<postscript_name>.ttf and <out>/woff2/<postscript_name>.woff2; ps_prefix for build_variant = postscript_name.split("-")[0]
#   without --lite: calls budapest.merger.check_donors(member) (through the module, so tests can replace it) for every selected member
#   before creating or writing anything; on DonorNotFound prints its message and
#   "use --member original or --member beitie to build one member", then exits with status 2
# scripts/qa.py
def latin_glyph_names(font: TTFont) -> list[str]      # unencoded glyphs, and glyphs with a code point outside NERD_FONT_RANGES + CJK_PUNCT_RANGES + CJK_IDEOGRAPH_RANGES
def facet_runs(font: TTFont, names: Iterable[str], max_seg: float = 30.0, min_turn: float = 0.1, max_turn: float = 25.0, min_run: int = 4) -> list[str]
def cell_overflow(font: TTFont, names: Iterable[str], advance: int = 1200) -> list[str]      # names with xMin < 0 or xMax > advance
def italic_overflow(font: TTFont) -> tuple[float, float]       # worst left and right overflow of A-Z and 0-9, design units, each >= 0
def audit_font(ttf_path: Path, expected_adv: int = 1200, member: str = "original") -> list[str]
def main(argv: list[str] | None = None) -> None                # --member {original,beitie,all} (default all)   --ttf-dir PATH (default ROOT/dist/ttf)
# tests/helpers.py
def one_glyph_font(draw: Callable[[TTGlyphPen], None]) -> TTFont      # a minimal 2000-UPM font whose only glyph "x" (U+0078, advance 1200) is what draw() draws
needs_raqm = pytest.mark.skipif(...)                                  # skips when PIL.features.check("raqm") is false
```

- `facet_runs`：在一条轮廓里，连续至少 `min_run` 条直线段（两端都是线上点），每条都短于 `max_seg` 字体单位，相邻两段的转角都在 `min_turn` 到 `max_turn` 度之间并且转向相同，就算命中，返回这个字形的名字。复合字形跳过。这组阈值已在本机标定过：原版成品四个样式零命中，试作稿正好命中六个被“切一刀”的字母和由它们合成的字形。
- `audit_font` 的新增部分，现有检查一行不动：
  - 对 `latin_glyph_names(font)` 跑 `facet_runs`，两个成员都查。有命中就报 `Polyline facets (flattened curves): <前 8 个名字>`。
  - `member == "beitie"` 且文件名不含 `Italic` 时，对 U+0021–007E 经 cmap 取到的字形跑 `cell_overflow`。有命中就报 `Glyphs outside the cell: <名字>`。
- `qa.main`：
  - 先调用 `PIL.features.check("raqm")`（经模块调用，测试要替换它）。没有就打印 `Pillow has no raqm (HarfBuzz) support. On Windows put a fribidi DLL on PATH, for example C:\Program Files\FontForgeBuilds\bin` 并以 2 退出。
  - 按成员取样式和文件名。斜体字体的 `[PASS]` 行末尾加上 `| italic overflow L=<左> R=<右>`。

- [ ] **Step 1: 写失败的测试**

```python
def _poly(pts):
    def draw(pen):
        pen.moveTo(pts[0]); [pen.lineTo(p) for p in pts[1:]]; pen.closePath()
    return draw

def test_facets_flag_a_polygon_circle_only():
    ring = [(600 + 100 * math.cos(2 * math.pi * i / 24), 600 + 100 * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    assert facet_runs(one_glyph_font(_poly(ring)), ["x"]) == ["x"]
    assert facet_runs(one_glyph_font(_poly([(88, 0), (504, 0), (504, 32), (392, 128), (200, 128), (88, 32)])), ["x"]) == []     # a wedge serif
    def quad_circle(pen):
        pen.moveTo((1000, 600)); pen.qCurveTo((1000, 1000), (600, 1000)); pen.qCurveTo((200, 1000), (200, 600))
        pen.qCurveTo((200, 200), (600, 200)); pen.qCurveTo((1000, 200), (1000, 600)); pen.closePath()
    assert facet_runs(one_glyph_font(quad_circle), ["x"]) == []

def test_cell_overflow_and_italic_overflow(beitie_lite):
    assert cell_overflow(one_glyph_font(_poly([(-10, 0), (300, 0), (300, 300)])), ["x"]) == ["x"]
    assert cell_overflow(one_glyph_font(_poly([(0, 0), (1200, 0), (600, 300)])), ["x"]) == []
    left, right = italic_overflow(TTFont(beitie_lite["Italic"]))
    assert left >= 0 and right > 0

def test_latin_glyph_names_on_a_shipped_font():
    assert len(qa.latin_glyph_names(TTFont(ROOT / "dist" / "ttf" / "BudapestMono-Regular.ttf"))) == 449     # 458 minus nine native Powerline glyphs

@needs_raqm
def test_shipped_originals_still_pass():
    for name in ("Regular", "Bold", "Italic", "BoldItalic"):
        assert qa.audit_font(ROOT / "dist" / "ttf" / f"BudapestMono-{name}.ttf") == []

def test_qa_reports_missing_raqm(monkeypatch, capsys):                                  # Review Focus 4
    monkeypatch.setattr("PIL.features.check", lambda name: False)
    with pytest.raises(SystemExit) as e:
        qa.main(["--member", "original"])
    assert e.value.code == 2 and "raqm" in capsys.readouterr().out

def _dist_snapshot():
    return {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in (ROOT / "dist").rglob("*") if p.is_file()}

def test_out_dir_leaves_dist_alone(tmp_path):                                           # Review Focus 2
    before = _dist_snapshot()
    build.main(["--member", "beitie", "--lite", "--styles", "Regular", "--out-dir", str(tmp_path)])
    assert (tmp_path / "ttf" / "BudapestMonoBeitie-Regular.ttf").exists() and (tmp_path / "woff2" / "BudapestMonoBeitie-Regular.woff2").exists()
    assert _dist_snapshot() == before

def test_missing_donors_stop_before_writing(tmp_path, monkeypatch):                     # Review Focus 3
    def boom(member): raise DonorNotFound("BUDAPEST_SONG_REGULAR: SourceHanSerifSC-SemiBold.otf not found")
    monkeypatch.setattr("budapest.merger.check_donors", boom)
    with pytest.raises(SystemExit) as e:
        build.main(["--member", "all", "--out-dir", str(tmp_path / "o")])
    assert e.value.code == 2 and not (tmp_path / "o").exists()
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_cli.py tests/test_qa_checks.py -q`，期望失败**
- [ ] **Step 3: 实现 `build.py` 和 `qa.py` 的改动**
- [ ] **Step 4: 再跑，期望全过；跑“回归”和“成品”**
- [ ] **Step 5: 第一次完整构建，写到仓库外**

```bash
$PY scripts/qa.py --member original                          # 期望：4 行 [PASS]
$PY scripts/build.py --member beitie --out-dir "$OUT"        # 期望：4 行 [OK] BudapestMonoBeitie-… | 32746 glyphs (+10381 NF +21907 CJK)
$PY scripts/qa.py --member beitie --ttf-dir "$OUT/ttf"
```

最后一条此时应当是：两个斜体 `[PASS]`；Regular 只失败在留白一项（`a m w A B D E H K M N P R U V W Y`）；Bold 失败在留白（`a k m w B H K M N R U V W`）和出格（`K R k $ & @ ~`）。出现别的报错，尤其是折线面，先回任务 5 到 7 修掉再往下走。字形数比原版多 16 个，是宋体多带的 U+9FF0–9FFF。

- [ ] **Step 6: 扫一遍中文有没有越出两格（Review Focus 5）**

成品的 `glyf` 外框把控制点也算在内，所以这里按真实轮廓量：

```bash
$PY - "$OUT/ttf" <<'EOF'
import sys; sys.path.insert(0, "src")
from fontTools.pens.boundsPen import BoundsPen; from fontTools.ttLib import TTFont
from budapest.merger import CJK_IDEOGRAPH_RANGES as IDEO, CJK_PUNCT_RANGES as PUNCT
inr = lambda cp, rr: any(a <= cp <= b for a, b in rr)
for k in ("Regular", "Bold", "Italic", "BoldItalic"):
    f = TTFont(f"{sys.argv[1]}/BudapestMonoBeitie-{k}.ttf"); gs = f.getGlyphSet(); out = {True: [], False: []}
    for cp, n in sorted(f.getBestCmap().items()):
        if inr(cp, IDEO + PUNCT):
            p = BoundsPen(gs); gs[n].draw(p); b = p.bounds
            if b and (b[0] < 0 or b[2] > 2400 or b[1] < -480 or b[3] > 1760):
                out[inr(cp, IDEO)].append(f"{cp:04X}")
    print(k, len(f.getGlyphOrder()), "glyphs | ideographs outside:", len(out[True]), out[True][:8], "| other marks outside:", " ".join(out[False]))
EOF
$PY scripts/render_zoom.py --ttf "$OUT/ttf/BudapestMonoBeitie-Regular.ttf" --ttf "$OUT/ttf/BudapestMonoBeitie-BoldItalic.ttf" \
    --text "carve 碑帖 = 刻与写，0123；" --size 64 --out specimen/renders/_beitie_cjk.png
```

期望：每个样式 32746 个字形，`ideographs outside: 0`。其余记号里越格的，应当和原版成品同类：原版是 `302A 302B 302C 302D 3031 3032 3099 309A FF1B FF31 FF3E FF40 FF47 FF4A FF50 FF51 FF59`（组合记号、竖排重复号、全角字母的降部）。多出来的逐个说明。有汉字越格，就把楷体的缩放在 2.02 到 2.10 之间下调后重跑。再用 Read 工具看图：正体配的是宋体，粗斜体配的是倾斜的楷体，中文占两格，和拉丁的重心对齐。

- [ ] **Step 7: “存档 08”**

### Task 9: 正体小写的重新排位与修整

**Files:**
- Modify: `src/budapest/beitie/lowercase.py`、`tests/helpers.py`
- Test: `tests/test_beitie_glyphs.py`（新建）

**Interfaces:**
- Produces（`tests/helpers.py`，任务 10 到 12 复用）：`sb(font: TTFont, ch: str) -> tuple[float, float]` 是字符 `ch` 的左右留白，`width(font, ch) -> float` 是外框宽，都按 cmap 取字形，单位是设计单位（字体单位除以 2）。

要修的（左|右）：Regular 的 `m(26|26) w(22|22) a(95.5|42)`；Bold 的 `k(34|−0.5) m(14|14) w(10|10) a(80.5|36)`；`j` 总宽 304，要到 340 以上；Bold 的 `a`、`s` 外扩末端的小豁口。

修法的优先顺序：先缩短出问题一侧的衬线或尾巴，最多缩到原伸出量的 0.7 倍；不够再把这一侧的笔画向内收。竖画尽量留在原来的位置（小写竖画外缘 98 / 80）。`a` 靠把碗的左缘外移和缩短右脚来配平。`j` 靠加长顶部小旗和左钩来加宽。签名字形不许丢。

- [ ] **Step 1: 写失败的测试**

```python
LOWER = "abcdefghijklmnopqrstuvwxyz"

@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_lower_sidebearings(beitie_lite, key):
    f, low = TTFont(beitie_lite[key]), (24 if key == "Bold" else 30)
    bad = [ch for ch in LOWER if min(sb(f, ch)) < low or abs(sb(f, ch)[0] - sb(f, ch)[1]) > 36]
    assert bad == []

@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_lower_rhythm(beitie_lite, key):
    f = TTFont(beitie_lite[key])
    assert all(width(f, ch) >= 380 for ch in "iltfr") and width(f, "j") >= 340
    assert 0.85 <= width(f, "g") / width(f, "a") <= 1.20
    assert facet_runs(f, list(LOWER) + ["g.ss03"]) == []
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_beitie_glyphs.py -q`，期望 `bad` 正是上面列的字母，`j` 的宽度不够**
- [ ] **Step 3: 按修法改 `lowercase.py`，直到测试全过**
- [ ] **Step 4: 看图验收**

```bash
$PY scripts/build.py --member beitie --lite --out-dir "$OUT"
$PY scripts/render_zoom.py --ttf "$OUT/ttf/BudapestMonoBeitie-Regular.ttf" --ttf "$OUT/ttf/BudapestMonoBeitie-Bold.ttf" \
    --text "abcdefghijklm" --text "nopqrstuvwxyz" --size 200 --out specimen/renders/_beitie_lower.png
$PY scripts/render_zoom.py --ttf "$REF/draft-fonts/BudapestMono-Regular.ttf" --ttf "$OUT/ttf/BudapestMonoBeitie-Regular.ttf" \
    --text "minimum jam walk away" --text "stiffly quartz jigsaw" --size 46 --out specimen/renders/_beitie_lower_words.png
```

用 Read 工具看两张图。通过的条件：`l` 的右尾和刀片小旗、`t` 的斜切顶、`y` 的直尾平脚、眼镜形 `g` 的刀片耳、双层 `a` 都在；Bold 的 `a`、`s` 末端没有豁口；词里没有假空格；与试作稿并排时整体灰度相近。

- [ ] **Step 5: 跑“回归”；“存档 09”**

### Task 10: 正体大写的重新排位与修整

**Files:**
- Modify: `src/budapest/beitie/uppercase.py`
- Test: `tests/test_beitie_glyphs.py`

**Interfaces:**
- Consumes: 任务 9 的 `sb`、`width`。

要修的（左|右）：

- Regular：`A(28|28) D(28|66) H(26|26) K(26|20) M(26|26) N(26|31.5) R(30|20) U(26|26) V(22|22) W(12|12) Y(26|26)`，以及左右不平的 `B(32|82) D(28|66) E(40|86) P(34|76)`。
- Bold：`H(22|22) K(22|−14.5) M(16|16) N(22|26.5) R(26|−14.5) U(22|22) V(22|22) W(4|4)`，以及 `B(28|66)`。

修法同任务 9。大写竖画外缘 82 / 66。`B D E P` 这类竖画在左的字母整体右移或加长右侧，使左右之差不超过 36。`K`、`R` 的腿收回格内，楔形脚保留。`W` 先把外侧两根斜画向内收，再缩顶部衬线。

- [ ] **Step 1: 加失败的测试**

```python
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_upper_sidebearings(beitie_lite, key):
    f, low = TTFont(beitie_lite[key]), (24 if key == "Bold" else 30)
    bad = [ch for ch in UPPER if min(sb(f, ch)) < low or abs(sb(f, ch)[0] - sb(f, ch)[1]) > 36]
    assert bad == [] and width(f, "I") >= 380 and facet_runs(f, list(UPPER)) == []
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_beitie_glyphs.py -q -k upper`，期望 `bad` 正是上面列的字母**
- [ ] **Step 3: 改 `uppercase.py`，直到测试全过**
- [ ] **Step 4: 看图验收**

命令同任务 9 的 Step 4，文字换成 `--text "ABCDEFGHIJKLM" --text "NOPQRSTUVWXYZ"` 和 `--text "HAMBURG WAVY KRAKOW" --text "QUIZ BDEP MNUV"`，输出 `_beitie_upper.png`、`_beitie_upper_words.png`。通过的条件：`I` 的两侧刀片、带喙的 `E F T Z L`、刀片尾的 `Q`、直腿楔脚的 `R K` 都在；`H O H O` 的节奏均匀；`W`、`M` 不显得被挤扁。

- [ ] **Step 5: 跑“回归”；“存档 10”**

### Task 11: 数字与正体标点

**Files:**
- Modify: `src/budapest/beitie/digits.py`、`src/budapest/beitie/punctuation.py`
- Test: `tests/test_beitie_glyphs.py`

**Interfaces:**
- Consumes: 任务 9 的 `sb`、`width`；`qa.cell_overflow`、`qa.facet_runs`（任务 8）。
- Produces: `beitie.punctuation.build_punctuation` 的最后一步是“收进格内”：任何标点的外框若越出 [4, 596]，就以格子中心为原点横向缩放，使越出最多的一侧正好落在 4 或 596 上（`g.scale(sx, 1.0, s.cx, 0.0)`）。Regular 里没有标点会触发；Bold 里触发的是 `$ & @ ~`，它们在原版粗体里就略微出格。

- [ ] **Step 1: 加失败的测试**

```python
@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_digits(beitie_lite, key):
    f, low = TTFont(beitie_lite[key]), (24 if key == "Bold" else 30)
    bad = [ch for ch in "0123456789" if min(sb(f, ch)) < low or abs(sb(f, ch)[0] - sb(f, ch)[1]) > 36]
    assert bad == [] and width(f, "1") >= 380
    g = f["glyf"]
    assert g["zero"] != g["zero.ss01"] and g["zero"] != g["zero.ss02"] and g["zero.ss01"] != g["zero.ss02"]

@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_ascii_stays_in_cell_and_has_no_facets(beitie_lite, key):
    f = TTFont(beitie_lite[key]); cm = f.getBestCmap()
    names = [cm[cp] for cp in range(0x21, 0x7F)]
    assert cell_overflow(f, names) == [] and facet_runs(f, names + ["zero.ss01", "zero.ss02", "g.ss03"]) == []
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_beitie_glyphs.py -q -k "digits or ascii"`，期望 Bold 因 `$ & @ ~` 出格而失败；数字若有留白不合规的一并记下**
- [ ] **Step 3: 实现“收进格内”，修数字，直到测试全过**
- [ ] **Step 4: 看图验收**

```bash
$PY scripts/build.py --member beitie --lite --out-dir "$OUT"
R="$OUT/ttf/BudapestMonoBeitie-Regular.ttf"; B="$OUT/ttf/BudapestMonoBeitie-Bold.ttf"
$PY scripts/render_zoom.py --ttf "$R" --ttf "$B" --text "0123456789" --text "0O 1lI 5S 2Z 8B" --size 200 --out specimen/renders/_beitie_digits.png
$PY scripts/render_zoom.py --ttf "$R" --ttf "$B" --text "!\"#\$%&'()*+,-./:;<=>?@" --text "[\\]^_\`{|}~" --size 150 --out specimen/renders/_beitie_punct.png
for ft in ss01 ss02 zero; do $PY scripts/render_zoom.py --ttf "$R" --text "0000" --size 160 --features $ft --out specimen/renders/_beitie_zero_$ft.png; done
$PY scripts/render_zoom.py --ttf "$R" --text "0000" --size 160 --out specimen/renders/_beitie_zero_default.png
```

用 Read 工具看图。通过的条件：默认的零中心是菱形，`ss01` 和 `zero` 是斜线，`ss02` 是圆点；带鼻子和刀片底座的 `1`、平顶 `3`、带喙的 `7 2` 都在；标点的笔画末端全部平切，`< > ^` 是尖角，`*` 是六刀，引号是楔形，`` ` `` 是一刀；Bold 的 `$ & @ ~` 没有被压得变形。

- [ ] **Step 5: 跑整个 `tests/test_beitie_glyphs.py`，期望全过；跑“回归”；“存档 11”**

### Task 12: 扩展拉丁、符号、连字、框线，以及斜体复查

**Files:**
- Create: `src/budapest/beitie/extras.py`
- Modify: `src/budapest/beitie/assemble.py`、`src/budapest/beitie/lowercase.py`
- Test: `tests/test_beitie_extras.py`

**Interfaces:**
- Consumes: 任务 4 的两个取用点；`features.LIGATURE_SEQUENCES`。
- Produces:

```python
# beitie/lowercase.py
def dotless_i(s: StyleConfig) -> GlyphCanvas          # the upright Beitie i without its lozenge, in the same position; build_lowercase draws "i" as this plus the dot
# beitie/extras.py
def germandbls(s: StyleConfig) -> GlyphCanvas         # the upright Beitie sharp s
def is_bleed_target(name: str) -> bool                # from $REF/src/tools/spike_overlay.py::_is_bleed_target, unchanged
def bleed_box(g: GlyphCanvas, s: StyleConfig, bleed: float = 20.0) -> None      # from the same file, unchanged
```

- `assemble_beitie_glyphs` 加三处：
  1. 仅正体：调用 `build_latin_ext_and_symbols` 之前，往基础字形集里放 `glyphs["dotlessi"] = dotless_i(s)` 和 `glyphs["germandbls"] = germandbls(s)`。带重音的 i 因此自动建在碑帖的 i 上。
  2. 所有样式：对框线字形里 `is_bleed_target(name)` 为真的，调用 `bleed_box(g, s)`。
  3. 别的不加。重音、箭头、符号的平切和尖角来自笔形开关，不在这里逐个重画。
- `ß` 的设计：以原版 `latin_ext.py` 里 `ß` 的骨架为底。竖画外缘对齐 `Proportions.SL`，从基线直上到升部；顶部和 `f` 的钩是同一种画法，末端平切；右侧上下两个碗，接到竖画的地方按 0.58 收细；下碗末端在基线上方平切；竖画底部只在左侧加半个楔形脚。左右留白不小于 30（Bold 24）。

- [ ] **Step 1: 写失败的测试**

```python
def _coords(glyf, name): return list(glyf[name].getCoordinates(glyf)[0])

@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_accented_i_is_built_on_the_beitie_dotless_i(beitie_lite, key):
    glyf = TTFont(beitie_lite[key])["glyf"]
    base = _coords(glyf, "dotlessi")
    for name in ("igrave", "iacute", "icircumflex", "idieresis", "imacron"):
        assert _coords(glyf, name)[:len(base)] == base
    i = _coords(glyf, "i")
    assert i[:len(base)] == base and len(i) == len(base) + 4                 # i is the dotless i plus one lozenge

@pytest.mark.parametrize("key", ["Regular", "Bold"])
def test_sharp_s_and_whole_font(beitie_lite, key):
    f, low = TTFont(beitie_lite[key]), (24 if key == "Bold" else 30)
    assert min(sb(f, "ß")) >= low and min(sb(f, "ı")) >= low
    stem_edge = 80 if key == "Bold" else 98
    assert abs(sb(f, "ß")[0] - (stem_edge - (44 if key == "Bold" else 56))) <= 2        # stem at SL, half a wedge foot to its left
    assert facet_runs(f, f.getGlyphOrder()) == []

def test_upright_arrow_is_all_straight_edges_and_italic_is_not(beitie_lite):
    up, it = TTFont(beitie_lite["Regular"])["glyf"]["hyphen_greater.liga"], TTFont(beitie_lite["Italic"])["glyf"]["hyphen_greater.liga"]
    assert all(flag & 1 for flag in up.flags) and not all(flag & 1 for flag in it.flags)
    f = TTFont(beitie_lite["Regular"])
    assert all(f["hmtx"][target][0] == 1200 for _, target in LIGATURE_SEQUENCES)

@pytest.mark.parametrize("key", ["Regular", "Italic"])
def test_box_bleed(beitie_lite, original_lite, key):
    b, o = TTFont(beitie_lite[key])["glyf"], TTFont(original_lite[key])["glyf"]
    assert (b["uni2500"].xMin, b["uni2500"].xMax, b["uni2500"].yMin, b["uni2500"].yMax) == (-40, 1240, o["uni2500"].yMin, o["uni2500"].yMax)
    assert (b["uni2502"].yMin, b["uni2502"].yMax, b["uni2502"].xMin, b["uni2502"].xMax) == (-520, 1800, o["uni2502"].xMin, o["uni2502"].xMax)
    assert (b["uni2588"].xMin, b["uni2588"].yMin, b["uni2588"].xMax, b["uni2588"].yMax) == (-40, -520, 1240, 1800)
    assert all(b[n] == o[n] for n in ("uni2571", "uni2591", "uniE0B0"))
```

- [ ] **Step 2: 跑 `$PY -m pytest tests/test_beitie_extras.py -q`，期望失败在无点 i、`ß` 和框线上；箭头那条此时已经通过，留作钉子**
- [ ] **Step 3: 实现 `dotless_i`、`extras.py`，接进 `assemble.py`**
- [ ] **Step 4: 再跑，期望全过**
- [ ] **Step 5: 看图，把自动换形的符号逐个过一遍**

先完整构建一次（`$PY scripts/build.py --member beitie --out-dir "$OUT"`），然后各渲染一张，Regular 和 Bold 都要，字号 120，文件名 `_beitie_accents.png`、`_beitie_symbols.png`、`_beitie_liga.png`、`_beitie_box.png`：

- 带重音的字母：`ÁÉÍÓÖŐÚÜŰ áéíóöőúüű` 和 `ČŠŽ čšž ÂÊÎ âêî Ññ Çç Ąą ß ıìíîïī`
- 符号：`€§°·•–—…‘’“”«»` 和 `±×÷≠≤≥≈∞←→↑↓↔⇒⇔λπ ØøŁłĐđ`
- 连字：`-> <- => ~> --> <-- ==> <== <-> <=>`、`== === != !== <= >= <> |> <| >> <<`、`:= :: ::: && || ?? ?. ++ -- ** // /* */ <!-- .. ... ..=`
- 框线（字号 64）：`┌─┬─┐ ╔═╦═╗ ╭─╮`、`│ │ │ ║ ║ ║ │ │`、`└─┴─┘ ╚═╩═╝ ╰─╯ █▓▒░`，看相邻格子之间有没有发丝缝

通过的条件：没有哪个符号留着圆头或豁口；`^` 和 `ˇ` 是尖角；连字箭头是尖角、横杠平切；尖角没有刺出格子；框线无缝。哪个符号在平切之后变形了（最可能是弯引号 `‘ ’ “ ”` 和 `€`），就在 `extras.py` 里按碑帖的画法重画它，在 `assemble.py` 里于共享调用之后覆盖 `glyphs[name]`，同时给它补一条不出格的测试。

- [ ] **Step 6: 斜体复查**

```bash
I="$OUT/ttf/BudapestMonoBeitie-Italic.ttf"; BI="$OUT/ttf/BudapestMonoBeitie-BoldItalic.ttf"
$PY scripts/render_zoom.py --ttf "$I" --ttf "$BI" --text "ABCDEFGHIJKLM" --text "NOPQRSTUVWXYZ 0123456789" \
    --text "the quick brown fox jumps" --text "block hall kill bulk" --size 120 --out specimen/renders/_beitie_italic.png
$PY scripts/qa.py --member beitie --ttf-dir "$OUT/ttf"
```

用 Read 工具看图。通过的条件：`b h k l` 是入笔小喙加直竖，不再有圈；所有点是菱形；大写和数字是碑帖的倾斜版，在格子里看着居中，相邻大写不相撞；标点保持圆头。居中不合适，就只调 `beitie/italic.py` 里和原版相同的那两个偏移量（大写 `cx + 10`，数字 `cx + 6`）。QA 期望 4 行 `[PASS]`，两个斜体行末带 `italic overflow`，把这两组数值记下来，交付时告诉作者。

- [ ] **Step 7: 跑全部测试（`$PY -m pytest tests -q`）和“回归”；“存档 12”**

### Task 13: 成品构建、样张、静态页

**Files:**
- Modify: `scripts/render_specimen.py`、`scripts/render_cn_nf_specimen.py`、`specimen/index.html`
- Create: `specimen/beitie.html`、`specimen/renders/beitie_*.png`（五张）、`dist/ttf/BudapestMonoBeitie-*.ttf`、`dist/woff2/BudapestMonoBeitie-*.woff2`

**Interfaces:**
- Produces: 两个样张脚本都接受 `--member {original,beitie}`（默认 original）、`--ttf-dir`（默认 `dist/ttf`）、`--out-dir`（默认 `specimen/renders`）。字体文件名从 `MEMBERS[member]` 的 PostScript 名取。碑帖的输出文件名加前缀 `beitie_`。原版成员的输出与改动前逐字节相同。

- 碑帖的配色（替换脚本里原版的那组常量），取自效果页：纸 `#f3ecdf`，卡片 `#faf6ed`，墨 `#15120f`，正文 `#2b251e`，线 `#d6cab5`，次要文字 `#857a68`，强调色朱 `#b3372b`。暗色代码块的底用墨色，语法高亮沿用原版的那几种颜色。
- 碑帖的标题文字：`BUDAPEST MONO BEITIE`，副标题 `Carved Roman  ·  Written Cursive Italic  ·  600 em Fixed-Pitch`。样例文字与原版相同，方便两个成员并排比较。`ss02` 的标注改成圆点零。

- [ ] **Step 1: 把碑帖写进 `dist/`，确认原版没动**

```bash
$PY scripts/build.py --member beitie          # 期望 4 行 [OK]，每个 32746 glyphs
$PY scripts/qa.py                             # 期望 8 行 [PASS] 和 All QA checks passed!
git status --short dist                       # 期望：只多出八个 BudapestMonoBeitie-* 文件
```

然后跑“成品”，期望 8 行 OK。

- [ ] **Step 2: 给原版的样张留一份改动前的基线**

```bash
mkdir -p "$OUT/r_before" "$OUT/r_after"
git show HEAD:scripts/render_specimen.py > "$OUT/render_specimen_old.py" && git show HEAD:scripts/render_cn_nf_specimen.py > "$OUT/render_cn_nf_old.py"
```

把这两个旧脚本里的 `ROOT` 改成 `Path(r"D:\CODES\budapest_font")`，输出位置改到 `$OUT/r_before`，只改这两处，各跑一次。

- [ ] **Step 3: 改两个脚本，验证原版路径没变**

```bash
$PY scripts/render_specimen.py --out-dir "$OUT/r_after" && $PY scripts/render_cn_nf_specimen.py --out-dir "$OUT/r_after"
for f in specimen_overview specimen_code glyph_grid specimen_cn_nf; do cmp "$OUT/r_before/$f.png" "$OUT/r_after/$f.png" && echo "same $f"; done     # 期望 4 行 same
git status --short specimen/renders           # 期望：没有任何已跟踪的图片被改动
```

- [ ] **Step 4: 生成碑帖的五张图并逐张看**

```bash
$PY scripts/render_specimen.py --member beitie && $PY scripts/render_cn_nf_specimen.py --member beitie && $PY scripts/render_zoom.py --member beitie
```

用 Read 工具看五张图，对照 AGENTS.md 第 5 节和规格验收第 8 条：字形总表里形状和对齐正常；代码样张里 13 到 30 像素清楚、框线无缝；中文是两格宽，正体是宋体、斜体是楷体，图标都在；280 像素的放大图里没有折线面、蝴蝶结和接缝。再把 `beitie_specimen_overview.png` 与 `$REF/beitie-specimen.png` 对照，规格 6.2 的签名字形逐条核对。

- [ ] **Step 5: 写静态页**

`specimen/beitie.html` 以 `$REF/beitie-specimen.html` 为底，改四处：

1. 去掉 base64 内嵌的字体。每个样式写两条 `@font-face`：拉丁用 `../dist/woff2/BudapestMonoBeitie-<Style>.woff2`；中文用 `../dist/ttf/BudapestMonoBeitie-<Style>.ttf`，并加 `unicode-range: U+2E80-2EFF, U+3000-30FF, U+31C0-31EF, U+4E00-9FFF, U+F900-FAFF, U+FE10-FE1F, U+FE30-FE4F, U+FF01-FF60, U+FFE0-FFE6`。对照用的原版字体同样改成引用 `BudapestMono-<Style>`。
2. 标题和正文里的名字统一成 `Budapest Mono Beitie 碑帖`，说明它是 Budapest Mono 家族的第二个成员。
3. 斜体的中文说明改成霞鹜文楷。
4. 页尾的小字删掉“试作”“只能自用”这类已经不成立的话，换成 donor 的鸣谢。

在 `specimen/index.html` 的标题下面加一个指向 `beitie.html` 的链接，别的不动。

- [ ] **Step 6: 用无头浏览器截图检查页面**

```bash
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --no-first-run --hide-scrollbars \
  --user-data-dir="$(cygpath -w "$OUT/edge_prof")" --force-device-scale-factor=1.75 --window-size=1280,6000 --virtual-time-budget=4000 \
  --screenshot="$(cygpath -w "$OUT/beitie_page.png")" "file:///D:/CODES/budapest_font/specimen/beitie.html"
```

用 Read 工具分段看截图。通过的条件：四个样式用的是碑帖的字体而不是回退字体；中文显示为宋体和楷体；原版与碑帖的对比段落两边确实不同。只结束自己启动的 Edge 进程，确认没有残留。

- [ ] **Step 7: 跑“成品”；“存档 13”**

### Task 14: 文档与总验收

**Files:**
- Modify: `README.md`、`AGENTS.md`

- [ ] **Step 1: 改 `README.md`（英文）**

- 开头一句之后说明家族有两个成员：原版 Budapest Mono 和 Budapest Mono Beitie。
- “Family Files”表加四行 `BudapestMonoBeitie-*`，表前说明两个成员各是什么，表里注明字体菜单里的名字是 `Budapest Mono Beitie`。
- 新增一节 `## Budapest Mono Beitie (碑帖)`：一句话的设计说明（carved roman, written italic）；`specimen/renders/beitie_specimen_overview.png`；签名字形；样式集，并写明 `ss02` 在原版是菱形零、在 Beitie 是圆点零；面向 150% 以上缩放屏幕的说明；VS Code 片段 `"editor.fontFamily": "Budapest Mono Beitie"`；中文配对。
- “Build from Source”补上 `--member`、`--out-dir`、`donors/`、六个 donor 的文件名和 `python3 -m pytest tests`。
- “Credits & Licensing”加上 Source Han Serif（SIL OFL 1.1）和 LXGW WenKai（SIL OFL 1.1）。

- [ ] **Step 2: 改 `AGENTS.md`（英文）**

- “Single Unified Family”：家族现在有两个成员，各四个样式，各自三合一。“不拆分”说的是中文和图标，这条不变。写明两个成员的字体名为什么必须不同（规格 6.1 的理由）。
- 新增一节 Beitie 的设计规则：字重表、几何数值、签名字形、中文配对、框线出血。写明这些不要“修”：对比约 65%、楔形尖 16（Bold 20）、菱形点、字身宽度。
- 在“对比不低于 75%”和“`tip_h = 54`”两条后面注明只约束原版成员。
- 仓库结构补上 `src/budapest/beitie/`、`tests/`、`donors/`、`scripts/render_zoom.py`。
- 工作流：迭代用 `python3 scripts/build.py --member <m> --lite --out-dir <仓库外的目录>`，并写明不带 `--out-dir` 的 `--lite` 会把 `dist/` 里的三合一成品换成纯拉丁版。`python3 -m pytest tests` 是每次改动后的必跑项；其中 `test_original_unchanged.py` 的 `BASELINE_REF` 只在有意改动原版设计时才更新。改笔形开关或 `strokes` 时两个成员都要重看样张。
- 环境：`donors/` 与九个环境变量（碑帖的 `BUDAPEST_SONG_REGULAR`、`BUDAPEST_SONG_BOLD`、`BUDAPEST_KAI_REGULAR`、`BUDAPEST_KAI_BOLD`，两个成员共用的 `BUDAPEST_NF_REGULAR`、`BUDAPEST_NF_BOLD`，原版的 `BUDAPEST_NOTO_MEDIUM`、`BUDAPEST_NOTO_BOLD`、`BUDAPEST_UKAI`）；Windows 上用 FontForge 的 `bin` 目录启用 raqm。

- [ ] **Step 3: 总验收，逐条对应规格第 7 节**

```bash
$PY -m pytest tests -q                    # 期望：全部通过，没有 skip
$PY scripts/qa.py                         # 期望：8 行 [PASS]
git status --short                        # 期望：dist 下只多出 BudapestMonoBeitie-*；specimen/renders 下只多出 beitie_*；没有 donors/
```

跑“回归”和“成品”。把规格 6.3 的八项逐项对上证明图：留白对 `_beitie_lower.png`、`_beitie_upper.png`、`_beitie_digits.png`；折线面对 `beitie_hidpi_curves_zoom.png`；粗体缺口和 `j` 对 `_beitie_lower.png`；无点 i、`ß`、重音对 `_beitie_accents.png`；符号对 `_beitie_symbols.png`；连字箭头对 `_beitie_liga.png`；斜体大写对 `_beitie_italic.png`。

- [ ] **Step 4: 在 Windows 上实测按名字选字体（Review Focus 1）**

在仓库外写一个小脚本：用 `AddFontResourceExW(path, FR_PRIVATE, 0)` 把四个 `dist/ttf/BudapestMonoBeitie-*.ttf` 只加载进本进程，再用 `EnumFontFamiliesExW` 分别按 `Budapest Mono` 和 `Budapest Mono Beitie` 枚举。期望：两个名字各自枚举出 Regular、Bold、Italic、Bold Italic 四个样式，互不混入。原版此前已经装在这台机器上。这一步不安装任何字体。

- [ ] **Step 5: “存档 14”，整理交付说明**

交付说明里写清：改了和新增了哪些文件；规格第 7 节每条验收的结果和证据；两个斜体的越格数值；比原版多出的 16 个汉字码位；中文里越格的非汉字记号清单；还没做的事（没有提交，没有装机）。然后问作者是否要提交、是否要把碑帖装到这台机器上。
