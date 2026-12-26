"""The words a low-poly stage plan may use, and what a writer's other words are taken to mean.

The lists mirror the engine (.github/skills/low-poly/engine/web: places.js, tracks.js, props.js, people.js, creatures.js);
pipeline/tests/test_lowpoly.py checks that they still agree.
"""
import re

PLACES = ['street', 'room', 'lab', 'forest', 'field', 'desert', 'snow', 'beach', 'city', 'space', 'arena', 'cave', 'void']
LIGHTS = ['day', 'dusk', 'night']
EFFECTS = ['rain', 'snow', 'embers', 'leaves', 'bubbles', 'dust', 'stars', 'fog']
MARKS = ['far-left', 'left', 'center', 'right', 'far-right', 'back-left', 'back', 'back-right', 'front-left', 'front', 'front-right', 'air']
SIZES = ['tiny', 'small', 'normal', 'big', 'huge', 'giant']
CAMERAS = ['wide', 'front', 'close', 'low', 'high', 'orbit', 'push', 'follow']
VERBS = ['idle', 'enter', 'exit', 'walk', 'run', 'dash', 'fly', 'float', 'land', 'jump', 'cheer', 'spin', 'turn', 'look', 'nod', 'no', 'grow', 'shrink', 'shake',
         'scared', 'glow', 'flash', 'sparks', 'charge', 'melt', 'rise', 'vanish', 'appear', 'swap', 'fall', 'down', 'up', 'hit', 'beam', 'throw', 'hold', 'drop', 'point', 'wave',
         'talk', 'think', 'surprise', 'laugh', 'sad', 'sleep', 'dance', 'explode', 'label', 'count', 'wear']
SHAPES = ['orb', 'capsule', 'crystal', 'cube', 'crate', 'chest', 'sword', 'shield', 'hammer', 'staff', 'gauntlet', 'ring', 'watch', 'helmet', 'crown', 'book', 'screen',
          'phone', 'card', 'sign', 'text', 'rocket', 'ufo', 'car', 'planet', 'moon', 'sun', 'cloud', 'star', 'heart', 'bolt', 'skull', 'bomb', 'fire', 'tree', 'rock',
          'house', 'tower', 'door', 'portal', 'egg', 'potion', 'coin', 'trophy', 'key', 'clock', 'bone', 'cage', 'table', 'bed', 'throne', 'mountain', 'pyramid', 'flag',
          'mirror', 'machine', 'statue', 'drop', 'mushroom', 'apple', 'bowl', 'eye']
SKY = {'planet', 'moon', 'sun', 'cloud', 'ufo'}          # props that hang high over the stage
PERSON = {'hairStyle': ['short', 'long', 'spiky', 'bun', 'bald', 'cap', 'hat', 'hood', 'helmet'],
          'face': ['neutral', 'happy', 'angry', 'scared', 'sad', 'evil', 'none'],
          'build': ['slim', 'normal', 'bulky'],
          'extras': ['cape', 'mask', 'glasses', 'crown', 'horns', 'ears', 'backpack', 'armor', 'scarf', 'belt', 'emblem', 'wings', 'tail', 'antenna', 'beard', 'halo',
                     'gloves', 'boots']}
PERSON_COLOURS = ['skin', 'hair', 'top', 'legs', 'shoes', 'accent', 'cape', 'eyeColor']
CREATURE = {'body': ['ball', 'biped', 'quad', 'snake', 'bird', 'fish', 'blob', 'ghost', 'robot', 'bug'],
            'ears': ['none', 'pointed', 'round', 'long', 'horns', 'antenna'],
            'tail': ['none', 'short', 'long', 'bolt', 'flame', 'fluffy'],
            'wings': ['none', 'small', 'bat', 'feather', 'insect'],
            'arms': ['none', 'stub', 'long', 'claws'],
            'eyes': ['dot', 'round', 'big', 'slant', 'glow', 'closed', 'one', 'none'],
            'mouth': ['none', 'line', 'smile', 'frown', 'open', 'grin', 'fangs', 'beak'],
            'brow': ['angry', 'sad'],
            'pattern': ['stripes', 'spots']}
CREATURE_COLOURS = ['color', 'belly', 'eyeColor']
NEED_OTHER = {'hit': 'jump', 'beam': 'glow', 'throw': 'wave', 'hold': None, 'wear': None, 'swap': 'flash'}   # verbs between two, and what is left of them alone
ARRIVE = ('enter', 'appear', 'fall')

SYN = {
    'kind': {'human': 'person', 'man': 'person', 'woman': 'person', 'boy': 'person', 'girl': 'person', 'hero': 'person', 'character': 'person', 'kid': 'person',
             'animal': 'creature', 'monster': 'creature', 'pokemon': 'creature', 'alien': 'creature', 'robot': 'creature', 'beast': 'creature', 'pet': 'creature',
             'object': 'prop', 'item': 'prop', 'thing': 'prop', 'device': 'prop', 'vehicle': 'prop', 'weapon': 'prop', 'building': 'prop'},
    'place': {'road': 'street', 'alley': 'street', 'town': 'street', 'village': 'street', 'sidewalk': 'street', 'house': 'room', 'home': 'room', 'bedroom': 'room',
              'kitchen': 'room', 'indoor': 'room', 'indoors': 'room', 'interior': 'room', 'office': 'room', 'school': 'room', 'classroom': 'room', 'shop': 'room',
              'laboratory': 'lab', 'spaceship': 'lab', 'ship': 'lab', 'base': 'lab', 'station': 'lab', 'factory': 'lab', 'workshop': 'lab', 'hospital': 'lab',
              'woods': 'forest', 'jungle': 'forest', 'swamp': 'forest', 'meadow': 'field', 'park': 'field', 'grass': 'field', 'grassland': 'field', 'farm': 'field',
              'garden': 'field', 'hill': 'field', 'hills': 'field', 'plain': 'field', 'plains': 'field', 'canyon': 'desert', 'wasteland': 'desert', 'dunes': 'desert',
              'ice': 'snow', 'arctic': 'snow', 'mountain': 'snow', 'mountains': 'snow', 'tundra': 'snow', 'winter': 'snow', 'ocean': 'beach', 'sea': 'beach',
              'island': 'beach', 'shore': 'beach', 'coast': 'beach', 'lake': 'beach', 'river': 'beach', 'water': 'beach', 'rooftop': 'city', 'roof': 'city',
              'skyline': 'city', 'metropolis': 'city', 'downtown': 'city', 'skyscraper': 'city', 'moon': 'space', 'planet': 'space', 'galaxy': 'space', 'orbit': 'space',
              'cosmos': 'space', 'universe': 'space', 'stadium': 'arena', 'gym': 'arena', 'battlefield': 'arena', 'ring': 'arena', 'pitch': 'arena',
              'colosseum': 'arena', 'tournament': 'arena', 'underground': 'cave', 'dungeon': 'cave', 'mine': 'cave', 'tunnel': 'cave', 'cavern': 'cave',
              'studio': 'void', 'blank': 'void', 'abstract': 'void', 'dark': 'void', 'darkness': 'void', 'nowhere': 'void', 'stage': 'void', 'dimension': 'void'},
    'light': {'morning': 'day', 'noon': 'day', 'afternoon': 'day', 'daytime': 'day', 'bright': 'day', 'sunny': 'day', 'sunset': 'dusk', 'evening': 'dusk',
              'dawn': 'dusk', 'sunrise': 'dusk', 'twilight': 'dusk', 'midnight': 'night', 'dark': 'night', 'nighttime': 'night', 'moonlight': 'night'},
    'effect': {'storm': 'rain', 'raining': 'rain', 'snowing': 'snow', 'blizzard': 'snow', 'sparks': 'embers', 'fire': 'embers', 'ash': 'embers', 'lava': 'embers',
               'leaf': 'leaves', 'petals': 'leaves', 'autumn': 'leaves', 'bubble': 'bubbles', 'underwater': 'bubbles', 'sand': 'dust', 'sandstorm': 'dust',
               'wind': 'dust', 'star': 'stars', 'sparkles': 'stars', 'sparkle': 'stars', 'magic': 'stars', 'mist': 'fog', 'smoke': 'fog', 'haze': 'fog', 'foggy': 'fog'},
    'mark': {'centre': 'center', 'middle': 'center', 'mid': 'center', 'behind': 'back', 'rear': 'back', 'background': 'back', 'foreground': 'front', 'sky': 'air',
             'above': 'air', 'up': 'air', 'top': 'air', 'farleft': 'far-left', 'farright': 'far-right', 'backleft': 'back-left', 'backright': 'back-right',
             'frontleft': 'front-left', 'frontright': 'front-right'},
    'size': {'little': 'small', 'short': 'small', 'child': 'small', 'kid': 'small', 'medium': 'normal', 'average': 'normal', 'regular': 'normal', 'large': 'big',
             'tall': 'big', 'massive': 'huge', 'enormous': 'huge', 'gigantic': 'giant', 'colossal': 'giant', 'titan': 'giant', 'mini': 'tiny', 'minuscule': 'tiny'},
    'camera': {'long': 'wide', 'establishing': 'wide', 'full': 'wide', 'far': 'wide', 'closeup': 'close', 'close-up': 'close', 'medium': 'close', 'zoom': 'close',
               'face': 'close', 'hero': 'low', 'below': 'low', 'top': 'high', 'overhead': 'high', 'above': 'high', 'bird': 'high', 'aerial': 'high',
               'rotate': 'orbit', 'around': 'orbit', 'circle': 'orbit', 'arc': 'orbit', 'pan': 'orbit', 'dolly': 'push', 'zoom-in': 'push', 'track': 'follow',
               'tracking': 'follow', 'chase': 'follow', 'straight': 'front', 'frontal': 'front'},
    'verb': {'stand': 'idle', 'wait': 'idle', 'stay': 'idle', 'arrive': 'enter', 'enters': 'enter', 'come': 'enter', 'leave': 'exit', 'leaves': 'exit', 'go': 'walk',
             'move': 'walk', 'approach': 'walk', 'step': 'walk', 'sprint': 'run', 'rush': 'run', 'charge-at': 'run', 'chase': 'run', 'flee': 'run', 'escape': 'run',
             'zoom': 'dash', 'teleport': 'dash', 'soar': 'fly', 'hover': 'float', 'levitate': 'float', 'descend': 'land', 'hop': 'jump', 'leap': 'jump',
             'bounce': 'jump', 'celebrate': 'cheer', 'win': 'cheer', 'victory': 'cheer', 'rotate': 'spin', 'twirl': 'spin', 'face': 'turn', 'watch': 'look',
             'stare': 'look', 'see': 'look', 'notice': 'look', 'agree': 'nod', 'yes': 'nod', 'refuse': 'no', 'disagree': 'no', 'enlarge': 'grow', 'expand': 'grow',
             'bigger': 'grow', 'evolve': 'grow', 'smaller': 'shrink', 'tremble': 'shake', 'shiver': 'shake', 'rumble': 'shake', 'quake': 'shake', 'vibrate': 'shake',
             'afraid': 'scared', 'fear': 'scared', 'panic': 'scared', 'frightened': 'scared', 'shine': 'glow', 'light': 'glow', 'power': 'glow', 'activate': 'glow',
             'aura': 'glow', 'blink': 'flash', 'burst': 'flash', 'spark': 'sparks', 'electric': 'sparks', 'zap': 'sparks', 'power-up': 'charge', 'powerup': 'charge',
             'dissolve': 'melt', 'flatten': 'melt', 'sink': 'melt', 'reform': 'rise', 'recover': 'rise', 'disappear': 'vanish', 'fade': 'vanish', 'hide': 'vanish',
             'reveal': 'appear', 'show': 'appear', 'spawn': 'appear', 'emerge': 'appear', 'summon': 'appear', 'transform': 'swap', 'become': 'swap', 'morph': 'swap',
             'change': 'swap', 'turn-into': 'swap', 'drop-in': 'fall', 'crash': 'fall', 'faint': 'down', 'collapse': 'down', 'die': 'down', 'lose': 'down',
             'defeated': 'down', 'knocked': 'down', 'stand-up': 'up', 'getup': 'up', 'attack': 'hit', 'punch': 'hit', 'kick': 'hit', 'strike': 'hit', 'fight': 'hit',
             'slash': 'hit', 'smash': 'hit', 'tackle': 'hit', 'bite': 'hit', 'shoot': 'beam', 'blast': 'beam', 'fire': 'beam', 'laser': 'beam', 'ray': 'beam',
             'scan': 'beam', 'zap-at': 'beam', 'toss': 'throw', 'launch': 'throw', 'give': 'throw', 'pass': 'throw', 'carry': 'hold', 'grab': 'hold', 'take': 'hold',
             'pick': 'hold', 'pickup': 'hold', 'lift': 'hold', 'put-on': 'wear', 'puton': 'wear', 'don': 'wear', 'equip': 'wear', 'catch': 'hold', 'use': 'hold', 'release': 'drop', 'aim': 'point', 'greet': 'wave',
             'hello': 'wave', 'bye': 'wave', 'goodbye': 'wave', 'speak': 'talk', 'say': 'talk', 'explain': 'talk', 'shout': 'talk', 'ask': 'think', 'wonder': 'think',
             'confused': 'think', 'question': 'think', 'shock': 'surprise', 'shocked': 'surprise', 'gasp': 'surprise', 'alert': 'surprise', 'smile': 'laugh',
             'giggle': 'laugh', 'happy': 'laugh', 'cry': 'sad', 'upset': 'sad', 'rest': 'sleep', 'nap': 'sleep', 'party': 'dance', 'blow-up': 'explode',
             'destroy': 'explode', 'boom': 'explode', 'shatter': 'explode', 'break': 'explode', 'caption': 'label', 'name': 'label', 'title': 'label', 'tag': 'label',
             'number': 'count', 'counter': 'count', 'score': 'count'},
    'shape': {'ball': 'orb', 'sphere': 'orb', 'energy': 'orb', 'core': 'orb', 'pearl': 'orb', 'bubble': 'orb', 'pokeball': 'capsule', 'poke': 'capsule',
              'monsterball': 'capsule', 'gem': 'crystal', 'stone': 'crystal', 'diamond': 'crystal', 'jewel': 'crystal', 'shard': 'crystal', 'box': 'cube',
              'block': 'cube', 'tesseract': 'cube', 'treasure': 'chest', 'blade': 'sword', 'katana': 'sword', 'lightsaber': 'sword', 'knife': 'sword',
              'mjolnir': 'hammer', 'axe': 'hammer', 'wand': 'staff', 'trident': 'staff', 'spear': 'staff', 'stick': 'staff', 'scepter': 'staff', 'pole': 'staff',
              'glove': 'gauntlet', 'fist': 'gauntlet', 'hand': 'gauntlet', 'omnitrix': 'watch', 'wristwatch': 'watch', 'bracelet': 'watch', 'device': 'watch',
              'mask': 'helmet', 'hat': 'crown', 'tiara': 'crown', 'scroll': 'book', 'notebook': 'book', 'comic': 'book', 'diary': 'book', 'pokedex': 'phone',
              'tv': 'screen', 'monitor': 'screen', 'console': 'screen', 'computer': 'screen', 'television': 'screen', 'arcade': 'screen', 'display': 'screen',
              'game': 'screen', 'tablet': 'phone', 'remote': 'phone', 'poster': 'card', 'photo': 'card', 'picture': 'card', 'letter': 'card', 'paper': 'card',
              'map': 'card', 'board': 'sign', 'billboard': 'sign', 'banner': 'sign', 'word': 'text', 'number': 'text', 'missile': 'rocket', 'spaceship': 'ufo',
              'saucer': 'ufo', 'ship': 'ufo', 'jet': 'rocket', 'plane': 'rocket', 'van': 'car', 'truck': 'car', 'bus': 'car', 'vehicle': 'car', 'earth': 'planet',
              'world': 'planet', 'globe': 'planet', 'lightning': 'bolt', 'thunder': 'bolt', 'electricity': 'bolt', 'skeleton': 'skull', 'grenade': 'bomb',
              'dynamite': 'bomb', 'flame': 'fire', 'campfire': 'fire', 'torch': 'fire', 'bush': 'tree', 'plant': 'tree', 'boulder': 'rock', 'meteor': 'rock',
              'asteroid': 'rock', 'home': 'house', 'hut': 'house', 'building': 'house', 'castle': 'tower', 'lighthouse': 'tower', 'gate': 'door', 'gateway': 'portal',
              'wormhole': 'portal', 'vortex': 'portal', 'rift': 'portal', 'bottle': 'potion', 'flask': 'potion', 'vial': 'potion', 'serum': 'potion', 'elixir': 'potion',
              'medal': 'coin', 'badge': 'coin', 'token': 'coin', 'money': 'coin', 'cup': 'trophy', 'prize': 'trophy', 'timer': 'clock', 'stopwatch': 'clock',
              'hourglass': 'clock', 'jail': 'cage', 'prison': 'cage', 'trap': 'cage', 'desk': 'table', 'chair': 'throne', 'seat': 'throne', 'hill': 'mountain',
              'volcano': 'mountain', 'banner-flag': 'flag', 'glass': 'mirror', 'reactor': 'machine', 'generator': 'machine', 'engine': 'machine', 'robot-arm': 'machine',
              'monument': 'statue', 'water': 'drop', 'tear': 'drop', 'blood': 'drop', 'raindrop': 'drop', 'fruit': 'apple', 'berry': 'apple', 'food': 'bowl',
              'ramen': 'bowl', 'soup': 'bowl', 'meal': 'bowl', 'eyeball': 'eye'},
    'hairStyle': {'none': 'bald', 'shaved': 'bald', 'ponytail': 'bun', 'messy': 'spiky', 'spikey': 'spiky', 'hooded': 'hood', 'beanie': 'cap', 'wizard': 'hat',
                  'cowboy': 'hat', 'straw': 'hat', 'armor': 'helmet', 'visor': 'helmet', 'normal': 'short'},
    'face': {'smile': 'happy', 'smiling': 'happy', 'calm': 'neutral', 'serious': 'neutral', 'mad': 'angry', 'furious': 'angry', 'afraid': 'scared',
             'worried': 'scared', 'crying': 'sad', 'grin': 'evil', 'villain': 'evil', 'smirk': 'evil', 'hidden': 'none', 'masked': 'none'},
    'build': {'thin': 'slim', 'skinny': 'slim', 'muscular': 'bulky', 'strong': 'bulky', 'big': 'bulky', 'heavy': 'bulky', 'fat': 'bulky', 'medium': 'normal'},
    'extras': {'cloak': 'cape', 'robe': 'cape', 'coat': 'cape', 'goggles': 'glasses', 'sunglasses': 'glasses', 'visor': 'glasses', 'bag': 'backpack',
               'pack': 'backpack', 'armour': 'armor', 'suit': 'armor', 'bandana': 'scarf', 'headband': 'scarf', 'logo': 'emblem', 'symbol': 'emblem', 'badge': 'emblem',
               'star': 'emblem', 'antennae': 'antenna', 'moustache': 'beard', 'elf': 'ears', 'pointed-ears': 'ears', 'glove': 'gloves', 'boot': 'boots',
               'horn': 'horns', 'wing': 'wings'},
    'body': {'round': 'ball', 'sphere': 'ball', 'upright': 'biped', 'humanoid': 'biped', 'standing': 'biped', 'dinosaur': 'biped', 'four-legged': 'quad',
             'dog': 'quad', 'cat': 'quad', 'wolf': 'quad', 'fox': 'quad', 'horse': 'quad', 'lion': 'quad', 'dragon': 'quad', 'turtle': 'quad', 'serpent': 'snake',
             'worm': 'snake', 'eel': 'snake', 'flying': 'bird', 'eagle': 'bird', 'shark': 'fish', 'whale': 'fish', 'slime': 'blob', 'jelly': 'blob',
             'spirit': 'ghost', 'phantom': 'ghost', 'mech': 'robot', 'android': 'robot', 'machine': 'robot', 'boxy': 'robot', 'insect': 'bug', 'spider': 'bug',
             'crab': 'bug', 'beetle': 'bug'},
    'ears': {'pointy': 'pointed', 'cat': 'pointed', 'fox': 'pointed', 'bear': 'round', 'mouse': 'round', 'rabbit': 'long', 'bunny': 'long', 'horn': 'horns',
             'antennae': 'antenna'},
    'tail': {'lightning': 'bolt', 'zigzag': 'bolt', 'fire': 'flame', 'burning': 'flame', 'bushy': 'fluffy', 'fox': 'fluffy', 'stub': 'short', 'small': 'short',
             'thin': 'long'},
    'wings': {'dragon': 'bat', 'demon': 'bat', 'leathery': 'bat', 'angel': 'feather', 'bird': 'feather', 'feathered': 'feather', 'fairy': 'insect',
              'butterfly': 'insect', 'tiny': 'small', 'big': 'bat', 'large': 'bat'},
    'arms': {'short': 'stub', 'small': 'stub', 'stubby': 'stub', 'claw': 'claws', 'clawed': 'claws', 'normal': 'long'},
    'eyes': {'small': 'dot', 'simple': 'dot', 'beady': 'dot', 'large': 'big', 'anime': 'big', 'cute': 'big', 'evil': 'slant', 'angry': 'slant', 'slanted': 'slant',
             'narrow': 'slant', 'glowing': 'glow', 'visor': 'glow', 'shut': 'closed', 'sleepy': 'closed', 'single': 'one', 'cyclops': 'one'},
    'mouth': {'happy': 'smile', 'sad': 'frown', 'teeth': 'grin', 'toothy': 'grin', 'evil': 'grin', 'fang': 'fangs', 'sharp': 'fangs', 'bill': 'beak',
              'neutral': 'line', 'flat': 'line', 'shout': 'open', 'roar': 'open'},
    'brow': {'mad': 'angry', 'evil': 'angry', 'fierce': 'angry', 'worried': 'sad'},
    'pattern': {'striped': 'stripes', 'stripe': 'stripes', 'spotted': 'spots', 'spot': 'spots', 'dots': 'spots'},
}
COLOURS = {'red': '#e0403c', 'blue': '#3a6ee0', 'green': '#3ac84a', 'yellow': '#f6d23a', 'orange': '#f08a1c', 'purple': '#7a54c0', 'violet': '#8a5ad8',
           'pink': '#f07ab0', 'black': '#1c1c24', 'white': '#f4f4f4', 'grey': '#8a94a4', 'gray': '#8a94a4', 'brown': '#8a5a34', 'gold': '#f2c84a', 'golden': '#f2c84a',
           'silver': '#c8ccd4', 'cyan': '#3ad0e0', 'teal': '#2aa89a', 'navy': '#2a3a8a', 'maroon': '#8a2a3a', 'lime': '#9ae03a', 'tan': '#d8b48a', 'beige': '#e8d8b8',
           'cream': '#f4ecd0', 'magenta': '#d04ac0', 'turquoise': '#3ad0c0', 'crimson': '#c8202c', 'indigo': '#4a3a9a', 'peach': '#f2c0a0', 'olive': '#7a8a3a'}


def pick(value, allowed, syn=None):
    """The word of `allowed` a writer's value stands for, or None: itself, a known other word for it, or a word of the
    phrase that is one. Of several the last counts, where English puts what is meant ("a dark jungle" is a jungle), and
    a listed word before another word for one ("dark forest" is the forest, not the dark)."""
    s = re.sub(r'[^a-z0-9 -]+', ' ', str(value if value is not None else '').lower()).strip()
    if not s:
        return None
    for cand in (s, s.replace(' ', '-'), s.replace(' ', '').replace('-', '')):
        if cand in allowed:
            return cand
        if syn and cand in syn:
            return syn[cand]
    parts = [w for w in reversed(re.split(r'[ -]+', s)) if w]
    return next((w for w in parts if w in allowed), None) or next((syn[w] for w in parts if syn and w in syn), None)


def colour(value):
    """'#rrggbb' for a hex colour, a short hex or a colour name ("dark blue" is blue), else None."""
    s = str(value if value is not None else '').strip().lower()
    m = re.fullmatch(r'#?([0-9a-f]{6})', s)
    if m:
        return '#' + m.group(1)
    m = re.fullmatch(r'#?([0-9a-f]{3})', s)
    if m:
        return '#' + ''.join(c * 2 for c in m.group(1))
    for w in reversed(re.findall(r'[a-z]+', s)):
        if w in COLOURS:
            return COLOURS[w]
    return None


def ident(value):
    """An id as the plan may write it ("Ash Ketchum", "the_omnitrix") in one form: lowercase letters, digits, underscores."""
    return re.sub(r'[^a-z0-9]+', '_', str(value if value is not None else '').lower()).strip('_')[:24]
