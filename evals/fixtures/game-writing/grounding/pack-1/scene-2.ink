VAR lifted = false
-> start
=== start ===
Your first night on the desk. The manager has shown you the keys, the kettle and the fire door, and gone home.
"One thing," she said, with her coat already on. "If room nine rings, you can answer it or you can let it ring. I've done both." She didn't say which was worse.
It is ten past three. There is no room nine on the key wall. The hooks go from eight to ten.
The telephone rings. The little light beside the 9 is on.
* [Answer it.]
    ~ lifted = true
    You lift the receiver. Someone is breathing the way people breathe when they are trying not to be heard.
    "Is she gone?" a child whispers.
    -> later
* [Let it ring.]
    It rings eleven times. You count. When it stops, the light stays on.
    -> later
=== later ===
In the morning the manager hangs up her coat and looks at the telephone before she looks at you.
{lifted: "You answered," she says. "So did I, the first time."|"You let it ring," she says. "Good. Or not good. I never decided."}
-> END
