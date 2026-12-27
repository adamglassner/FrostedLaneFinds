package main

import (
	"fmt"
	"math"
	"math/rand"
	"strings"

	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/inpututil"
)

type Input struct {
	X, Y           float64
	Down, Up, Held bool // left button: just pressed, just released, being held
	RDown, RHeld   bool
	Wheel          float64
	used           bool
}

var (
	in   Input
	fake []Input // the self-test feeds clicks here
)

func (i *Input) poll() {
	if game.test != nil {
		x, y := i.X, i.Y
		if len(fake) > 0 {
			*i = fake[0]
			fake = fake[1:]
		} else {
			*i = Input{X: x, Y: y}
		}
		return
	}
	mx, my := ebiten.CursorPosition()
	*i = Input{X: (float64(mx) - OX) / S, Y: (float64(my) - OY) / S,
		Down: inpututil.IsMouseButtonJustPressed(ebiten.MouseButtonLeft), Up: inpututil.IsMouseButtonJustReleased(ebiten.MouseButtonLeft), Held: ebiten.IsMouseButtonPressed(ebiten.MouseButtonLeft),
		RDown: inpututil.IsMouseButtonJustPressed(ebiten.MouseButtonRight), RHeld: ebiten.IsMouseButtonPressed(ebiten.MouseButtonRight)}
	_, i.Wheel = ebiten.Wheel()
}

func click(r Rect) bool {
	if in.Down && !in.used && r.Has(in.X, in.Y) {
		in.used = true
		return true
	}
	return false
}
func hover(r Rect) bool { return r.Has(in.X, in.Y) }

func keyHit(k ebiten.Key) bool { return game.test == nil && inpututil.IsKeyJustPressed(k) }

// ---------------------------------------------------------------- buttons
type Button struct {
	R     Rect
	Label string
	Size  float64
	Off   bool
	Small bool // a quiet text button
	Do    func()
	h     float64
}

func (b *Button) Update() {
	on := !b.Off && hover(b.R)
	if on {
		if b.h == 0 {
			sfx("hover")
		}
		b.h = math.Min(1, b.h+.12)
		ebiten.SetCursorShape(ebiten.CursorShapePointer)
	} else {
		b.h = math.Max(0, b.h-.08)
	}
	if !b.Off && click(b.R) {
		sfx("click")
		b.Do()
	}
}
func (b *Button) Draw(dst *ebiten.Image) {
	sz := b.Size
	if sz == 0 {
		sz = 27
	}
	a := 1.0
	if b.Off {
		a = .38
	}
	if b.Small {
		c := cCream
		if b.h > 0 {
			c = cGold
		}
		TextS(dst, b.Label, Body, sz, b.R.CX(), b.R.CY(), fade(c, a), Center)
		return
	}
	SoftShadow(dst, b.R, .8*a)
	k := 1 + b.h*.45
	PicTint(dst, art("plate"), b.R, a, k, k, k)
	c := cCream
	if b.h > .5 {
		c = rgba(255, 226, 160, 1)
	}
	Text(dst, b.Label, Title, sz, b.R.CX(), b.R.CY()+1, fade(c, a), Center)
}

type Buttons []*Button

func (l Buttons) Update() {
	for _, b := range l {
		b.Update()
	}
}
func (l Buttons) Draw(dst *ebiten.Image) {
	for _, b := range l {
		b.Draw(dst)
	}
}

// Paper is the aged sheet used for lists, letters and rules.
func Paper(dst *ebiten.Image, r Rect, a float64) {
	SoftShadow(dst, r, a)
	Pic(dst, art("paper"), r, a)
}

// ---------------------------------------------------------------- toasts
type toast struct {
	a, b string
	t    int
}

var toasts []*toast

func say(a, b string) { toasts = append(toasts, &toast{a, b, 0}) }
func updateToasts() {
	if len(toasts) > 0 {
		toasts[0].t++
		if toasts[0].t > 260 {
			toasts = toasts[1:]
		}
	}
}
func drawToasts(dst *ebiten.Image) {
	if len(toasts) == 0 {
		return
	}
	t := toasts[0]
	k := ease(float64(t.t)/24) * ease(float64(260-t.t)/30)
	r := Rect{W/2 - 330, H + 14 - 130*k, 660, 96}
	Round(dst, r, 14, rgba(16, 22, 34, .94*k))
	RoundLine(dst, r, 14, 2, fade(cGold, k))
	Spin(dst, art("seal"), r.X+54, r.CY(), 74, 0, k)
	Text(dst, t.a, Title, 25, r.X+106, r.Y+33, fade(cGold, k), Left)
	Text(dst, t.b, Body, 23, r.X+106, r.Y+65, fade(cCream, k), Left)
}

// ---------------------------------------------------------------- snowfall
type flake struct{ x, y, z, p float64 }
type Snow struct{ f []flake }

func newSnow(n int) *Snow {
	s := &Snow{}
	for i := 0; i < n; i++ {
		s.f = append(s.f, flake{rand.Float64(), rand.Float64(), .25 + .75*rand.Float64()*rand.Float64(), rand.Float64() * 6})
	}
	return s
}
func (s *Snow) Draw(dst *ebiten.Image, r Rect, a float64) {
	t := float64(tick) / 60
	for i := range s.f {
		f := &s.f[i]
		x := math.Mod(f.x+.012*t*f.z+.018*math.Sin(t*.5+f.p)+10, 1)
		y := math.Mod(f.y+t*.06*(.35+f.z), 1)
		Glow(dst, r.X+x*r.W, r.Y+y*r.H, 2.5+13*f.z*f.z, .92, .96, 1, a*(.35+.5*f.z))
	}
}

// ---------------------------------------------------------------- cards over the scene
type Card struct {
	title, body string
	btn         Buttons
	h           float64
	t           float64
}

func openCard(title, body string, btns ...*Button) {
	c := &Card{title: title, body: body, h: 420, btn: btns}
	lines := len(wrap(body, Body, 30, 760))
	c.h = math.Max(320, 210+float64(lines)*40+70)
	y := H/2 + c.h/2 - 104
	n := float64(len(btns))
	for i, b := range btns {
		b.R = Rect{W/2 - n*150 + float64(i)*300 + 10, y, 280, 60}
		b.Size = 23
	}
	game.overlay = c
}
func closeCard() { game.overlay = nil }
func (c *Card) Update() {
	c.t = math.Min(1, c.t+.08)
	c.btn.Update()
	if keyHit(ebiten.KeyEscape) {
		closeCard()
	}
}
func (c *Card) Draw(dst *ebiten.Image) {
	k := ease(c.t)
	Fill(dst, Rect{-W, -H, 3 * W, 3 * H}, rgba(5, 8, 16, .6*k))
	r := Rect{W/2 - 480, H/2 - c.h/2, 960, c.h}
	Paper(dst, r, k)
	if k < .6 {
		return
	}
	Text(dst, c.title, Title, 42, W/2, r.Y+76, cInk, Center)
	Line(dst, W/2-120, r.Y+112, W/2+120, r.Y+112, 2, cRed)
	Para(dst, c.body, Body, 30, W/2-380, r.Y+130, 760, 40, cInk, Center)
	c.btn.Draw(dst)
}

func clock(sec int) string { return fmt.Sprintf("%d:%02d", sec/60, sec%60) }

func upper(s string) string { return strings.ToUpper(s) }
