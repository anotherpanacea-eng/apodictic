VAR said = ""
-> day_one
=== day_one ===
Oba drives with one wrist on the wheel. The urn is belted into the back seat.
OBA: People keep asking me what he was like. I've started saying "tall."
* [Tell her he was difficult.]
    ~ said = "difficult"
    OBA: Ha! He was. God, he was. You're the first one who's said it.
    -> road
* [Tell her he was kind to you.]
    ~ said = "kind"
    OBA: Was he? Good. I'd wondered where he was spending it.
    -> road
* [Say nothing and look at the road.]
    ~ said = "quiet"
    OBA: That's all right. He never answered either.
    -> road
=== road ===
OBA: There's a place in Tennant that does pies. We're stopping. He hated stopping.
-> day_two
=== day_two ===
The next evening, on the headland, there are eleven people and a priest who never met him. Oba unfolds a piece of paper, looks at it, and folds it up again.
{
- said == "difficult":
    OBA: My father was a difficult man. A friend told me I was allowed to say so.
- said == "kind":
    OBA: My father was kind to people. I had to be told. I'm glad somebody told me.
- else:
    OBA: My father and I once drove nine hundred miles without a word. I used to think that was a bad thing.
}
The wind takes most of it. She says the rest to the urn.
-> END
