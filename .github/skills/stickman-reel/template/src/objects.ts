// The drawn objects of this reel: name -> the inside of an <svg viewBox="0 0 400 400"> (everything but the <svg> tag).
// Scenes show one with <Obj name="..." /> (props.tsx). In the Action this file is written by
// pipeline/stick/generate_stick_reel.py: the scene writer lists the objects its scenes need (objects.json) and each one
// is drawn by its own LLM call. The two below belong to the EXAMPLE (Venus, see ../objects.json).
export const OBJECTS: Record<string, string> = {
  asteroid:
    '<path d="M250 70 C330 20 380 60 372 130 C330 110 300 130 262 150 Z" fill="#FF8C42" stroke="#141414" stroke-width="6" stroke-linejoin="round"/>' +
    '<path d="M270 95 C320 62 352 82 350 118 C322 108 300 120 280 132 Z" fill="#FFD93D" stroke="#141414" stroke-width="5" stroke-linejoin="round"/>' +
    '<path d="M92 190 C80 130 130 92 190 100 C250 92 300 130 304 196 C320 262 262 318 196 312 C128 322 86 262 92 190 Z" fill="#9AA3AF" stroke="#141414" stroke-width="6" stroke-linejoin="round"/>' +
    '<ellipse cx="160" cy="170" rx="30" ry="24" fill="#6B7380" stroke="#141414" stroke-width="5"/>' +
    '<ellipse cx="232" cy="236" rx="24" ry="19" fill="#6B7380" stroke="#141414" stroke-width="5"/>' +
    '<circle cx="150" cy="252" r="13" fill="#6B7380" stroke="#141414" stroke-width="5"/>' +
    '<circle cx="244" cy="154" r="10" fill="#6B7380" stroke="#141414" stroke-width="4"/>' +
    '<path d="M118 150 C132 124 156 114 180 114" fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity="0.7"/>',
  thermometer:
    '<rect x="165" y="30" width="70" height="250" rx="35" fill="#ffffff" stroke="#141414" stroke-width="6"/>' +
    '<circle cx="200" cy="310" r="62" fill="#ffffff" stroke="#141414" stroke-width="6"/>' +
    '<rect x="168" y="236" width="64" height="40" fill="#ffffff"/>' +
    '<rect x="186" y="70" width="28" height="230" rx="14" fill="#FF5252"/>' +
    '<circle cx="200" cy="310" r="44" fill="#FF5252"/>' +
    '<path d="M250 80 H280 M250 125 H270 M250 170 H280 M250 215 H270" fill="none" stroke="#141414" stroke-width="6" stroke-linecap="round"/>' +
    '<circle cx="184" cy="296" r="11" fill="#ffffff" opacity="0.7"/>' +
    '<path d="M95 120 q-16 22 0 44 t0 44" fill="none" stroke="#FF8C42" stroke-width="7" stroke-linecap="round"/>' +
    '<path d="M125 100 q-16 22 0 44 t0 44" fill="none" stroke="#FF8C42" stroke-width="7" stroke-linecap="round"/>',
};
