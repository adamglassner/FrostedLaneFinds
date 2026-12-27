package main

import (
	"math"
	"math/rand"
	"sort"
	"strings"

	"github.com/hajimehoshi/ebiten/v2"
)

// Puzzle is one of the chapter puzzles, played on Claire's desk.
type Puzzle interface {
	Rules() string
	Update()
	Draw(dst *ebiten.Image)
	Solved() bool
	Solve() // put the answer in (used by the self-test)
}

type PuzzleScene struct {
	ch     int
	c      *Chapter
	replay bool
	z      Puzzle
	btn    Buttons
	secs   float64
	done   float64
	skipd  bool
}

func makePuzzle(kind string) Puzzle {
	switch kind {
	case "cipher":
		return newCipher()
	case "frost":
		return newNono()
	case "gears":
		return newGears()
	case "steam":
		return newSteam()
	case "safe":
		return newSafe()
	case "alibi":
		return newAlibi()
	case "window":
		return newRings()
	}
	return newBells()
}

const skipAfter = 240.0

func newPuzzle(ch int, replay bool) *PuzzleScene {
	c := &chapters[ch]
	p := &PuzzleScene{ch: ch, c: c, replay: replay, z: makePuzzle(c.Puzzle)}
	song("puzzle")
	p.btn = Buttons{
		{R: Rect{60, 996, 210, 60}, Label: "Rules", Size: 23, Do: p.rules},
		{R: Rect{286, 996, 210, 60}, Label: "Start Over", Size: 23, Do: func() { p.z = makePuzzle(c.Puzzle) }},
		{R: Rect{1424, 996, 210, 60}, Label: "Skip", Size: 23, Do: p.skip},
		{R: Rect{1650, 996, 210, 60}, Label: "Menu", Size: 23, Do: func() { pauseCard(nil) }},
	}
	return p
}
func (p *PuzzleScene) rules() {
	openCard(p.c.PuzzleName, p.z.Rules(), &Button{Label: "Got It", Do: closeCard})
}
func (p *PuzzleScene) skip() {
	openCard("Skip This Puzzle?", "The story will carry on without it. You can come back to it from the casebook whenever you like.",
		&Button{Label: "Keep Trying", Do: closeCard}, &Button{Label: "Skip It", Do: func() { p.skipd = true; p.next() }})
}
func (p *PuzzleScene) next() {
	if p.replay {
		goTo(newBook())
		return
	}
	advance(p.ch, stEnd)
	writeSave()
	resume(p.ch)
}
func (p *PuzzleScene) Update() {
	if p.secs == 0 {
		p.secs = .001
		p.rules()
		return
	}
	if p.done > 0 {
		p.done++
		if p.done == 150 {
			openCard("Solved", "", &Button{Label: "Continue", Do: p.next})
			game.overlay.(*Card).body = "In " + clock(int(p.secs)) + "."
		}
		return
	}
	p.secs += 1.0 / 60
	p.btn[2].Off = p.secs < skipAfter
	p.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		p.btn[3].Do()
	}
	p.z.Update()
	if p.z.Solved() {
		p.done = 1
		sfx("win")
		if !save.Solved[p.ch] {
			save.Solved[p.ch] = true
			all := true
			for _, v := range save.Solved {
				all = all && v
			}
			if all {
				achieve("puzzles")
			}
			if p.c.Puzzle == "alibi" {
				achieve("innocent")
			}
		}
		writeSave()
	}
}
func (p *PuzzleScene) Draw(dst *ebiten.Image) {
	Pic(dst, art("desk"), Rect{0, 0, W, H}, 1)
	Fill(dst, Rect{0, 0, W, H}, rgba(6, 8, 16, .3))
	p.z.Draw(dst)
	TextS(dst, p.c.PuzzleName, Title, 40, W/2, 46, cGold, Center)
	p.btn.Draw(dst)
	if p.btn[2].Off {
		TextS(dst, "ready in "+clock(int(skipAfter-p.secs)+1), Italic, 20, 1529, 980, rgba(214, 200, 176, .7), Center)
	}
	if p.done > 0 {
		k := p.done / 60
		Glow(dst, W/2, H/2, 1100*k, 1, .85, .5, .4*math.Max(0, 1-k*.6))
	}
}

// ================================================================ 1: a substitution cipher
type Cipher struct {
	plain string
	key   [26]byte // plain letter -> cipher letter
	guess [26]byte // cipher letter -> player's letter (0 = empty)
	given [26]bool
	sel   int // cipher letter
	cells []Rect
	keys  []Rect
}

func newCipher() *Cipher {
	c := &Cipher{plain: "ELIAS HARTWELL NEVER LEFT BY TRAIN. I SOLD NO TICKET THAT NIGHT, AND I TOLD NO ONE.", sel: -1}
	for {
		p := rand.Perm(26)
		ok := true
		for i, v := range p {
			c.key[i] = byte(v)
			ok = ok && i != v
		}
		if ok {
			break
		}
	}
	used := map[byte]bool{}
	for _, r := range c.plain {
		if r >= 'A' && r <= 'Z' {
			used[byte(r-'A')] = true
		}
	}
	var l []int
	for k := range used {
		l = append(l, int(k))
	}
	sort.Ints(l)
	rand.Shuffle(len(l), func(i, j int) { l[i], l[j] = l[j], l[i] })
	for i := 0; i < []int{6, 3, 1}[save.Diff]; i++ {
		c.guess[c.key[l[i]]] = byte('A' + l[i])
		c.given[c.key[l[i]]] = true
	}
	for i := 0; i < 26; i++ {
		c.keys = append(c.keys, Rect{W/2 - 13*66 + float64(i)*66 + 3, 850, 60, 64})
	}
	c.layout()
	return c
}
func (c *Cipher) layout() {
	c.cells = make([]Rect, len(c.plain))
	x, y := 0.0, 0.0
	const cw, lh, wide = 46.0, 138.0, 1380.0
	var rows [][]int
	var row []int
	i := 0
	for _, w := range strings.SplitAfter(c.plain, " ") {
		if x+float64(len(strings.TrimSpace(w)))*cw > wide {
			rows = append(rows, row)
			row, x = nil, 0
		}
		for range w {
			row = append(row, i)
			i++
			x += cw
		}
	}
	rows = append(rows, row)
	y = 210
	if len(rows) > 3 {
		y = 170
	}
	for _, r := range rows {
		x = W/2 - float64(len(r))*cw/2 + cw/2*.0
		for _, k := range r {
			c.cells[k] = Rect{x, y, cw, 100}
			x += cw
		}
		y += lh
	}
}
func (c *Cipher) cipherAt(i int) int {
	r := c.plain[i]
	if r < 'A' || r > 'Z' {
		return -1
	}
	return int(c.key[r-'A'])
}
func (c *Cipher) put(l byte) {
	if c.sel < 0 || c.given[c.sel] {
		return
	}
	if l != 0 {
		for i := range c.guess {
			if c.guess[i] == l {
				if c.given[i] {
					sfx("no")
					return
				}
				c.guess[i] = 0
			}
		}
	}
	c.guess[c.sel] = l
	sfx("tick")
}
func (c *Cipher) Rules() string {
	return "Edith swapped every letter of the alphabet for a different one, the same way all through the message.\nPick a letter in the message, then type or click the letter you think it stands for. The little numbers show how often each one appears. Short words are a good place to start."
}
func (c *Cipher) Update() {
	for i, r := range c.cells {
		if k := c.cipherAt(i); k >= 0 && click(r) {
			c.sel = k
			sfx("tick")
		}
	}
	for i, r := range c.keys {
		if click(r) {
			c.put(byte('A' + i))
		}
	}
	if click(Rect{W/2 - 90, 926, 180, 44}) {
		c.put(0)
	}
	if game.test == nil {
		for k := ebiten.KeyA; k <= ebiten.KeyZ; k++ {
			if keyHit(k) {
				c.put(byte('A' + int(k-ebiten.KeyA)))
			}
		}
		if keyHit(ebiten.KeyBackspace) || keyHit(ebiten.KeyDelete) {
			c.put(0)
		}
	}
}
func (c *Cipher) Draw(dst *ebiten.Image) {
	Paper(dst, Rect{200, 110, 1520, 690}, 1)
	var freq [26]int
	for i := range c.plain {
		if k := c.cipherAt(i); k >= 0 {
			freq[k]++
		}
	}
	for i, r := range c.cells {
		k := c.cipherAt(i)
		if k < 0 {
			if c.plain[i] != ' ' {
				Text(dst, string(c.plain[i]), Body, 40, r.CX()-8, r.Y+26, cInk, Center)
			}
			continue
		}
		if k == c.sel {
			Round(dst, Rect{r.X + 1, r.Y - 4, r.W - 2, r.H + 10}, 6, rgba(190, 140, 60, .38))
		} else if hover(r) {
			Round(dst, Rect{r.X + 1, r.Y - 4, r.W - 2, r.H + 10}, 6, rgba(120, 90, 50, .16))
		}
		Line(dst, r.X+5, r.Y+50, r.X+r.W-5, r.Y+50, 2, cInk2)
		if g := c.guess[k]; g != 0 {
			col := rgba(40, 60, 120, 1)
			if c.given[k] {
				col = cInk
			}
			Text(dst, string(g), Bold, 40, r.CX(), r.Y+26, col, Center)
		}
		Text(dst, string(rune('A'+k)), Title, 26, r.CX(), r.Y+70, cRed, Center)
		Text(dst, itoa(freq[k]), Body, 15, r.CX(), r.Y+92, cInk2, Center)
	}
	used := map[byte]bool{}
	for _, g := range c.guess {
		used[g] = true
	}
	for i, r := range c.keys {
		a := 1.0
		if used[byte('A'+i)] {
			a = .35
		}
		col := rgba(30, 38, 54, .92)
		if hover(r) {
			col = rgba(70, 80, 104, .95)
		}
		Round(dst, r, 8, col)
		RoundLine(dst, r, 8, 1.5, rgba(200, 160, 90, .8*a))
		Text(dst, string(rune('A'+i)), Title, 28, r.CX(), r.CY(), fade(cCream, a), Center)
	}
	TextS(dst, "clear letter", Italic, 24, W/2, 948, cCream, Center)
}
func (c *Cipher) Solved() bool {
	for i := range c.plain {
		if k := c.cipherAt(i); k >= 0 && c.guess[k] != c.plain[i] {
			return false
		}
	}
	return true
}
func (c *Cipher) Solve() {
	for i := range c.key {
		c.guess[c.key[i]] = byte('A' + i)
	}
}

// ================================================================ 2: the etched pane (a nonogram)
var panes = [][]string{
	{ // a key
		"...####...",
		"..##..##..",
		"..#....#..",
		"..##..##..",
		"...####...",
		"....##....",
		"....##....",
		"....####..",
		"....##....",
		"....#####.",
	},
	{ // a bell
		".....##.....",
		"....#..#....",
		"....####....",
		"...######...",
		"..########..",
		"..##.#####..",
		"..#.######..",
		"..#.######..",
		".##.#######.",
		"############",
		"############",
		".....##.....",
	},
	{ // a pocket watch
		"......###......",
		"......#.#......",
		"......###......",
		"....#######....",
		"..###########..",
		".######.######.",
		".######.######.",
		"#######.#######",
		"#######.#######",
		"#######....####",
		"###############",
		".#############.",
		".#############.",
		"..###########..",
		"....#######....",
	},
}

type Nono struct {
	pic  []string
	n    int
	cell [15][15]int8 // 1 filled, 2 crossed out
	rows [][]int
	cols [][]int
	pen  int8
	hold bool
	sz   float64
	x, y float64
}

func runs(line []bool) (o []int) {
	k := 0
	for _, v := range append(line, false) {
		if v {
			k++
		} else if k > 0 {
			o = append(o, k)
			k = 0
		}
	}
	if len(o) == 0 {
		o = []int{0}
	}
	return
}
func newNono() *Nono { return nonoFor(save.Diff) }
func nonoFor(d int) *Nono {
	z := &Nono{pic: panes[d], n: len(panes[d])}
	for i := 0; i < z.n; i++ {
		r, c := make([]bool, z.n), make([]bool, z.n)
		for j := 0; j < z.n; j++ {
			r[j], c[j] = z.pic[i][j] == '#', z.pic[j][i] == '#'
		}
		z.rows, z.cols = append(z.rows, runs(r)), append(z.cols, runs(c))
	}
	z.sz = 660 / float64(z.n)
	z.x, z.y = W/2-330+80, 270
	return z
}
func (z *Nono) Rules() string {
	return "The numbers beside each row and above each column tell you how many panes in a line are clear, in order, with at least one frosted pane between groups. A 4 2 means four in a row, a gap, then two.\nLeft click clears a pane. Right click marks one you're sure stays frosted. You never have to guess."
}
func (z *Nono) at(x, y float64) (int, int, bool) {
	i, j := int(math.Floor((y-z.y)/z.sz)), int(math.Floor((x-z.x)/z.sz))
	return i, j, i >= 0 && j >= 0 && i < z.n && j < z.n
}
func (z *Nono) Update() {
	i, j, ok := z.at(in.X, in.Y)
	if ok && (in.Down || in.RDown) {
		want := int8(1)
		if in.RDown {
			want = 2
		}
		z.pen = want
		if z.cell[i][j] == want {
			z.pen = 0
		}
		z.hold = true
	}
	if !in.Held && !in.RHeld && !in.Down && !in.RDown {
		z.hold = false
	}
	if z.hold && ok && z.cell[i][j] != z.pen {
		z.cell[i][j] = z.pen
		sfx("tick")
	}
}
func (z *Nono) line(row bool, i int) []bool {
	o := make([]bool, z.n)
	for j := range o {
		if row {
			o[j] = z.cell[i][j] == 1
		} else {
			o[j] = z.cell[j][i] == 1
		}
	}
	return o
}
func same(a, b []int) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}
func (z *Nono) Draw(dst *ebiten.Image) {
	full := Rect{z.x - 200, z.y - 180, 660 + 230, 660 + 210}
	Pic(dst, art("slate"), Rect{full.X - 40, full.Y - 14, full.W + 80, full.H + 36}, 1)
	bd := Rect{z.x, z.y, 660, 660}
	Pic(Clip(dst, bd), art("vista"), Rect{z.x - 260, z.y, 1174, 660}, 1)
	hi, hj, on := z.at(in.X, in.Y)
	for i := 0; i < z.n; i++ {
		for j := 0; j < z.n; j++ {
			r := Rect{z.x + float64(j)*z.sz, z.y + float64(i)*z.sz, z.sz, z.sz}
			switch z.cell[i][j] {
			case 0, 2:
				a := .9
				if on && (i == hi || j == hj) {
					a = .8
				}
				Fill(dst, r, rgba(206, 222, 240, a))
				if z.cell[i][j] == 2 {
					q := r.In(z.sz * .34)
					Line(dst, q.X, q.Y, q.X+q.W, q.Y+q.H, 2.5, rgba(90, 110, 140, .9))
					Line(dst, q.X+q.W, q.Y, q.X, q.Y+q.H, 2.5, rgba(90, 110, 140, .9))
				}
			case 1:
				Fill(dst, r, rgba(255, 196, 96, .26))
			}
		}
	}
	for i := 0; i <= z.n; i++ {
		w, c := 1.2, rgba(40, 60, 90, .7)
		if i%5 == 0 || i == z.n {
			w, c = 3, rgba(24, 34, 54, .95)
		}
		p := float64(i) * z.sz
		Line(dst, z.x+p, z.y, z.x+p, z.y+660, w, c)
		Line(dst, z.x, z.y+p, z.x+660, z.y+p, w, c)
	}
	fs := math.Min(28, z.sz*.6)
	for i := 0; i < z.n; i++ {
		c, d := cCream, cCream
		if same(runs(z.line(true, i)), z.rows[i]) {
			c = rgba(130, 142, 150, .7)
		}
		if same(runs(z.line(false, i)), z.cols[i]) {
			d = rgba(130, 142, 150, .7)
		}
		m := float64(i)*z.sz + z.sz/2
		for k, v := range z.rows[i] {
			Text(dst, itoa(v), Bold, fs, z.x-16-float64(len(z.rows[i])-1-k)*fs*1.15, z.y+m, c, Right)
		}
		for k, v := range z.cols[i] {
			Text(dst, itoa(v), Bold, fs, z.x+m, z.y-20-float64(len(z.cols[i])-1-k)*fs*1.1, d, Center)
		}
	}
}
func (z *Nono) Solved() bool {
	for i := 0; i < z.n; i++ {
		if !same(runs(z.line(true, i)), z.rows[i]) || !same(runs(z.line(false, i)), z.cols[i]) {
			return false
		}
	}
	return true
}
func (z *Nono) Solve() {
	for i := range z.pic {
		for j := range z.pic[i] {
			z.cell[i][j] = 0
			if z.pic[i][j] == '#' {
				z.cell[i][j] = 1
			}
		}
	}
}

// ================================================================ 3: the regulator's gears
const gearM = 9.6 // tooth size

type wheel struct {
	n    int
	peg  int // -1 in the tray
	home Rect
}
type Gears struct {
	pegs   [][2]float64
	wheels []*wheel
	drive  int // teeth on the driver (peg 0) and the hands' wheel (peg 1)
	last   int
	held   *wheel
	answer map[int]int // peg -> wheel index
	ang    float64
	jam    float64
	win    bool
	flash  int
}

func gr(n int) float64 { return float64(n) * gearM / 2 }

func newGears() *Gears {
	k := []int{4, 6, 7}[save.Diff]
	sizes := []int{10, 14, 18, 22, 28}
	area := Rect{190, 150, 1130, 780}
	for {
		z := &Gears{drive: 14, last: 18, answer: map[int]int{}}
		x, y := area.X+gr(14)+24, area.Y+area.H*(.25+.5*rand.Float64())
		type c struct {
			x, y float64
			n    int
		}
		ch := []c{{x, y, 14}}
		ok := true
		bag := []int{10, 14, 18, 22, 28, 10, 18, 14}
		rand.Shuffle(len(bag), func(i, j int) { bag[i], bag[j] = bag[j], bag[i] })
		for i := 0; i <= k && ok; i++ {
			n := 18
			if i < k {
				n = bag[i]
			}
			ok = false
			for t := 0; t < 60 && !ok; t++ {
				p := ch[len(ch)-1]
				a := (rand.Float64() - .5) * 3.6
				d := gr(p.n) + gr(n)
				q := c{p.x + d*math.Cos(a), p.y + d*math.Sin(a), n}
				if !area.In(gr(n)+14).Has(q.x, q.y) {
					continue
				}
				ok = true
				for _, o := range ch[:len(ch)-1] {
					if math.Hypot(o.x-q.x, o.y-q.y) < gr(o.n)+gr(n)+gearM*2.4 {
						ok = false
					}
				}
			}
			if ok {
				p := ch[len(ch)-1]
				_ = p
				// place again with the accepted angle
				for t := 0; ; t++ {
					a := (rand.Float64() - .5) * 3.6
					d := gr(p.n) + gr(n)
					q := c{p.x + d*math.Cos(a), p.y + d*math.Sin(a), n}
					good := area.In(gr(n)+14).Has(q.x, q.y)
					for _, o := range ch[:len(ch)-1] {
						good = good && math.Hypot(o.x-q.x, o.y-q.y) >= gr(o.n)+gr(n)+gearM*2.4
					}
					if good {
						ch = append(ch, q)
						break
					}
					if t > 400 {
						ok = false
						break
					}
				}
			}
		}
		if !ok || ch[len(ch)-1].x < area.X+area.W*.55 {
			continue
		}
		z.pegs = append(z.pegs, [2]float64{ch[0].x, ch[0].y}, [2]float64{ch[k+1].x, ch[k+1].y})
		for i := 1; i <= k; i++ {
			z.pegs = append(z.pegs, [2]float64{ch[i].x, ch[i].y})
			z.answer[i+1] = len(z.wheels)
			z.wheels = append(z.wheels, &wheel{n: ch[i].n, peg: -1})
		}
		// pegs that lead nowhere
		for i, t := 0, 0; i < []int{2, 3, 5}[save.Diff] && t < 400; t++ {
			x, y := area.X+60+rand.Float64()*(area.W-120), area.Y+60+rand.Float64()*(area.H-120)
			good := true
			for _, p := range z.pegs {
				good = good && math.Hypot(p[0]-x, p[1]-y) > 74
			}
			if good {
				z.pegs = append(z.pegs, [2]float64{x, y})
				i++
			}
		}
		// lay the wheels in the tray, big ones first
		ord := make([]*wheel, len(z.wheels))
		copy(ord, z.wheels)
		sort.SliceStable(ord, func(i, j int) bool { return ord[i].n > ord[j].n })
		_ = sizes
		for i, w := range ord {
			w.home = Rect{1384 + float64(i%2)*192, 176 + float64(i/2)*192, 184, 184}
		}
		return z
	}
}
func (z *Gears) Rules() string {
	return "The small steel wheel on the left turns by itself. Carry its motion to the copper wheel that drives the clock's hands.\nPick up a wheel from the tray and drop it on a peg. Two wheels mesh when their teeth just meet. Every wheel in the tray belongs in the clock, but not every peg does."
}
func (z *Gears) teethAt(p int) int {
	if p == 0 {
		return z.drive
	}
	if p == 1 {
		return z.last
	}
	for _, w := range z.wheels {
		if w.peg == p && w != z.held {
			return w.n
		}
	}
	return 0
}
func (z *Gears) meshes(a, b int) bool {
	na, nb := z.teethAt(a), z.teethAt(b)
	if na == 0 || nb == 0 {
		return false
	}
	return math.Abs(math.Hypot(z.pegs[a][0]-z.pegs[b][0], z.pegs[a][1]-z.pegs[b][1])-gr(na)-gr(nb)) < 1.5
}

// turning walks out from the driver; it gives each peg's direction and angle.
func (z *Gears) turning() map[int][2]float64 {
	o := map[int][2]float64{0: {1, z.ang}}
	q := []int{0}
	for len(q) > 0 {
		a := q[0]
		q = q[1:]
		for b := range z.pegs {
			if _, ok := o[b]; ok || !z.meshes(a, b) {
				continue
			}
			na, nb := float64(z.teethAt(a)), float64(z.teethAt(b))
			phi := math.Atan2(z.pegs[b][1]-z.pegs[a][1], z.pegs[b][0]-z.pegs[a][0])
			o[b] = [2]float64{-o[a][0] * na / nb, phi + math.Pi - ((o[a][1]-phi)*na-math.Pi)/nb}
			q = append(q, b)
		}
	}
	return o
}
func (z *Gears) fits(w *wheel, peg int) bool {
	if peg < 2 || z.teethAt(peg) != 0 {
		return false
	}
	for b := range z.pegs {
		if nb := z.teethAt(b); nb != 0 && b != peg {
			if math.Hypot(z.pegs[peg][0]-z.pegs[b][0], z.pegs[peg][1]-z.pegs[b][1]) < gr(w.n)+gr(nb)-1.5 {
				return false
			}
		}
	}
	return true
}
func (z *Gears) Update() {
	z.ang += .012
	z.jam = math.Max(0, z.jam-.03)
	if in.Down && !in.used {
		if z.held != nil {
			z.drop()
			return
		}
		for _, w := range z.wheels {
			x, y := w.home.CX(), w.home.CY()
			if w.peg >= 0 {
				x, y = z.pegs[w.peg][0], z.pegs[w.peg][1]
			}
			if math.Hypot(in.X-x, in.Y-y) < gr(w.n)+4 {
				z.held = w
				w.peg = -1
				z.flash = int(tick)
				sfx("pickup")
				return
			}
		}
	}
	if in.Up && z.held != nil && int(tick)-z.flash > 14 {
		z.drop()
	}
}
func (z *Gears) drop() {
	w := z.held
	best, bd := -1, 60.0
	for i, p := range z.pegs {
		if d := math.Hypot(p[0]-in.X, p[1]-in.Y); d < bd {
			best, bd = i, d
		}
	}
	z.held = nil
	if best >= 0 {
		if z.fits(w, best) {
			w.peg = best
			sfx("gear")
		} else {
			z.jam = 1
			sfx("no")
		}
	} else {
		sfx("pickup")
	}
}
func (z *Gears) wheel(dst *ebiten.Image, n int, x, y, a, k float64) {
	w := float64(n+4) * gearM
	SpinTint(dst, art("gear"+itoa(n)), x+5, y+8, w, a, .5, 0, 0, 0)
	SpinTint(dst, art("gear"+itoa(n)), x, y, w, a, 1, k, k, k)
}
func (z *Gears) Draw(dst *ebiten.Image) {
	Pic(dst, art("board"), Rect{140, 96, 1220, 880}, 1)
	Pic(dst, art("slate"), Rect{1366, 96, 420, 880}, 1)
	turn := z.turning()
	near := -1
	if z.held != nil {
		bd := 60.0
		for i, p := range z.pegs {
			if d := math.Hypot(p[0]-in.X, p[1]-in.Y); d < bd {
				near, bd = i, d
			}
		}
	}
	for i, p := range z.pegs {
		if z.teethAt(i) == 0 {
			Circle(dst, p[0]+4, p[1]+6, 24, rgba(0, 0, 0, .35))
			SpinTint(dst, art("peg"), p[0], p[1], 50, 0, 1, 1.5, 1.4, 1.2)
			if i == near {
				c := cGold
				if !z.fits(z.held, i) {
					c = rgba(210, 70, 50, 1)
				}
				Ring(dst, p[0], p[1], gr(z.held.n), 3, fade(c, .8))
			}
		}
	}
	for i, p := range z.pegs {
		if n := z.teethAt(i); n != 0 {
			t, on := turn[i]
			k := 1.0
			if !on {
				k = .72
				t[1] = .1
			}
			z.wheel(dst, n, p[0], p[1], t[1], k)
			Spin(dst, art("peg"), p[0], p[1], 26, 0, 1)
		}
	}
	// the clock's own hands
	p := z.pegs[1]
	a := -math.Pi / 2
	if t, ok := turn[1]; ok {
		a += t[1] * .4
	}
	Circle(dst, p[0], p[1], 40, rgba(236, 222, 190, .96))
	Ring(dst, p[0], p[1], 40, 4, cGold)
	Line(dst, p[0], p[1], p[0]+30*math.Cos(a), p[1]+30*math.Sin(a), 4, cInk)
	Line(dst, p[0], p[1], p[0]+20*math.Cos(a/12-1.6), p[1]+20*math.Sin(a/12-1.6), 5, cInk)
	Circle(dst, p[0], p[1], 5, cInk)
	for _, w := range z.wheels {
		if w.peg < 0 && w != z.held {
			s := 1.0
			if m := gr(w.n) * 2.3; m > 186 {
				s = 186 / m
			}
			SpinTint(dst, art("gear"+itoa(w.n)), w.home.CX(), w.home.CY(), float64(w.n+4)*gearM*s, 0, 1, 1, 1, 1)
			Text(dst, itoa(w.n)+" teeth", Italic, 19, w.home.CX(), w.home.Y+w.home.H-2, cCream, Center)
		}
	}
	TextS(dst, "Wheels left", Title, 24, 1576, 142, cGold, Center)
	if z.held != nil {
		z.wheel(dst, z.held.n, in.X, in.Y-6, 0, 1.12)
	}
	if z.jam > 0 {
		TextS(dst, "It won't fit there", Italic, 34, 750, 940, fade(cCream, z.jam*2), Center)
	}
}
func (z *Gears) Solved() bool {
	for _, w := range z.wheels {
		if w.peg < 0 {
			return false
		}
	}
	t := z.turning()
	if _, ok := t[1]; !ok {
		return false
	}
	for _, w := range z.wheels {
		if _, ok := t[w.peg]; !ok {
			return false
		}
	}
	return z.held == nil
}
func (z *Gears) Solve() {
	z.held = nil
	for p, i := range z.answer {
		z.wheels[i].peg = p
	}
}

// ================================================================ 4: the steam pipes
type Steam struct {
	nx, ny int
	bits   [][]int // N=1 E=2 S=4 W=8
	goal   [][]int
	turn   [][]float64
	sx, sy int
	sz     float64
	x, y   float64
	hot    [][]bool
	n      int
}

var dirs = [4][2]int{{0, -1}, {1, 0}, {0, 1}, {-1, 0}}

func rot(b int) int { return (b<<1 | b>>3) & 15 }

func newSteam() *Steam {
	z := &Steam{nx: []int{7, 9, 11}[save.Diff], ny: []int{5, 6, 7}[save.Diff]}
	z.sz = math.Min(1240/float64(z.nx), 800/float64(z.ny))
	z.x, z.y = W/2-z.sz*float64(z.nx)/2, 534-z.sz*float64(z.ny)/2
	mk := func() [][]int {
		o := make([][]int, z.ny)
		for i := range o {
			o[i] = make([]int, z.nx)
		}
		return o
	}
	z.bits, z.goal = mk(), mk()
	z.sx, z.sy = z.nx/2, z.ny/2
	seen := map[[2]int]bool{{z.sx, z.sy}: true}
	open := [][2]int{{z.sx, z.sy}}
	for len(open) > 0 {
		i := rand.Intn(len(open))
		if rand.Float64() < .55 {
			i = len(open) - 1
		}
		c := open[i]
		var l []int
		for d, v := range dirs {
			q := [2]int{c[0] + v[0], c[1] + v[1]}
			if q[0] >= 0 && q[1] >= 0 && q[0] < z.nx && q[1] < z.ny && !seen[q] {
				l = append(l, d)
			}
		}
		full := 0
		for d := 0; d < 4; d++ {
			full += z.goal[c[1]][c[0]] >> d & 1
		}
		if len(l) == 0 || full >= 3 {
			open = append(open[:i], open[i+1:]...)
			if len(open) == 0 && len(seen) < z.nx*z.ny { // walled in: allow a four-way joint
				for q := range seen {
					for d, v := range dirs {
						n := [2]int{q[0] + v[0], q[1] + v[1]}
						if n[0] >= 0 && n[1] >= 0 && n[0] < z.nx && n[1] < z.ny && !seen[n] && len(open) == 0 {
							z.goal[q[1]][q[0]] |= 1 << d
							z.goal[n[1]][n[0]] |= 1 << ((d + 2) % 4)
							seen[n] = true
							open = append(open, n)
						}
					}
				}
			}
			continue
		}
		d := l[rand.Intn(len(l))]
		q := [2]int{c[0] + dirs[d][0], c[1] + dirs[d][1]}
		z.goal[c[1]][c[0]] |= 1 << d
		z.goal[q[1]][q[0]] |= 1 << ((d + 2) % 4)
		seen[q] = true
		open = append(open, q)
	}
	z.turn = make([][]float64, z.ny)
	for y := range z.goal {
		z.turn[y] = make([]float64, z.nx)
		for x := range z.goal[y] {
			b := z.goal[y][x]
			for i := rand.Intn(4); i > 0; i-- {
				b = rot(b)
			}
			z.bits[y][x] = b
		}
	}
	z.flow()
	if z.Solved() {
		return newSteam()
	}
	return z
}
func (z *Steam) flow() {
	z.hot = make([][]bool, z.ny)
	for i := range z.hot {
		z.hot[i] = make([]bool, z.nx)
	}
	z.hot[z.sy][z.sx] = true
	q := [][2]int{{z.sx, z.sy}}
	z.n = 1
	for len(q) > 0 {
		c := q[0]
		q = q[1:]
		for d, v := range dirs {
			x, y := c[0]+v[0], c[1]+v[1]
			if x < 0 || y < 0 || x >= z.nx || y >= z.ny || z.hot[y][x] || z.bits[c[1]][c[0]]>>d&1 == 0 || z.bits[y][x]>>((d+2)%4)&1 == 0 {
				continue
			}
			z.hot[y][x] = true
			z.n++
			q = append(q, [2]int{x, y})
		}
	}
}
func (z *Steam) Rules() string {
	return "The boiler is in the middle, with the glowing gauge. Turn the pipes until steam reaches every last one, with no open ends left over.\nLeft click turns a pipe to the right, right click to the left. Hot pipes glow. Corners and edges are the place to start, since nothing can point off the board."
}
func (z *Steam) Update() {
	for y := range z.turn {
		for x := range z.turn[y] {
			z.turn[y][x] *= .72
			r := Rect{z.x + float64(x)*z.sz, z.y + float64(y)*z.sz, z.sz, z.sz}
			if r.Has(in.X, in.Y) && (in.Down || in.RDown) && !in.used {
				in.used = true
				if in.Down {
					z.bits[y][x] = rot(z.bits[y][x])
					z.turn[y][x] -= math.Pi / 2
				} else {
					z.bits[y][x] = rot(rot(rot(z.bits[y][x])))
					z.turn[y][x] += math.Pi / 2
				}
				was := z.n
				z.flow()
				sfx("pipe")
				if z.n > was {
					sfx("steam")
				}
			}
		}
	}
}

var pipeArt = map[int]struct {
	name string
	r    int
}{}

func init() {
	for _, b := range []struct {
		n string
		b int
	}{{"pipe_e", 2}, {"pipe_ns", 5}, {"pipe_ne", 3}, {"pipe_nes", 7}, {"pipe_nesw", 15}} {
		v := b.b
		for r := 0; r < 4; r++ {
			if _, ok := pipeArt[v]; !ok {
				pipeArt[v] = struct {
					name string
					r    int
				}{b.n, r}
			}
			v = rot(v)
		}
	}
}
func (z *Steam) Draw(dst *ebiten.Image) {
	w, h := z.sz*float64(z.nx), z.sz*float64(z.ny)
	Pic(dst, art("slate"), Rect{z.x - 56, z.y - 40, w + 112, h + 80}, 1)
	tm := float64(tick) / 60
	for y := range z.bits {
		for x := range z.bits[y] {
			r := Rect{z.x + float64(x)*z.sz, z.y + float64(y)*z.sz, z.sz, z.sz}
			c := rgba(0, 0, 0, .26)
			if hover(r) {
				c = rgba(120, 140, 170, .22)
			}
			Round(dst, r.In(2), 5, c)
		}
	}
	for y := range z.bits {
		for x := range z.bits[y] {
			cx, cy := z.x+(float64(x)+.5)*z.sz, z.y+(float64(y)+.5)*z.sz
			p := pipeArt[z.bits[y][x]]
			a := float64(p.r)*math.Pi/2 + z.turn[y][x]
			if z.hot[y][x] {
				SpinTint(dst, art(p.name), cx, cy, z.sz, a, 1, 1.32, 1.02, .8)
				Glow(dst, cx, cy, z.sz*.72, 1, .42, .12, .3+.08*math.Sin(tm*2+float64(x+y)))
			} else {
				SpinTint(dst, art(p.name), cx, cy, z.sz, a, 1, .86, 1.0, 1.12)
			}
			if x == z.sx && y == z.sy {
				Spin(dst, art("dial"), cx, cy, z.sz*.62, 0, 1)
				n := -2.2 + 4.4*float64(z.n)/float64(z.nx*z.ny) + .04*math.Sin(tm*9)
				Line(dst, cx, cy, cx+z.sz*.19*math.Sin(n), cy-z.sz*.19*math.Cos(n), 3.5, cRed)
				Circle(dst, cx, cy, 5, cInk)
			}
		}
	}
}
func (z *Steam) Solved() bool { return z.n == z.nx*z.ny }
func (z *Steam) Solve() {
	for y := range z.goal {
		copy(z.bits[y], z.goal[y])
	}
	z.flow()
}
