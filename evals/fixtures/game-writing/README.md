# Game script fixture

One short chapter of a text-and-choice game, *The Last Bell*, as a flawed and clean pair. Each folder holds an ink
script, a string table and a context sheet. Both scripts compile and run to an ending in the ink compiler (inkjs 2.4.1,
300 random plays each), so a compiler catches none of the planted problems. All text is synthetic, written by Claude Opus 5.6.

`key.md` lists the eight planted problems and the features that must not be flagged. A reader being tested must not see
`key.md`, the twin or this file. Copy each folder under a neutral name first. These are data for occasional runs. No
validator or CI step reads them.
