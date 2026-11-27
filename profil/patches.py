# Beyond Good & Evil - 20th Anniversary Edition (0100E0A01DD20000): the rewriter's patches of this game's own builds (dm/tools/patch_nso.py, "Registered patches").
# The game has no frame step stubs: FRAME_STEP only gives its main the state page that the screen shape stub reads (DM_SCREEN_ASPECT, loader.c); with DM_SCREEN_ASPECT
# unset the page stays zero and the stub runs the original instructions.
import struct
from nso_asm import ADRP, B

# Screen shape. The engine (Ubisoft's Jade) takes its sizes from Config/BGE.ini ([Display] WindowWidth/Height_Switch_Docked 1920x1080, RenderWidth/Height_Switch_Docked 1600x900,
# the _Handheld pairs, and [LevelRenderResolution]'s per-level render sizes) and every one of them goes through two setters of the display globals at main+0x12d3c30:
#   main+0x982f10 (w0 width, w1 height) the render size (+0xdc), main+0x982f60 (w0, w1) the window size (+0xe4)
# and its viewport and projection (main+0x917440, main+0x96e994, main+0x94866c) take the picture's height / width from a table of four floats at main+0x12d391c indexed by
# [Display] ScreenRatio (0 custom, 1 square, 2 4/3, 3 16/9 = 0.5625, the shipped value). The field of view is horizontal, so a taller picture shows more above and below.
# Checked with a BGE.ini of 1920x1440 / 1600x1200 / ScreenRatio=2 in a DM_ROMFS_OVERLAY: a 4:3 picture with nothing stretched; ScreenRatio=3 with the same window stretches.
# So: both setters take height = width x the output's height / 1920 (state +0x48, 1344 at 1.43: 1920 → 1344, 1600 → 1120, 1280 → 896), and the 16/9 entry of the table
# takes the output's height / 1920. A height of 0 (16:9) leaves everything as it is. x16 / x17, w9 and s16 / s17 are free at a function's entry
# The 2D interface follows the ScreenRatio index, not the sizes: with index 3 and a taller window the menu's texts spread by the window's height over 16:9's (128 px a line
# against their frames' 95 at 4:3) while the frames, the logo and the HUD's rings stay in a centred 16:9 band; with index 2 everything stays in that band, texts in their
# frames (checked on the Mac: only the index changed between the two). So a taller screen also takes index 2 where the display data's constructor stores the value read
# from BGE.ini (main+0x917be4, [DisplayData+0x1cc]; its only store), and both the 4/3 and the 16/9 entries of the table take the screen's own height / width
_TABLE_4_3, _TABLE_16_9 = 0x12d3924, 0x12d3928   # the table's entries 2 and 3

def screen_shape(ctx):
    here, emit, site, put, STATE = ctx.here, ctx.emit, ctx.site, ctx.put, ctx.state
    for at, what in ((0x982f10, 'render'), (0x982f60, 'window')):
        site(at, struct.pack('<I', ADRP(8, at, 0x12d3000)).hex())   # adrp x8, main+0x12d3000
        start = here(); emit(ADRP(16, here(), STATE))
        emit(0xb9404a11)   # ldr w17, [x16, #0x48]   the output's height (0 = 16:9)
        emit(0x34000151)   # cbz w17, orig
        emit(0x1b117c01)   # mul w1, w0, w17         height = width x the output's height / 1920
        emit(0x5280f009)   # mov w9, #1920
        emit(0x1ac90821)   # udiv w1, w1, w9
        emit(0x1e230230)   # ucvtf s16, w17
        emit(0x1e230131)   # ucvtf s17, w9
        emit(0x1e311a10)   # fdiv s16, s16, s17      the picture's height / width
        emit(ADRP(9, here(), _TABLE_16_9 & ~0xfff))
        emit(0xbd092530)   # str s16, [x9, #0x924]   the ScreenRatio table's 4/3 entry
        emit(0xbd092930)   # str s16, [x9, #0x928]   and its 16/9 entry
        emit(ADRP(8, here(), 0x12d3000))   # orig: adrp x8, main+0x12d3000
        emit(B(here(), at + 4))
        put(at, [B(at, start)], f'{what} size setter: the height of the screen\'s shape, and the 4/3 and 16/9 entries of the ScreenRatio table')
    at = 0x917be4
    site(at, '68ce01b9')   # str w8, [x19, #0x1cc]
    start = here(); emit(ADRP(16, here(), STATE))
    emit(0xb9404a11)   # ldr w17, [x16, #0x48]   the output's height (0 = 16:9)
    emit(0x34000051)   # cbz w17, orig
    emit(0x52800048)   # mov w8, #2              the index whose interface stays whole in a taller picture
    emit(0xb901ce68)   # orig: str w8, [x19, #0x1cc]
    emit(B(here(), at + 4))
    put(at, [B(at, start)], 'display data constructor: ScreenRatio index 2 on a screen taller than 16:9')
    ctx.capabilities.add('SCREEN_ASPECT')

FRAME_STEP = {
    '505d9b393fb14e661366433c3b7871d6': screen_shape,   # 1.0.0 (v0) main
}
