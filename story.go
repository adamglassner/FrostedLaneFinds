package main

// Page is one screen of story. Hand pages are written in Edith's or Elias's hand.
type Page struct {
	Who  string // heading, e.g. whose letter it is
	Text string
	Hand bool
	Pic  string // evidence picture: ev_<Pic>
}

const (
	modeNames = iota
	modeShapes
	modeRiddles
	modeScrambled
	modeLantern
	modeMixed
)

type Chapter struct {
	Title, Place, Where string
	Mode                int
	Goal, Key           string // hunt: what we're after, and the last thing it turns up
	Puzzle, PuzzleName  string
	Intro, Middle, End  []Page
	Journal             string // one-line summary for the casebook
}

var chapters = []Chapter{
	{Title: "The House on Frosted Lane", Place: "parlor", Where: "Edith's parlor · December 19", Mode: modeNames, Goal: "Take stock of Edith's parlor", Key: "letter", Puzzle: "cipher", PuzzleName: "Edith's Cipher",
		Intro: []Page{
			{Text: "Claire Whitlock had spent eighteen years putting prices on other people's memories. Estates, mostly. A house, a list, a number at the bottom. She was good at it because she never asked what anything had meant."},
			{Text: "Then her great-aunt Edith died in October, eighty-five years old and sharp to the last, and left Claire the house on Frosted Lane in Alder Falls, Vermont. The buyer's papers were already drawn up. All Claire had to do was make an inventory and sign by New Year's."},
			{Who: "Pinned to the front door", Hand: true, Pic: "letter", Text: "Claire, they will tell you to sell. Before you do, find out who took the bell money. I have known half of it since 1962 and I was too much of a coward to go looking for the rest. You were never a coward. Start in the parlor. E."},
			{Text: "She read it twice in the cold. Then she unlocked the door, lit the fire someone had kindly laid, and took out her notebook. If there was something to find, she'd do it the only way she knew how: one object at a time."},
		},
		Middle: []Page{
			{Pic: "letter", Text: "The last item on the list was an envelope tucked where no one would look unless they were counting everything. Wax seal, never opened. Edith had mailed it to herself. The postmark read December 23, 1962."},
			{Text: "Inside was a single line of nonsense in Edith's neat railway capitals. Claire almost laughed. Edith had sold tickets at the depot for forty years, and in the slow hours she made up ciphers. One letter standing in for another, all the way through."},
		},
		End: []Page{
			{Who: "The message, in the clear", Hand: true, Pic: "ticket", Text: "Elias Hartwell never left by train. I sold no ticket that night, and I told no one."},
			{Text: "Everyone in Alder Falls knew the story, even Claire, who had only heard it at funerals. In December of 1962 the town had raised eleven thousand dollars to hang a great bell in the chapel. Three nights before Christmas the money vanished. So did Elias Hartwell, the clockmaker. People said he'd caught the night train with a full suitcase."},
			{Text: "His wife was pregnant. His shop was forty steps from this window. Claire looked across the lane at the dark glass and the faded gold letters, and for the first time in eighteen years she wanted to know what something had meant."},
		},
		Journal: "Edith worked the ticket window in 1962. She knew Elias Hartwell never boarded the train, and she kept quiet about it."},

	{Title: "Forty Steps", Place: "lane", Where: "Outside Hartwell Clocks · dusk", Mode: modeShapes, Goal: "Search the lane by outline", Key: "skeleton_key", Puzzle: "frost", PuzzleName: "The Frosted Pane",
		Intro: []Page{
			{Text: "Somebody still looked after the clock shop. The step was swept. The lights in the window came on at four each afternoon, the way they had for sixty years. No one Claire asked would say who paid for them."},
			{Text: "\"You don't want to stir that up,\" said the man at the hardware store, not unkindly. \"Pells own half the street. Warren Pell's grandson has the bank now.\" He gave her a paper bag of road salt and wouldn't take money for it."},
			{Text: "The light was going, and snow had softened everything on the lane to its outline. Claire turned up her collar. In the inventory trade you learn to know a thing by its shape."},
		},
		Middle: []Page{
			{Pic: "skeleton_key", Text: "The key was in the window display all along, propped behind the copper kettle, where anyone who knew about the loose pane could reach in from the street. It had stood there long enough to leave its own shadow in the dust."},
			{Text: "But the lock had been changed. Claire bent to look and saw that the frost on the inside of the pane wasn't frost. Someone had etched the glass, square by square, with numbers cut fine along the edges. A clockmaker's joke. A lock you open by looking."},
		},
		End: []Page{
			{Text: "The last square cleared, and the pattern stood out plain against the lamplight. Claire pressed the glass where the picture told her to. Something heavy and well oiled slid back inside the door."},
			{Who: "On the back of the door, in pencil", Hand: true, Text: "Ruth, if I am late, wind the regulator and do not worry. E.H. 22 Dec."},
			{Text: "Claire stood in the doorway a long minute. A man running off with a stolen fortune does not usually leave instructions about the clocks."},
		},
		Journal: "Elias left his wife a note on December 22. He expected to come home."},

	{Title: "The Clockmaker's Bench", Place: "workshop", Where: "Hartwell's workshop · that evening", Mode: modeNames, Goal: "Go over the workbench", Key: "watch", Puzzle: "gears", PuzzleName: "The Regulator",
		Intro: []Page{
			{Text: "It smelled of brass and machine oil and cold. Every tool hung where a hand had left it. Two dozen clocks on the walls, all stopped, no two at the same hour."},
			{Text: "On a hook by the bench was his job book. The last entry was for the First Bank of Alder Falls: \"Store safe, time lock. Runs true. Fault is not in the lock.\" The words not in were underlined so hard the pencil had gone through."},
			{Text: "Most people see a mess on a workbench. Claire saw a man interrupted. She started at the left-hand edge."},
		},
		Middle: []Page{
			{Pic: "watch", Text: "The pocket watch was engraved inside the lid. \"E.H. from R. Till every bell has rung.\" It had stopped at 9:47. Not wound down: stopped, the hands bent together by a blow."},
			{Text: "Elias wouldn't have left it. Somebody had brought it back and hidden it here. Behind the bench the big regulator clock had its door ajar and its wheels in a heap on the shelf below, as if someone had pulled the train apart to get at whatever was behind it."},
			{Text: "Nothing in that clock would open until it ran."},
		},
		End: []Page{
			{Text: "The last wheel dropped onto its arbor and the whole train took up the load at once. The regulator ticked, thought about it, and ticked again. Below the dial a little brass drawer slid out, as it must have every week for its winding."},
			{Who: "A strip of paper from the time lock", Pic: "gear", Text: "A safe's time lock keeps a record, a needle scratching a paper wheel. Elias had cut this one out and saved it. It showed the store safe opened on December 22 at twelve minutes past six in the evening, by someone who had both keys."},
			{Text: "Two people held keys to that safe. One was the storekeeper, who spent that night in the hospital at Millbrook. The other was the chairman of the bell committee. Warren Pell, of the First Bank."},
			{Text: "And at a quarter to ten that night, wherever he was, something had struck Elias Hartwell's watch hard enough to stop it."},
		},
		Journal: "The time lock shows the safe was opened with keys at 6:12 PM. Warren Pell held a set. Elias's watch stopped at 9:47."},

	{Title: "The 9:47", Place: "depot", Where: "Alder Falls depot · December 20", Mode: modeRiddles, Goal: "Read the depot's riddles", Key: "ticket", Puzzle: "steam", PuzzleName: "Steam Heat",
		Intro: []Page{
			{Text: "The depot had been closed since 1981 and preserved by accident. The Historical Society met here twice a year and dusted around things. Its president, a Mrs. Dority, let Claire in and stood by the stove with her coat on."},
			{Text: "\"My father was stationmaster,\" she said. \"There was only the one train that night. The 9:47 out of Boston, sixty-three aboard. It never got here. He always said it stopped at the pass because a man with a lantern told it to. The railroad told him to stop saying that.\""},
			{Text: "Edith's old window was still barred. On the counter lay one of her slow-hour amusements: a card of riddles, each one about something in the room. Claire picked up the pencil."},
		},
		Middle: []Page{
			{Pic: "ticket", Text: "One unsold ticket, number 1224, folded into a square the size of a stamp. On the back, in Edith's hand: \"He ran UP the line. Not down it. He had the signal lantern. 9:15.\""},
			{Text: "\"She'd have put the rest in the parcel room,\" said Mrs. Dority, looking at the iron door behind the counter. \"It's frozen shut. It freezes every year. You'd have to get the radiators going, and nobody's had steam through those pipes since my father.\""},
			{Text: "Claire took off her gloves. Somewhere below them, the old boiler was still connected to something."},
		},
		End: []Page{
			{Text: "The pipes knocked, groaned, and began to tick with heat. Ice let go of the parcel room door a drop at a time. Inside was one shelf, and on it one box, addressed to nobody."},
			{Who: "Railway inquiry, January 1963. Not for release", Pic: "whistle", Text: "Snow slide across both tracks at Granite Pass. Automatic signal found not in working order, maintenance deferred. Train halted by hand lantern at 9:44 PM, forty yards from the slide. No injuries aboard. The person giving the signal was not found."},
			{Text: "Sixty-three people. Claire read the names on the passenger list, and the one at the bottom of the page: the director who signed the order to keep it quiet, to spare the line embarrassment. W. Pell."},
			{Text: "\"My father wasn't lying, then,\" said Mrs. Dority. She sat down on the bench. After a while she said, \"I'd like to have told him that.\""},
		},
		Journal: "Elias flagged down the 9:47 at Granite Pass and saved sixty-three people. Warren Pell, a railway director, buried the report."},

	{Title: "Credit and Cash", Place: "store", Where: "Alder Falls General Store · December 21", Mode: modeScrambled, Goal: "Unscramble the storekeeper's list", Key: "padlock", Puzzle: "safe", PuzzleName: "The Store Safe",
		Intro: []Page{
			{Text: "By morning the whole street knew. At the general store the talk stopped when Claire came in, and then, after a moment, it started again a little louder, which in Alder Falls amounts to a welcome."},
			{Text: "The safe that had held the bell fund was still in the back room. No one had opened it since the storekeeper died. The family had his stock list for the shelves, but he'd been a private man with a private system. He scrambled everything."},
			{Text: "\"Grandpa said if you could read his list you'd earned a look in his safe,\" said the girl at the register. She couldn't have been more than nineteen. \"Nobody ever has.\""},
		},
		Middle: []Page{
			{Pic: "padlock", Text: "The padlock came off the back-room hasp in Claire's hand. The safe was a squat black Hartford, waist high, with a row of brass dials and a new spring in its lock."},
			{Text: "New in 1962, anyhow. Elias had repaired it, and he'd left himself a way in. Turn the dials, try the handle, and little pins would rise to tell you how near you were. You could reason your way through it, if you were patient. She thought he must have been a very patient man."},
		},
		End: []Page{
			{Text: "The handle dropped. The door swung out with a sigh of old air. No money, of course. A ledger, and a folded page torn from another."},
			{Who: "The bell fund account", Pic: "coin", Text: "The fund's own book said eleven thousand four hundred dollars. The bank's copy, in Pell's writing, said nine. He had been borrowing from it since the spring. By Christmas he needed a thief."},
			{Who: "On the torn page", Hand: true, Text: "Counted the cash myself today when I set the lock. He means to empty it tonight and call it robbery. I have moved it somewhere he will never lift. If anything should happen, look under the voice of the town. E. Hartwell."},
			{Text: "So Pell had opened the safe at twelve minutes past six and found it bare. And from that hour on, he had every reason in the world to let people think Elias took it. In a way, Claire thought, he had."},
		},
		Journal: "Pell had been stealing from the bell fund. Elias moved the money to safety before Pell could fake a robbery."},

	{Title: "What Edith Kept", Place: "attic", Where: "Edith's attic · the longest night", Mode: modeLantern, Goal: "Search the attic by lantern", Key: "photograph", Puzzle: "alibi", PuzzleName: "Five Statements",
		Intro: []Page{
			{Text: "The storm came in at supper time and took the power with it. Claire found a lantern in the kitchen and stood at the foot of the attic stairs, listening to the house creak."},
			{Text: "There was one thing she still didn't understand. Edith had seen Elias run up the line with a lantern. She'd known he was a hero, or near enough. Why let a whole town call him a thief for sixty years?"},
			{Text: "She went up. The lantern made a small gold circle, and outside of it there was nothing at all."},
		},
		Middle: []Page{
			{Pic: "photograph", Text: "The top of the lane in the snow, that same December. On the back Edith had written five names, and under them: \"Mr. Pell took a statement from each of us. He told me what mine would say. Father worked for the bank.\""},
			{Text: "That was the answer, then. She'd been twenty-three, and frightened, and it had been her father's job. Claire sat down on a trunk. It was a small reason and a very large one."},
			{Text: "The statements were there too, all five, tied with kitchen string. They contradicted one another wherever Pell had touched them. But a lie has to fit in among true things, and Edith had underlined the true things."},
		},
		End: []Page{
			{Text: "Claire laid the last card down. Four people were where they said they were. One was not. At 9:47, with a train bearing down on Granite Pass, Warren Pell was in the general store with a ring of keys, turning the place over for money that wasn't there."},
			{Text: "The railway had telephoned the bank at nine o'clock to say the signal at the pass was dead. It was in the inquiry papers. The message was for Director Pell, and Director Pell was out. Elias must have heard the phone ring on and on across the lane."},
			{Text: "He'd answered it. And then he'd taken a lantern and run two miles uphill in a blizzard."},
			{Who: "The last page of Edith's diary", Hand: true, Pic: "locket", Text: "Ruth had a daughter in February and named her June, because she said she wanted one warm thing. I have paid for the lights in the shop window. It is not enough. It was never going to be enough."},
		},
		Journal: "Pell was at the store with the keys at 9:47, not at the chapel as he swore. Edith was forced to keep silent, and paid for the shop's lights ever after."},

	{Title: "The Voice of the Town", Place: "chapel", Where: "St. Alban's Chapel · December 23", Mode: modeMixed, Goal: "Search the chapel by riddle and outline", Key: "handbell", Puzzle: "window", PuzzleName: "The Rose Window",
		Intro: []Page{
			{Text: "Look under the voice of the town. It took Claire until four in the morning, and then she sat straight up in bed."},
			{Text: "The bell had come by rail that autumn of 1962, nine hundred pounds of bronze cast in 1889. It was never hung. With the money gone there was no way to pay for the frame. It had sat on its timbers in the corner of the chapel ever since, and children were told not to climb on it."},
			{Text: "Reverend Cole's son had the pulpit now, and he was seventy. He unlocked the door before Claire finished explaining. \"My father always said that Elias was the last man in here that day,\" he said. \"He thought he'd come to pray. I expect he had.\""},
		},
		Middle: []Page{
			{Pic: "handbell", Text: "Tied to the handle of the altar bell was a paper tag, brown as tea. \"When the window is right the light will show you.\" It was Elias's writing, small and square."},
			{Text: "Claire looked up. She'd thought the great window was only a jumble, an old repair done badly. It wasn't. The rings of glass were set in a frame of clockwork, one inside another, and somebody had turned them out of true."},
		},
		End: []Page{
			{Text: "The final ring clicked home. There was the valley in colored glass, the chapel, the lane, and over it all a star. The low sun came through the star in one white bar and fell across the floor to the great bell, and stopped at a gap in the timbers no wider than a hand."},
			{Who: "Inside the bell", Pic: "music_box", Text: "A cash box. Eleven thousand four hundred dollars in 1962 bills, less nothing. Under them, a page from a job book."},
			{Who: "Elias's note", Hand: true, Text: "This belongs to Alder Falls. I have taken it from no one but a thief. The telephone is ringing at the bank and no one is there. If it is what I think it is I must go up to the pass. Ruth, I love you. Wind the clocks."},
			{Text: "They found him that spring, Claire learned later. A track crew, eleven miles down the river. The railroad paid for a stone with no name on it. By the time the sun had moved off the bell, the reverend was already on the telephone, and all over town people were putting on their coats."},
		},
		Journal: "The bell fund was inside the bell all along, with a note from Elias that clears his name."},

	{Title: "Christmas Morning", Place: "morning", Where: "The house on Frosted Lane · December 25", Mode: modeNames, Goal: "Get the parlor ready for company", Key: "jingle_bell", Puzzle: "bells", PuzzleName: "Ringing the Changes",
		Intro: []Page{
			{Text: "June Hartwell was sixty-one, a retired schoolteacher from Burlington with her father's square hands. Claire had reached her on the twenty-third. There was a silence on the line so long that she thought the call had dropped."},
			{Text: "\"My mother wound his clocks every Sunday till she died,\" June said finally. \"She never once said he was guilty. She never once said he wasn't, either. She just wound the clocks.\""},
			{Text: "She was coming on Christmas morning. So, it turned out, was everyone else. Volunteers had worked through two nights to hang the bell. And Claire's parlor looked like an estate sale. She had an hour."},
		},
		Middle: []Page{
			{Pic: "jingle_bell", Text: "They came in stamping snow off their boots. Mrs. Dority with a pie. The girl from the store. The reverend. A tall, embarrassed man of forty who said his name was Tom Pell, and that the bank would be paying for the bell frame, and for a stone with a name on it, and that he was sorry, which he knew was not the same thing."},
			{Text: "June looked at him for a while. Then she handed him a cup of coffee."},
			{Text: "At eleven they all walked up to the chapel. Five old bells had hung in the tower since the beginning. Now there were six, and nobody living had ever heard them together. \"They've been put on the ropes in the wrong order,\" the reverend said, looking up. \"Rounds go from the lightest to the heaviest. Does anyone here know how to ring changes?\""},
		},
		End: []Page{
			{Text: "One after another, light to heavy, they came down the scale, and last of all came the great bell, late by sixty years. You could feel it in the floor. You could feel it in your teeth. All down the valley doors opened, and people stood out in the snow in their slippers and listened."},
			{Text: "June had the watch in her hand. Claire had given it to her on the walk up. She held it to her ear, though it hadn't run since before she was born, and then she laughed, and wiped her face, and began to wind it."},
			{Text: "The buyer's papers were still on Edith's desk that evening, with a pen beside them. Claire moved them to the fire. She made a fresh pot of coffee, turned to a clean page in her notebook, and wrote at the top, in the place where the price went:"},
			{Hand: true, Text: "Not for sale."},
		},
		Journal: "Elias Hartwell's name was cleared. The bell rang on Christmas morning, and Claire kept the house."},
}

var riddles = map[string]string{
	"whistle": "One breath from me, and the whole platform moves.", "ticket": "I'm worthless until I'm sold and useless once I'm punched.", "watch": "Two hands and a face, and I live in a pocket.", "binoculars": "Two eyes for your two eyes.",
	"camera": "I blink once and remember forever.", "fountain_pen": "I drink from a well but only ever speak on paper.", "compass": "However you turn me, I keep my opinion.", "spectacles": "I've no sight of my own, yet I lend it.",
	"harmonica": "Breathe in or breathe out, and I'll sing either way.", "pocketknife": "I fold my tooth away when I'm done.", "coin": "A head and a tail, but never a body.", "letter": "I travel sealed and am finished when I'm opened.",
	"domino": "Knock me down and my neighbors follow.", "violin": "Four strings, a waist, and no voice without a bow.", "trumpet": "I wake the whole camp, and not one of them thanks me.", "corkscrew": "I go in circles to get the good out.",
	"skeleton_key": "Named for bones, but I only ever trouble locks.", "playing_card": "A lady with a heart, fifty-one to keep her company.", "matchbox": "Forty little heads, and every one hot-tempered.", "stamp": "I go around the world and stay in one corner.",
	"pipe": "I have a bowl but no soup, and a stem but no flower.", "toy_train": "I've never once been late, and never once been anywhere.", "ring": "No beginning, no end, and a very expensive middle.", "mitten": "One thumb, no fingers, and usually missing its twin.",
	"feather": "I've left the bird behind, but I'd still rather float.", "photograph": "I hold a moment still, so long as you keep me from the sun.", "handbell": "I hang my tongue out, and people come running.",
	"locket": "A heart that opens on a hinge.", "horseshoe": "I'm lucky on a door, though not for the one who lost me.", "gear": "All teeth, and I never bite; I only pass things along.", "star_ornament": "I shine at the top and never once at noon.",
	"tuning_fork": "I know only one note, but I'm always right about it.", "holly": "I keep my berries and defend them.", "cardinal": "I wear my red coat straight through the snow.", "ribbon_spool": "I leave my mark in wax and take none away.",
	"pinecone": "I'm a hundred small doors, shut against the damp.", "lantern": "I carry a fire through the storm in a house of glass.", "jingle_bell": "Five of us on a strap, and the horse does the playing.", "hourglass": "Turn me over and I start all over again.",
	"nutcracker": "A wooden soldier with a very strong opinion about walnuts.", "thimble": "I'm a helmet for the smallest battles.", "snow_globe": "My weather is entirely up to you.",
}
