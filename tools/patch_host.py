"""Small, checked DEX compatibility patch for the original v0.1.5 host.

Keep the original overlay's non-focusable window and drag/control behavior.
Only the four native toolbar button layout parameters and the button padding
are changed. Every instruction replacement preserves code size and offsets;
unknown source DEX versions fail closed rather than patch arbitrary bytes.
"""
import hashlib
import struct

ORIGINAL_DEX_SHA256 = 'e402dd1bd0efd658187259102b44595420c333a724d44e853399619e9b561b42'
BUTTON_CODE = 0xf64
PADDING_AT = 0xfa8
HEIGHTS = (0x10fc, 0x112e, 0x1160, 0x1192)

def words(*values):
    return struct.pack('<' + 'H' * len(values), *values)

def replace_exact(data, offset, before, after):
    if len(before) != len(after) or data[offset:offset+len(before)] != before:
        raise ValueError(f'Unexpected native instructions at {offset:#x}')
    data[offset:offset+len(before)] = after

def patch_overlay_toolbar(original):
    if hashlib.sha256(original).hexdigest() != ORIGINAL_DEX_SHA256:
        raise ValueError('Unsupported original DEX; refusing to patch')
    data = bytearray(original)
    # OverlayService.button(String,int): register count=8, ins=3, outs=2.
    # Android Button theme padding was consuming the 32dp fixed height.
    # Reuse the existing six code units occupied by explicit 14sp text size:
    # const/4 v1, 0; invoke-virtual {v0,v1,v1,v1,v1}, View.setPadding(IIII)V;
    # nop; nop. Keep the text/background colors and theme text size.
    replace_exact(data, BUTTON_CODE+4, words(2), words(5))
    replace_exact(data, PADDING_AT,
                  words(0x0114,0x0000,0x4160,0x206e,0x004c,0x0010),
                  words(0x0112,0x516e,0x0032,0x1110,0,0))
    # OverlayService.createPanel(): four weighted native buttons. Use actual
    # LayoutParams.WRAP_CONTENT (-2), not dp(-2), allowing the system's font
    # metrics/minimum touch height to determine a safe row height.
    for at in HEIGHTS:
        replace_exact(data, at,
                      words(0x0413,32,0x206e,0x0057,0x004b,0x040a),
                      words(0x0413,0xfffe,0,0,0,0))
    return bytes(data)
