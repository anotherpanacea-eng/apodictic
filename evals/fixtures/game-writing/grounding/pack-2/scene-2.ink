VAR chose = ""
-> start
=== start ===
The man behind the desk does not look up.
MAN: You're late. It doesn't matter. We've read the file and we're agreed on everything but this.
He squares a sheet of paper against the edge of the desk.
MAN: So. Copper or Lantern?
* [Copper.]
    ~ chose = "copper"
    MAN: Copper. You're sure.
    -> after
* [Lantern.]
    ~ chose = "lantern"
    MAN: Lantern. You're sure.
    -> after
=== after ===
He writes one word and blots it.
MAN: {chose == "copper": Then Copper goes tonight, and Lantern stays where she is.|Then Lantern goes tonight, and Copper stays where he is.} There's a car downstairs for you.
-> END
