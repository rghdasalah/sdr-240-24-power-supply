Version 4
SymbolType CELL
RECTANGLE Normal -192 -224 192 224
TEXT 0 -72 Center 2 C4SEC
TEXT 0 -32 Center 1 secondary protection board
TEXT 0 -8 Center 1 CC loop, overload/CC timer,
TEXT 0 16 Center 1 OVP latch, DC-OK (real ICs)
WINDOW 0 -192 -248 Left 2
WINDOW 3 -96 -248 Left 2
WINDOW 39 -192 264 Left 1
SYMATTR Value C4SEC
SYMATTR Prefix X
SYMATTR Description Secondary protection board C4SEC (S3_LLC/C/C4_secprot.sub, doc 15 s4): LT1004 ref, LT1638 CC amp + monitor, LTC6702 comparators; pins in .subckt order
LINE Normal 224 -128 192 -128
PIN 224 -128 RIGHT 40
PINATTR PinName RTNS
PINATTR SpiceOrder 1
LINE Normal 224 -64 192 -64
PIN 224 -64 RIGHT 40
PINATTR PinName OUT1
PINATTR SpiceOrder 2
LINE Normal -128 -256 -128 -224
PIN -128 -256 TOP 40
PINATTR PinName K
PINATTR SpiceOrder 3
LINE Normal 64 -256 64 -224
PIN 64 -256 TOP 40
PINATTR PinName CCO
PINATTR SpiceOrder 4
LINE Normal -224 -128 -192 -128
PIN -224 -128 LEFT 40
PINATTR PinName VB
PINATTR SpiceOrder 5
LINE Normal 0 256 0 224
PIN 0 256 BOTTOM 40
PINATTR PinName SGND
PINATTR SpiceOrder 6
LINE Normal -224 64 -192 64
PIN -224 64 LEFT 40
PINATTR PinName FLA
PINATTR SpiceOrder 7
LINE Normal 224 128 192 128
PIN 224 128 RIGHT 40
PINATTR PinName DOK
PINATTR SpiceOrder 8
