SkyCastle is a tool that sends DMs to one target user using multiple tokens at once.
Put tokens in token.txt, one per line. Bot tokens or user tokens both work. Lines starting with # are ignored.
When you run it, a menu shows up.
01 uses only the first token and sends one message to that user.
02 runs every token in token.txt at the same time. You enter the same user ID, the message, wait time before the first send, delay between sends per bot, how many times each bot should send, and whether to append the bot name and number to the message.
03 checks whether the tokens can log in.
04 shows the loaded tokens with the middle masked.
H is help, V is version, 00 exits.
Under the hood each token gets its own session, opens a DM channel, then posts messages. If rate limited it waits for the retry_after value and tries again. Activity is written to skycastle_dm.log.
Needs Python 3.9+ and requests. rich is optional — nicer output if present, still runs without it.
Version 1.4.2

made by - verytft(snie0)