# Cellsheet
Cellsheet application ported to the Evo.

Excel on a calculator i guess(minus the formulas, boo hoo)

## Features
 - scrollable spreadsheet with cell editing
 - persistent storage with custom serialization format for TI's builtin OS lists
 - dirty cell rendering so it doesn't crawl like molasses
 - up to 16 characters per cell(trust me, it's for your own good)
 - runs on both the CE and Evo(memory might be an issue on the CE and that is not my fault, just don't create data too far out in terms of columns `¯\_(ツ)_/¯`)

## Usage (Calculator)
1. Upload `main.py` and `storage.py` to your calculator with [webTILP](https://tiplanet.org/scripts/webtilibs/webtilp.html).
2. Open up your calculator and press the `prgm` key and nav to `Python App`. Have `MAIN` selected in the blue selection box and press enter
3. Profit! (disclaimer, you are not turning out profits with this app unless you are an accountant or something)

## Controls
 - Arrow keys: navigate thruout the cells and scrolling
 - Enter: enter edit mode and to confirm your input and exit to selection mode again
 - Alpha: toggle the input of letters and other characters marked the same color as your alpha key(fun fact, they differ with calculator color, but typically green)
 - 2nd: toggle the input of special characters marked the same color as your 2nd key(Typically blue)
 - Del: Backspace while editing
 - Clear: clear the selected cell or input buffer
 - Mode: Save and exit
## Notes
 - Formulas are not in this application. (and don't rely on me to add it, though i might)
 - Already said this: cells are limited to 16 characters each
 - Storage uses my custom format because storage of strings in lists was apparently too much to ask of TI
 - The storage library can be used for your own projects if you'd like, it's simply storage.save([[3d list]], "name") and storage.load("name"), and names can be 1 letter at most because of metadata needed
 - You should read the comments in the source code... or just don't...
## Attributions
 - AI assisted with various GUI alignment tasks and viewport diffing(JUST READ THE SOURCE CODE!!!!)
 - Most code was written and tested by me
 - JUST READ THE SOURCE CODE!!!!