// THE LAST BELL — chapter one
VAR kept_ledger = false
VAR odile_aboard = false
VAR knows_drowned_light = false
VAR said_afraid = false

-> quay

=== quay ===
The ferry is late, and the harbour has stopped pretending otherwise. Lamps go out along the customs house one at a time, from the seaward end.
Odile Marsh stands at the ticket window with a ledger under her coat. She was harbourmaster until Tuesday.
ODILE: You're the relief pilot. You're young. Were you told anything?
* [Admit you're frightened]
    ~ said_afraid = true
    PILOT: Only that the last one quit. I've been sick twice since the train.
    ODILE: Good. The ones who weren't sick are the ones we rang bells for.
* [Make a joke of it]
    PILOT: They told me the pay was regular.
    ODILE: It is. So are the funerals.
- She looks past you at the water.
-> ledger

=== ledger ===
ODILE: They'll ask you for this. The company men, at the other side. It has every sailing they told me not to write down.
She holds out the ledger. Rain finds the ink immediately.
* [Take the ledger and hide it]
    ~ kept_ledger = true
    You put it inside your shirt. It is colder than the rain.
    ODILE: Then you're in it now, same as me.
* [Refuse to carry it]
    PILOT: If they find that on me I'm finished.
    ODILE: Yes. That's what it's like.
    She folds it back under her coat without hurry.
- -> wen_hub

=== wen_hub ===
Wen, the deckhand, is coiling a rope that is already coiled.
- (ask)
* [Ask about the missing boat]
    PILOT: The Corrie. What happened to her?
    WEN: Went out on a clear night with eleven aboard. Bell rang nine times. Then it didn't.
* [Ask what the bells are for]
    WEN: There's three of them, up at the chapel. Somebody has to ring all three before we cast off, so the far side knows to look for us. Nobody has. I'd go, but I'd not come back down.
    -> bells_quest
* [Ask about the light on the point]
    ~ knows_drowned_light = true
    WEN: Old hands call it the Drowned Light. It's a wrecker's lamp. You see it green, you steer away from it, whatever the chart says.
* {CHOICE_COUNT() < 3} [Leave him to his rope]
    WEN: Somebody has to ring the chapel bells before you cast off. All three. And mind the step. It isn't there.
    -> bells_quest
- -> ask

=== bells_quest ===
{not knows_drowned_light: WEN: And if you see a green light off the point, steer away from it. Chart's wrong. They call it the Drowned Light.}
~ knows_drowned_light = true
You climb to the chapel. The three bells hang in an open frame, and the ropes are wet on the inside, where rain can't reach.
You ring them, one, two, three. Far out, something answers with a fourth.
-> boarding

=== boarding ===
Odile has followed you as far as the gangway.
* [Ask her to come with you]
    ~ odile_aboard = true
    PILOT: You know the crossing. I don't.
    ODILE: I know it well enough to have retired.
    She steps aboard anyway, and the ferry settles by more than her weight.
* [Tell her to stay ashore]
    PILOT: Somebody should be here if we aren't there.
    ODILE: Somebody always is.
    She stays under the last lamp. You can see her for a long time.
- -> crossing

=== crossing ===
Midway, the engine note drops. A light stands off the point, steady and green.
{odile_aboard: ODILE: Don't look at it. Look at what it wants you to do.|You hear Odile's voice only as you remember it: every sailing they told me not to write down.}
* [Steer away from the green light]
    You put the wheel hard over. The chart says rock. The hull says water.
* [Hold the charted course]
    The chart takes you straight down the green. The keel touches, once, like a knuckle on a door, and lets you go.
- -> far_side

=== far_side ===
Company men are waiting on the far quay with dry coats and one umbrella.
MR. FELL: Did the harbourmaster give you anything?
{kept_ledger:
    The ledger has warmed against your ribs. Fell looks at your shirt, and at the way you are standing.
    PILOT: She gave me a crossing.
    FELL: We'll talk about that tomorrow.
- else:
    PILOT: She offered. I said no.
    FELL: Sensible. That's what the last one said, the first night.
}
{said_afraid: You are not sick this time. You notice that, and wish you hadn't.}
Behind you, across all that water, a bell rings nine times. Then it doesn't.
-> END

=== on_player_idle ===
The rope creaks. Somewhere under the quay, a boat that isn't tied to anything knocks twice.
-> DONE
