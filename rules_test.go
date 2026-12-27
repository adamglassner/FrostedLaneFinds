package main

import (
	"testing"
)

// The logic puzzle must have exactly one answer, and need every kind of clue.
func TestAlibiHasOneAnswer(t *testing.T) {
	var perms [][5]int
	var rec func(p [5]int, used int, i int)
	rec = func(p [5]int, used, i int) {
		if i == 5 {
			perms = append(perms, p)
			return
		}
		for v := 0; v < 5; v++ {
			if used>>v&1 == 0 {
				p[i] = v
				rec(p, used|1<<v, i+1)
			}
		}
	}
	rec([5]int{}, 0, 0)
	n := 0
	for _, a := range perms {
		for _, b := range perms {
			ok := true
			for _, c := range alibiClues {
				if !c.ok(&a, &b) {
					ok = false
					break
				}
			}
			if ok {
				n++
				if a != truthSpot || b != truthStuff {
					t.Errorf("another answer: %v %v", a, b)
				}
			}
		}
	}
	if n != 1 {
		t.Fatalf("%d answers", n)
	}
}

// Each etched pane must be solvable by logic alone: line by line, no guessing.
func TestPanesNeedNoGuessing(t *testing.T) {
	for d := range panes {
		z := nonoFor(d)
		g := make([][]int8, z.n) // 0 unknown 1 on 2 off
		for i := range g {
			g[i] = make([]int8, z.n)
		}
		fit := func(line []int8, r []int) []int8 {
			var both []int8
			var rec func(cur []int8, k int)
			rec = func(cur []int8, k int) {
				if k == len(r) || (len(r) == 1 && r[0] == 0) {
					for len(cur) < z.n {
						cur = append(cur, 2)
					}
					for i := range cur {
						if line[i] != 0 && line[i] != cur[i] {
							return
						}
					}
					if both == nil {
						both = append([]int8{}, cur...)
					} else {
						for i := range cur {
							if both[i] != cur[i] {
								both[i] = 0
							}
						}
					}
					return
				}
				for s := len(cur); s+r[k] <= z.n; s++ {
					c := append([]int8{}, cur...)
					for len(c) < s {
						c = append(c, 2)
					}
					for i := 0; i < r[k]; i++ {
						c = append(c, 1)
					}
					if k < len(r)-1 {
						if len(c) >= z.n {
							break
						}
						c = append(c, 2)
					}
					ok := true
					for i := range c {
						if line[i] != 0 && line[i] != c[i] {
							ok = false
							break
						}
					}
					if ok {
						rec(c, k+1)
					}
				}
			}
			rec(nil, 0)
			return both
		}
		for again := true; again; {
			again = false
			for i := 0; i < z.n; i++ {
				row := fit(g[i], z.rows[i])
				for j, v := range row {
					if v != 0 && g[i][j] == 0 {
						g[i][j], again = v, true
					}
				}
				col := make([]int8, z.n)
				for j := range col {
					col[j] = g[j][i]
				}
				for j, v := range fit(col, z.cols[i]) {
					if v != 0 && g[j][i] == 0 {
						g[j][i], again = v, true
					}
				}
			}
		}
		left := 0
		for i := range g {
			for j := range g[i] {
				if g[i][j] == 0 {
					left++
				} else if (g[i][j] == 1) != (z.pic[i][j] == '#') {
					t.Errorf("pane %d solves to a different picture", d)
				}
			}
		}
		if left > 0 {
			t.Errorf("pane %d needs a guess (%d squares open)", d, left)
		}
	}
}

func TestPuzzlesStartUnsolvedAndCanBeSolved(t *testing.T) {
	for d := 0; d < 3; d++ {
		save.Diff = d
		for _, k := range []string{"cipher", "frost", "gears", "steam", "safe", "alibi", "window", "bells"} {
			for i := 0; i < 40; i++ {
				z := makePuzzle(k)
				if z.Solved() {
					t.Fatalf("%s starts solved", k)
				}
				z.Solve()
				if b, ok := z.(*Bells); ok {
					b.queue = nil
				}
				if !z.Solved() {
					t.Fatalf("%s (difficulty %d) can't be solved", k, d)
				}
			}
		}
	}
}

func TestRiddlesAndStory(t *testing.T) {
	for i, c := range chapters {
		if len(c.Intro) == 0 || len(c.Middle) == 0 || len(c.End) == 0 || c.Journal == "" {
			t.Errorf("chapter %d is missing story", i+1)
		}
		p := <-loadPlace(c.Place)
		found := false
		for _, th := range p.Things {
			found = found || th.Name == c.Key
			if (c.Mode == modeRiddles || c.Mode == modeMixed) && riddles[th.Name] == "" {
				t.Errorf("no riddle for %s", th.Name)
			}
		}
		if !found {
			t.Errorf("%s: the key find %q isn't in the picture", c.Place, c.Key)
		}
		if len(p.Things) < diffs[2].n {
			t.Errorf("%s has only %d things", c.Place, len(p.Things))
		}
	}
}
