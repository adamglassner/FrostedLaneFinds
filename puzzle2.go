package main

import (
	"math"
	"math/rand"

	"github.com/hajimehoshi/ebiten/v2"
)

// ================================================================ 5: the store safe
type Safe struct {
	n, hi, tries int
	code, cur    []int
	log          [][]int
	pins         [][2]int
	open         bool
	spin         []float64
	shut         float64
}

func newSafe() *Safe {
	z := &Safe{n: []int{4, 4, 5}[save.Diff], hi: []int{6, 8, 8}[save.Diff], tries: []int{10, 9, 9}[save.Diff]}
	z.fresh()
	return z
}
func (z *Safe) fresh() {
	z.code, z.log, z.pins = nil, nil, nil
	for i := 0; i < z.n; i++ {
		z.code = append(z.code, 1+rand.Intn(z.hi))
		if len(z.cur) < z.n {
			z.cur = append(z.cur, 1)
			z.spin = append(z.spin, 0)
		}
	}
}

// judge gives right-place and right-number-wrong-place counts.
func judge(code, try []int) (a, b int) {
	var x, y [10]int
	for i := range code {
		if code[i] == try[i] {
			a++
		} else {
			x[code[i]]++
			y[try[i]]++
		}
	}
	for i := range x {
		b += min(x[i], y[i])
	}
	return
}
func (z *Safe) Rules() string {
	return "Set the dials and try the handle. After each try, brass pins show how many dials are exactly right, and steel pins show how many numbers belong in the combination but on a different dial. The pins don't say which.\nNumbers run from 1 to " + itoa(z.hi) + " and can repeat. After " + itoa(z.tries) + " tries the lock resets itself to a new combination."
}
func (z *Safe) dial(i int) (float64, float64) {
	gap := 200.0
	return 640 + (float64(i)-float64(z.n-1)/2)*gap, 470
}
func (z *Safe) handle() Rect { return Rect{530, 760, 220, 72} }
func (z *Safe) Update() {
	z.shut = math.Max(0, z.shut-.01)
	for i := range z.cur {
		z.spin[i] *= .8
		x, y := z.dial(i)
		r := Rect{x - 92, y - 92, 184, 184}
		d := 0
		if click(Rect{x - 60, y - 178, 120, 74}) || (hover(r) && in.Wheel > 0) || click(r) {
			d = 1
		} else if click(Rect{x - 60, y + 104, 120, 74}) || (hover(r) && in.Wheel < 0) || (hover(r) && in.RDown) {
			d = -1
		}
		if d != 0 {
			z.cur[i] = (z.cur[i]-1+d+z.hi)%z.hi + 1
			z.spin[i] += float64(d) * .8
			sfx("tick")
		}
	}
	if click(z.handle()) || keyHit(ebiten.KeyEnter) {
		z.try()
	}
}
func (z *Safe) try() {
	a, b := judge(z.code, z.cur)
	z.log = append(z.log, append([]int{}, z.cur...))
	z.pins = append(z.pins, [2]int{a, b})
	if a == z.n {
		z.open = true
		return
	}
	sfx("gear")
	if len(z.log) >= z.tries {
		z.fresh()
		z.shut = 1
		sfx("no")
	}
}
func (z *Safe) Draw(dst *ebiten.Image) {
	Pic(dst, art("slate"), Rect{110, 110, 1060, 860}, 1)
	TextS(dst, "HARTFORD SAFE COMPANY", Title, 34, 640, 200, cGold, Center)
	for i, v := range z.cur {
		x, y := z.dial(i)
		Spin(dst, art("dial"), x+5, y+8, 190, 0, .4)
		Spin(dst, art("dial"), x, y, 184, z.spin[i], 1)
		Text(dst, itoa(v), Title, 78, x, y-z.spin[i]*26, cInk, Center)
		for _, s := range []float64{-1, 1} {
			cy := y + s*140
			c := cCream
			if hover(Rect{x - 60, cy - 38, 120, 74}) {
				c = cGold
			}
			Line(dst, x-24, cy-s*12, x, cy+s*12, 7, c)
			Line(dst, x+24, cy-s*12, x, cy+s*12, 7, c)
		}
	}
	(&Button{R: z.handle(), Label: "Try It", Size: 27, h: b2f(hover(z.handle()))}).Draw(dst)
	if z.shut > 0 {
		TextS(dst, "The lock has reset itself", Italic, 30, 640, 880, fade(cCream, z.shut*2), Center)
	}
	pr := Rect{1210, 110, 560, 860}
	Paper(dst, pr, 1)
	Text(dst, "Tries", Title, 32, pr.CX(), pr.Y+52, cInk, Center)
	step := 740 / float64(z.tries)
	for i := 0; i < z.tries; i++ {
		y := pr.Y + 118 + float64(i)*step
		Text(dst, itoa(i+1), Italic, 24, pr.X+46, y, cInk2, Center)
		Line(dst, pr.X+70, y+step/2-4, pr.X+pr.W-40, y+step/2-4, 1, rgba(110, 80, 50, .3))
		if i < len(z.log) {
			for j, v := range z.log[i] {
				Text(dst, itoa(v), Bold, 38, pr.X+106+float64(j)*50, y, cInk, Center)
			}
			for j := 0; j < z.n; j++ {
				x := pr.X + 376 + float64(j)*32
				switch {
				case j < z.pins[i][0]:
					Circle(dst, x+1, y+2, 11, rgba(60, 36, 10, .5))
					Circle(dst, x, y, 11, rgba(212, 156, 52, 1))
					Circle(dst, x-3, y-3, 4, rgba(255, 232, 170, .9))
				case j < z.pins[i][0]+z.pins[i][1]:
					Circle(dst, x+1, y+2, 11, rgba(30, 30, 40, .5))
					Circle(dst, x, y, 11, rgba(132, 142, 154, 1))
					Circle(dst, x-3, y-3, 4, rgba(236, 242, 250, .9))
				default:
					Ring(dst, x, y, 8, 1.5, rgba(110, 80, 50, .5))
				}
			}
		}
	}
}
func b2f(b bool) float64 {
	if b {
		return 1
	}
	return 0
}
func (z *Safe) Solved() bool { return z.open }
func (z *Safe) Solve()       { copy(z.cur, z.code); z.try() }

// ================================================================ 6: five statements
var (
	people = []string{"Warren Pell", "Ruth Hartwell", "Dr. Finch", "Reverend Cole", "Sam Dority"}
	spots  = []string{"Chapel", "General store", "Depot", "Clock shop", "Frosted Lane"}
	stuff  = []string{"Ring of keys", "Repair ledger", "Medical bag", "Hymnal", "Telegram"}
	// where everyone truly was, and what they had: indexes into spots and stuff
	truthSpot  = [5]int{1, 3, 2, 4, 0}
	truthStuff = [5]int{0, 1, 3, 2, 4}
)

type alibiClue struct {
	text string
	ok   func(sp, st *[5]int) bool // person -> spot, person -> thing
}

func holder(a *[5]int, v int) int {
	for i, x := range a {
		if x == v {
			return i
		}
	}
	return -1
}

var alibiClues = []alibiClue{
	{"The telegram was delivered to the chapel. It never left the hand of the one who brought it.", func(sp, st *[5]int) bool { return sp[holder(st, 4)] == 0 }},
	{"At the depot someone led the stranded families in carols, out of a hymnal.", func(sp, st *[5]int) bool { return sp[holder(st, 3)] == 2 }},
	{"The repair ledger lay open on the clock shop counter all evening, with someone reading it.", func(sp, st *[5]int) bool { return sp[holder(st, 1)] == 3 }},
	{"Reverend Cole was called away. He was neither in his own chapel nor at the depot.", func(sp, st *[5]int) bool { return sp[3] != 0 && sp[3] != 2 }},
	{"Dr. Finch had lent his medical bag to someone else that night.", func(sp, st *[5]int) bool { return st[2] != 2 }},
	{"Edith was at the depot window. She saw neither Mr. Pell nor her own stationmaster there.", func(sp, st *[5]int) bool { return sp[0] != 2 && sp[4] != 2 }},
	{"The sexton sat in the chapel until ten. He saw no sign of Mr. Pell, of Ruth, or of the doctor.", func(sp, st *[5]int) bool { return sp[0] != 0 && sp[1] != 0 && sp[2] != 0 }},
	{"Whoever carried the medical bag was out on Frosted Lane, where a child had the croup.", func(sp, st *[5]int) bool { return sp[holder(st, 2)] == 4 }},
	{"Ruth, seven months along, had no business with a sickroom, and the reverend never opened a ledger in his life.", func(sp, st *[5]int) bool { return st[1] != 2 && st[3] != 1 }},
	{"Ruth wasn't seen at the general store or the depot that night. The doctor wasn't at the store either.", func(sp, st *[5]int) bool { return sp[1] != 1 && sp[1] != 2 && sp[2] != 1 }},
	{"The reverend swore on his collar he'd never held that ring of keys.", func(sp, st *[5]int) bool { return st[3] != 0 }},
}

// Alibi marks: 0 blank, 1 no, 2 yes.
type Alibi struct {
	grid [5][10]int8
	link [5][5]int8 // thing x spot
	good bool
	msg  float64
	used [16]bool
}

func newAlibi() *Alibi { return &Alibi{} }
func (z *Alibi) Rules() string {
	return "It is 9:47 on the night of the storm. Each of the five was in a different place, and each was carrying a different thing. Edith underlined only what's true.\nClick a square once for no, twice for yes. Yes marks everything else in its row and column no. When every person has a place and a thing, present your case. Click a statement to tick it off."
}

const ax, ay, aw, ah = 330.0, 330.0, 60.0, 60.0

func alibiCell(i, j int) Rect {
	x := ax + float64(j)*aw
	if j >= 5 {
		x += 14
	}
	return Rect{x, ay + float64(i)*ah, aw, ah}
}
func linkCell(i, j int) Rect { return Rect{ax + float64(j)*aw, ay + 5*ah + 14 + float64(i)*ah, aw, ah} }

func (z *Alibi) Update() {
	z.msg = math.Max(0, z.msg-.006)
	press := in.Down && !in.used
	clear := in.RDown
	for i := 0; i < 5; i++ {
		for j := 0; j < 10; j++ {
			if (press || clear) && alibiCell(i, j).Has(in.X, in.Y) {
				z.mark(&z.grid[i][j], clear)
				if z.grid[i][j] == 2 {
					b := j / 5 * 5
					for k := 0; k < 5; k++ {
						if k != i {
							z.grid[k][j] = 1
						}
						if b+k != j {
							z.grid[i][b+k] = 1
						}
					}
				}
			}
		}
		for j := 0; j < 5; j++ {
			if (press || clear) && linkCell(i, j).Has(in.X, in.Y) {
				z.mark(&z.link[i][j], clear)
				if z.link[i][j] == 2 {
					for k := 0; k < 5; k++ {
						if k != i {
							z.link[k][j] = 1
						}
						if k != j {
							z.link[i][k] = 1
						}
					}
				}
			}
		}
	}
	for i := range alibiClues {
		if click(clueRect(i)) {
			z.used[i] = !z.used[i]
			sfx("tick")
		}
	}
	if click(caseBtn) {
		ok, full := true, true
		for i := 0; i < 5; i++ {
			a, b := -1, -1
			for j := 0; j < 5; j++ {
				if z.grid[i][j] == 2 {
					a = j
				}
				if z.grid[i][5+j] == 2 {
					b = j
				}
			}
			full = full && a >= 0 && b >= 0
			ok = ok && a == truthSpot[i] && b == truthStuff[i]
		}
		if ok {
			z.good = true
		} else {
			z.msg = 1
			if full {
				z.msg = 1.0001
			}
			sfx("no")
		}
	}
}

var caseBtn = Rect{690, 770, 270, 68}

func (z *Alibi) mark(c *int8, clear bool) {
	if clear {
		*c = 0
	} else {
		*c = (*c + 1) % 3
	}
	sfx("tick")
}
func clueRect(i int) Rect { return Rect{1070, 186 + float64(i)*69, 720, 66} }
func (z *Alibi) Draw(dst *ebiten.Image) {
	Paper(dst, Rect{90, 96, 910, 880}, 1)
	Paper(dst, Rect{1030, 96, 800, 880}, 1)
	Text(dst, "Where, and with what?", Title, 28, 545, 140, cInk, Center)
	slant := func(s string, x, y float64) {
		for i, l := range wrap(s, Body, 21, 110) {
			Text(dst, l, Body, 20, x, y+float64(i)*20, cInk, Center)
		}
	}
	for j := 0; j < 5; j++ {
		up := 0.0
		if j%2 == 0 {
			up = -46
		}
		r := alibiCell(0, j)
		slant(spots[j], r.CX(), 268+up)
		Line(dst, r.CX(), 300+up, r.CX(), 326, 1, rgba(110, 80, 50, .5))
		r = alibiCell(0, 5+j)
		up = -46 - up
		slant(stuff[j], r.CX(), 268+up)
		Line(dst, r.CX(), 300+up, r.CX(), 326, 1, rgba(110, 80, 50, .5))
	}
	cell := func(r Rect, v int8) {
		c := rgba(255, 250, 236, .5)
		if hover(r) {
			c = rgba(214, 170, 90, .5)
		}
		Fill(dst, r, c)
		Box(dst, r, 1.5, rgba(80, 56, 36, .8))
		q := r.In(20)
		if v == 1 {
			Line(dst, q.X, q.Y, q.X+q.W, q.Y+q.H, 3, rgba(150, 50, 40, .75))
			Line(dst, q.X+q.W, q.Y, q.X, q.Y+q.H, 3, rgba(150, 50, 40, .75))
		} else if v == 2 {
			Line(dst, r.X+15, r.Y+31, r.X+26, r.Y+43, 6, cGreen)
			Line(dst, r.X+26, r.Y+43, r.X+46, r.Y+16, 6, cGreen)
		}
	}
	for i := 0; i < 5; i++ {
		Text(dst, people[i], Bold, 25, ax-16, ay+float64(i)*ah+ah/2, cInk, Right)
		Text(dst, stuff[i], Italic, 25, ax-16, linkCell(i, 0).CY(), cInk, Right)
		for j := 0; j < 10; j++ {
			cell(alibiCell(i, j), z.grid[i][j])
		}
		for j := 0; j < 5; j++ {
			cell(linkCell(i, j), z.link[i][j])
		}
	}
	(&Button{R: caseBtn, Label: "Present Case", Size: 23, h: b2f(hover(caseBtn))}).Draw(dst)
	if z.msg > 0 {
		Para(dst, "That doesn't fit what everyone saw. Look again.", Italic, 25, 668, 860, 310, 30, fade(cRed, z.msg*2), Center)
	} else {
		Para(dst, "The lower grid is for your own notes.", Italic, 22, 668, 700, 310, 28, cInk2, Center)
	}
	Text(dst, "What Edith underlined", Title, 28, 1430, 144, cInk, Center)
	for i, c := range alibiClues {
		r := clueRect(i)
		if hover(r) {
			Round(dst, r, 6, rgba(190, 140, 60, .2))
		}
		col := cInk
		if z.used[i] {
			col = rgba(96, 72, 50, .45)
		}
		l := wrap(c.text, Body, 24, r.W-50)
		y := r.CY() - float64(len(l)-1)*13.5
		Text(dst, itoa(i+1), Title, 19, r.X+18, r.CY(), cRed, Center)
		for k, s := range l {
			Text(dst, s, Body, 24, r.X+42, y+float64(k)*27, col, Left)
		}
	}
}
func (z *Alibi) Solved() bool { return z.good }
func (z *Alibi) Solve()       { z.good = true }

// ================================================================ 7: the rose window
const winSteps = 24

type Rings struct {
	pos  []int // steps out of true
	ang  []float64
	link [][]int // turning ring i by +1 moves ring j by link[i][j]
	r    []float64
	sel  int
	path []int
}

func newRings() *Rings {
	z := &Rings{sel: -1}
	switch save.Diff {
	case 0:
		z.link = [][]int{{1, 0, 0, 0}, {1, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 1, 1}}
	case 1:
		z.link = [][]int{{1, 0, -1, 0, 0}, {1, 1, 0, 0, 0}, {0, 0, 1, 1, 0}, {0, -1, 0, 1, 0}, {0, 0, 1, 0, 1}}
	default:
		z.link = [][]int{{1, -1, 0, 0, 1}, {0, 1, 1, 0, 0}, {-1, 0, 1, 0, 0}, {0, 0, -1, 1, 1}, {0, 1, 0, 0, 1}}
	}
	n := len(z.link)
	z.pos, z.ang = make([]int, n), make([]float64, n)
	for i := 0; i <= n; i++ {
		z.r = append(z.r, 90+float64(i)*(420-90)/float64(n))
	}
	for z.Solved() {
		z.path = nil
		for i := 0; i < 3*n; i++ {
			k := rand.Intn(n)
			d := 1 + rand.Intn(5)
			for ; d > 0; d-- {
				z.move(k, 1)
				z.path = append(z.path, k)
			}
		}
	}
	for i := range z.ang {
		z.ang[i] = float64(z.pos[i])
	}
	return z
}
func (z *Rings) move(i, d int) {
	for j, v := range z.link[i] {
		z.pos[j] += v * d
	}
}
func (z *Rings) Rules() string {
	return "Turn the rings of glass until the picture of the valley is whole again, with the star at the top. Each ring has a brass pin that belongs under the arrow.\nLeft click a ring to turn it one notch to the right, right click for the left. The rings are geared together: turning one may carry others with it, and not always the same way. Work out which rings move alone, or cancel one another, before you start."
}
func (z *Rings) ringAt() int {
	d := math.Hypot(in.X-W/2, in.Y-winY)
	for i := 0; i < len(z.pos); i++ {
		if d >= z.r[i] && d < z.r[i+1] {
			return i
		}
	}
	return -1
}

const winY = 528.0

func (z *Rings) Update() {
	z.sel = z.ringAt()
	d := 0
	if z.sel >= 0 && !in.used {
		if in.Down || in.Wheel > 0 {
			d = 1
		} else if in.RDown || in.Wheel < 0 {
			d = -1
		}
	}
	if d != 0 {
		z.move(z.sel, d)
		sfx("ring")
	}
	for i := range z.ang {
		z.ang[i] += (float64(z.pos[i]) - z.ang[i]) * .2
	}
}
func (z *Rings) Draw(dst *ebiten.Image) {
	Fill(dst, Rect{0, 0, W, H}, rgba(4, 6, 14, .55))
	Glow(dst, W/2, winY, 760, .4, .55, 1, .5)
	Circle(dst, W/2, winY, 446, rgba(92, 86, 78, 1))
	Circle(dst, W/2, winY, 434, rgba(20, 18, 20, 1))
	img := art("window")
	for i := len(z.pos) - 1; i >= -1; i-- {
		a, r0, r1 := 0.0, 0.0, z.r[0]
		if i >= 0 {
			a, r0, r1 = z.ang[i]*2*math.Pi/winSteps, z.r[i], z.r[i+1]
		}
		k := 1.0
		if i == z.sel && i >= 0 {
			k = 1.22
		}
		annulus(dst, img, W/2, winY, r0, r1, a, k)
	}
	for i, r := range z.r {
		Ring(dst, W/2, winY, r, 5, rgba(16, 14, 18, 1))
		if i < len(z.pos) {
			for s := 0; s < winSteps; s += 2 {
				a := (float64(s) + z.ang[i]) * 2 * math.Pi / winSteps
				Line(dst, W/2+r*math.Cos(a), winY+r*math.Sin(a), W/2+z.r[i+1]*math.Cos(a), winY+z.r[i+1]*math.Sin(a), 2.4, rgba(16, 14, 18, .95))
			}
		}
	}
	// each ring has a brass pin at its true top; the arrow on the frame shows where it belongs
	for i := range z.pos {
		a := z.ang[i]*2*math.Pi/winSteps - math.Pi/2
		r := z.r[i+1] - 11
		x, y := W/2+r*math.Cos(a), winY+r*math.Sin(a)
		Circle(dst, x+1, y+2, 9, rgba(0, 0, 0, .6))
		Circle(dst, x, y, 8, rgba(226, 176, 72, 1))
		Circle(dst, x-2, y-2, 3, rgba(255, 238, 190, 1))
	}
	for i := 0.0; i < 16; i++ {
		Line(dst, W/2-16+i, winY-452+i*.9, W/2+16-i, winY-452+i*.9, 1.6, cGold)
	}
	if z.sel >= 0 {
		Ring(dst, W/2, winY, z.r[z.sel], 2, fade(cGold, .9))
		Ring(dst, W/2, winY, z.r[z.sel+1], 2, fade(cGold, .9))
	}
}
func annulus(dst, img *ebiten.Image, x, y, r0, r1, a, k float64) {
	if img == nil {
		return
	}
	const n = 96
	b := img.Bounds()
	hw := float64(b.Dx()) / 2
	full := 420.0
	var vs []ebiten.Vertex
	var is []uint16
	for i := 0; i <= n; i++ {
		t := float64(i) / n * 2 * math.Pi
		for _, r := range []float64{r0, r1} {
			vs = append(vs, ebiten.Vertex{DstX: px(x + r*math.Cos(t+a)), DstY: py(y + r*math.Sin(t+a)), SrcX: float32(hw + r/full*hw*math.Cos(t)), SrcY: float32(hw + r/full*hw*math.Sin(t)), ColorR: float32(k), ColorG: float32(k), ColorB: float32(k), ColorA: 1})
		}
		if i < n {
			j := uint16(i * 2)
			is = append(is, j, j+1, j+3, j, j+3, j+2)
		}
	}
	dst.DrawTriangles(vs, is, img, &ebiten.DrawTrianglesOptions{Filter: ebiten.FilterLinear, AntiAlias: true})
}
func (z *Rings) Solved() bool {
	for _, p := range z.pos {
		if ((p%winSteps)+winSteps)%winSteps != 0 {
			return false
		}
	}
	return true
}
func (z *Rings) Solve() {
	for _, k := range z.path {
		z.move(k, -1)
	}
}

// ================================================================ 8: ringing the changes
type bellMove struct {
	name  string
	pairs [][2]int
}

var bellMoves = []bellMove{
	{"First rope", [][2]int{{0, 1}, {2, 3}, {4, 5}}},
	{"Second rope", [][2]int{{1, 2}, {3, 4}}},
	{"Third rope", [][2]int{{0, 1}, {4, 5}}},
}

type row [6]int

func (r row) apply(m int) row {
	for _, p := range bellMoves[m].pairs {
		r[p[0]], r[p[1]] = r[p[1]], r[p[0]]
	}
	return r
}

var rounds = row{0, 1, 2, 3, 4, 5}

// bellTable gives every order's shortest way back to rounds.
func bellTable() map[row]int {
	d := map[row]int{rounds: 0}
	q := []row{rounds}
	for len(q) > 0 {
		r := q[0]
		q = q[1:]
		for m := range bellMoves {
			if n := r.apply(m); func() bool { _, ok := d[n]; return !ok }() {
				d[n] = d[r] + 1
				q = append(q, n)
			}
		}
	}
	return d
}

type Bells struct {
	start, cur row
	x          [6]float64
	swing      [6]float64
	pulls      []int
	par, limit int
	queue      []int
	wait       int
	over       float64
}

func newBells() *Bells {
	t := bellTable()
	far := 0
	for _, d := range t {
		far = max(far, d)
	}
	want := min(far, []int{5, 7, 9}[save.Diff])
	var l []row
	for r, d := range t {
		if d == want {
			l = append(l, r)
		}
	}
	z := &Bells{start: l[rand.Intn(len(l))], par: want}
	z.limit = want + []int{7, 4, 2}[save.Diff]
	z.cur = z.start
	for i, b := range z.cur {
		z.x[b] = float64(i)
	}
	return z
}
func (z *Bells) Rules() string {
	return "Six bells hang in a row, and each rope makes certain neighbors trade places. Get them into rounds: lightest on the left, heaviest on the right, 1 2 3 4 5 6.\nYou have " + itoa(z.limit) + " pulls before the ringers' arms give out. It can be done in " + itoa(z.par) + ". Undo takes a pull back."
}
func ropeRect(i int) Rect { return Rect{372 + float64(i)*400, 700, 376, 210} }

var undoRect = Rect{W/2 - 110, 926, 220, 54}

func (z *Bells) Update() {
	for i, b := range z.cur {
		z.x[b] += (float64(i) - z.x[b]) * .13
	}
	for i := range z.swing {
		z.swing[i] *= .97
	}
	if z.wait--; z.wait <= 0 && len(z.queue) > 0 {
		b := z.queue[0]
		z.queue = z.queue[1:]
		z.swing[b] = 1
		sfx("bell" + itoa(b+1))
		z.wait = 13
	}
	z.over = math.Max(0, z.over-.008)
	for i := range bellMoves {
		if click(ropeRect(i)) {
			z.pull(i)
		}
	}
	if len(z.pulls) > 0 && click(undoRect) {
		m := z.pulls[len(z.pulls)-1]
		z.pulls = z.pulls[:len(z.pulls)-1]
		z.cur = z.cur.apply(m)
		sfx("pickup")
	}
}
func (z *Bells) pull(m int) {
	z.cur = z.cur.apply(m)
	z.pulls = append(z.pulls, m)
	z.queue = append([]int{}, z.cur[:]...)
	z.wait = 0
	if z.cur != rounds && len(z.pulls) >= z.limit {
		z.cur, z.pulls, z.over = z.start, nil, 1
		sfx("no")
	}
}
func (z *Bells) Draw(dst *ebiten.Image) {
	Pic(dst, art("board"), Rect{250, 96, 1420, 560}, 1)
	Fill(dst, Rect{310, 150, 1300, 20}, rgba(30, 18, 10, .9))
	bx := func(p float64) float64 { return 420 + p*216 }
	for b := 0; b < 6; b++ {
		x := bx(z.x[b])
		w := 124 + float64(b)*15
		a := .32 * z.swing[b] * math.Sin(float64(tick)*.13+float64(b))
		Line(dst, x, 160, x, 214, 7, rgba(90, 70, 46, 1))
		cy := 214 + w*.53
		y := 214 + w*.53*math.Cos(a)
		SpinTint(dst, art("bell"), x+w*.53*math.Sin(a)+6, y+10, w, -a, .4, 0, 0, 0)
		Spin(dst, art("bell"), x+w*.53*math.Sin(a), y, w, -a, 1)
		_ = cy
		if z.swing[b] > .1 {
			Glow(dst, x, y+20, w*1.2, 1, .8, .4, z.swing[b]*.45)
		}
		ok := z.cur[b] == b
		_ = ok
		Text(dst, itoa(b+1), Title, 44, x, 520, cCream, Center)
	}
	for i := 0; i < 6; i++ {
		c := rgba(180, 160, 130, .6)
		if z.cur[i] == i {
			c = cGold
		}
		Ring(dst, bx(float64(i)), 520, 34, 3, c)
		Text(dst, "place "+itoa(i+1), Italic, 21, bx(float64(i)), 574, rgba(214, 200, 176, .8), Center)
	}
	for i, m := range bellMoves {
		r := ropeRect(i)
		Pic(dst, art("slate"), r, 1)
		k := cCream
		if hover(r) {
			RoundLine(dst, r.In(4), 10, 3, cGold)
			k = cGold
		}
		TextS(dst, m.name, Title, 27, r.CX(), r.Y+48, k, Center)
		for j := 0; j < 6; j++ {
			x := r.X + 58 + float64(j)*52
			Circle(dst, x, r.Y+130, 9, rgba(206, 164, 92, 1))
		}
		for _, p := range m.pairs {
			x0, x1 := r.X+58+float64(p[0])*52, r.X+58+float64(p[1])*52
			for _, s := range []float64{-1, 1} {
				for q := 0; q < 10; q++ {
					a, b := float64(q)/10*math.Pi, float64(q+1)/10*math.Pi
					m := (x0 + x1) / 2
					Line(dst, m-26*math.Cos(a), r.Y+130+s*30*math.Sin(a), m-26*math.Cos(b), r.Y+130+s*30*math.Sin(b), 3, cIce)
				}
			}
		}
	}
	TextS(dst, "Pulls left: "+itoa(z.limit-len(z.pulls)), Title, 27, W/2, 676, cCream, Center)
	(&Button{R: undoRect, Label: "Undo", Size: 22, Off: len(z.pulls) == 0, h: b2f(hover(undoRect))}).Draw(dst)
	if z.over > 0 {
		TextS(dst, "The ringers need a rest. From the top!", Italic, 34, W/2, 622, fade(cCream, z.over*2), Center)
	}
}
func (z *Bells) Solved() bool { return z.cur == rounds && len(z.queue) == 0 }
func (z *Bells) Solve() {
	t := bellTable()
	for z.cur != rounds {
		for m := range bellMoves {
			if t[z.cur.apply(m)] < t[z.cur] {
				z.pull(m)
				break
			}
		}
	}
}
