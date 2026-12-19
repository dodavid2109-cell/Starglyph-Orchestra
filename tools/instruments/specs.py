"""Instrument specs for new Starglyph Orchestra recorded voices.

Each pitched spec lists where its source recordings come from, how to read
the note and dynamic out of each file name, the playable range, and how long
a note may ring before it is faded.  Kit specs map the star's five axes
(0, 36, 72, 108, 144 degrees) to one recording each, with optional
alternates ('36b' etc.) that the player alternates between.
"""

VCSL = 'https://raw.githubusercontent.com/sgossner/VCSL/master/'
RHODES = 'https://raw.githubusercontent.com/sfzinstruments/jlearman.jRhodes3d/master/'

LIC_VCSL = ('Versilian Community Sample Library (VCSL), Versilian Studios', 'CC0 1.0',
            'https://github.com/sgossner/VCSL')
LIC_RHODES = ('jRhodes3d by Jeff Learman (sfzinstruments)', 'CC0 1.0',
              'https://github.com/sfzinstruments/jlearman.jRhodes3d')
LIC_SULTAN = ('Sultan Sound free soundbank: Nigerian talking drum', 'Free download, no licence text (see notes)',
              'https://www.sultansound.com/freesounds.html')
LIC_FS = lambda who, pack: ('Freesound, ' + who + (' (' + pack + ')' if pack else ''), 'CC0 1.0', 'https://freesound.org/people/' + who + '/')

# ---------------------------------------------------------------- pitched
# dyn maps a captured velocity tag to 's' (soft take) or 'l' (loud take);
# tags mapped to None are skipped.  prefer picks one round robin.
PITCHED = [
  # ---------------- keys
  dict(key='piano', n='Grand piano', f='Keys', kind='pluck', lo=33, hi=96, cap=4.5,
       src='vcsl', dir='Chordophones/Zithers/Grand Piano, Steinway B/Sus/',
       rx=r'JHPiano_Sus_Close_(?P<note>[A-G]#?-?\d)_vl(?P<dyn>\d)_rr1', dyn={'2':'s','4':'l'}, lic=LIC_VCSL,
       desc='Steinway Model B grand, close microphones'),
  dict(key='upright', n='Upright piano', f='Keys', kind='pluck', lo=33, hi=96, oct=12, cap=4,
       src='vcsl', dir='Chordophones/Zithers/Upright Piano, Knight/Sustains/',
       rx=r'Player_vl(?P<dyn>\d)_rr1_(?P<note>[A-G]#?-?\d)', dyn={'1':'s','2':'l'}, lic=LIC_VCSL,
       desc='Knight upright piano, warm and a little honky'),
  dict(key='rhodes', n='Rhodes', f='Keys', kind='pluck', lo=36, hi=91, cap=4,
       src='rhodes', dir='jRhodes3d-mono/',
       rx=r'A_\d+__(?P<note>[A-G]#?\d)_(?P<dyn>\d)', dyn={'2':'s','4':'l'}, lic=LIC_RHODES, ext='.flac',
       desc='Rhodes Mark I stage piano'),
  dict(key='harpsi', n='Harpsichord', f='Keys', kind='pluck', lo=36, hi=84, oct=12, cap=3,
       src='vcsl', dir='Chordophones/Zithers/Harpsichord, English/Sustains/Normal/',
       rx=r'ZuckermannKitHarpsi_Normal_Sus_(?P<note>[A-G]#?\d)_rr1', dyn=None, lic=LIC_VCSL,
       desc='Zuckermann kit harpsichord, English style'),
  dict(key='pipeorgan', n='Pipe organ', f='Keys', kind='sus', lo=36, hi=88, oct=0, octfix=True, cap=4,
       src='vcsl', dir='Aerophones/Edge-blown Aerophones/Pipe Organ/Loud/',
       rx=r'Rode_Man3Open_(?P<note>[A-G]#?\d)', dyn=None, lic=LIC_VCSL,
       desc='Church pipe organ, open flue stop'),

  # ---------------- plucked strings
  dict(key='harp', n='Harp', f='Plucked strings', kind='pluck', lo=31, hi=96, cap=3.5,
       src='vcsl', dir='Chordophones/Composite Chordophones/Concert Harp/',
       rx=r'KSHarp_(?P<note>[A-G]#?\d)_(?P<dyn>mf|f|mp|p)\d', dyn={'mf':'s','mp':'s','p':'s','f':'l'}, lic=LIC_VCSL,
       desc='Concert pedal harp'),
  dict(key='dantranh', n='Dan tranh', f='Plucked strings', kind='pluck', lo=47, hi=84, oct=12, cap=3,
       src='vcsl', dir='Chordophones/Zithers/Dan Tranh/Normal/',
       rx=r'(?P<note>[A-G]#?\d)_(?P<dyn>mf|ff|f)_1', dyn={'mf':'s','f':'l'}, lic=LIC_VCSL,
       desc='Vietnamese 16-string zither'),

  # ---------------- woodwinds and free reeds
  dict(key='recorder', n='Alto recorder', f='Woodwinds', kind='sus', lo=65, hi=88, oct=12, cap=3.5,
       src='vcsl', dir='Aerophones/Edge-blown Aerophones/Baroque Alto Recorder/Sustain/',
       rx=r'AltRecorder_Sus_(?P<note>[A-G]#?\d)_rr1_Main', dyn=None, lic=LIC_VCSL,
       desc='Baroque alto recorder'),
  dict(key='ocarina', n='Ocarina', f='Woodwinds', kind='sus', lo=69, hi=88, oct=12, cap=3.5,
       src='vcsl', dir='Aerophones/Edge-blown Aerophones/Ocarina, Typical/Sustains/Sus/',
       rx=r'StdOcarina_Sus_(?P<note>[A-G]#?\d)', dyn=None, lic=LIC_VCSL,
       desc='Clay ocarina'),
  dict(key='tenorsax', n='Tenor sax', f='Woodwinds', kind='sus', lo=44, hi=79, oct=12, cap=3.5,
       src='vcsl', dir='Aerophones/Reed Aerophones/Tenor Saxophone/Non-Vibrato/',
       rx=r'BrettTenor_NV_Main_(?P<note>[A-G]#?\d)_vl(?P<dyn>\d)_rr1', dyn={'2':'s','3':'l'}, lic=LIC_VCSL,
       desc='Tenor saxophone, straight tone'),
  dict(key='harmonica', n='Harmonica', f='Woodwinds', kind='sus', lo=60, hi=96, oct=12, cap=3.5,
       src='vcsl', dir='Aerophones/Free Aerophones/Harmonica-Hohner-Special20-C/Sustains/Normal/',
       rx=r'Hohner-Special20_Normal_(?P<note>[A-G]#?\d)', dyn=None, lic=LIC_VCSL,
       desc='Hohner Special 20 diatonic harmonica in C'),

  # ---------------- mallets and bells
  dict(key='marimba', n='Marimba', f='Mallets & bells', kind='pluck', lo=41, hi=96, oct=12, cap=2.5,
       src='vcsl', dir='Idiophones/Struck Idiophones/Marimba/',
       rx=r'Marimba_hit_Outrigger_(?P<note>[A-G]#?\d)_(?P<dyn>soft|med|loud)_01', dyn={'med':'s','loud':'l'}, lic=LIC_VCSL,
       desc='Concert marimba'),
  dict(key='vibes', n='Vibraphone', f='Mallets & bells', kind='pluck', lo=53, hi=89, oct=12, cap=4,
       src='vcsl', dir='Idiophones/Struck Idiophones/Vibraphone/Soft Mallets/',
       rx=r'Vibes_soft_(?P<note>[A-G]#?\d)_v(?P<dyn>\d)_rr1_Main', dyn={'1':'s','2':'l'}, lic=LIC_VCSL,
       desc='Vibraphone, soft mallets'),
  dict(key='xylo', n='Xylophone', f='Mallets & bells', kind='pluck', lo=72, hi=100, oct=12, cap=1.6,
       src='vcsl', dir='Idiophones/Struck Idiophones/Xylophone/Medium Mallets/',
       rx=r'Xylo_Medium_(?P<note>[A-G]#?\d)_(?P<dyn>pp|ff)_01_far', dyn={'pp':'s','ff':'l'}, lic=LIC_VCSL,
       desc='Xylophone, medium mallets'),
  dict(key='glock', n='Glockenspiel', f='Mallets & bells', kind='pluck', lo=79, hi=108, oct=12, cap=3,
       src='vcsl', dir='Idiophones/Struck Idiophones/Glockenspiel/',
       rx=r'glock_(?P<dyn>soft|medium|loud)_(?P<note>[A-G]#?\d)_0\d', dyn={'medium':'s','loud':'l'}, lic=LIC_VCSL,
       desc='Orchestral glockenspiel'),
  dict(key='tubular', n='Tubular bells', f='Mallets & bells', kind='pluck', nomeasure=True, lo=60, hi=79, oct=12, cap=5,
       src='vcsl', dir='Idiophones/Struck Idiophones/Tubular Bells 1/',
       rx=r'chimes_(?P<note>[A-G]#?\d)_(?P<dyn>pp|p|f|ff|fff)_rr\d', dyn={'pp':'s','p':'s','f':'l','ff':'l','fff':'l'}, lic=LIC_VCSL,
       desc='Orchestral tubular bells (chimes)'),
  dict(key='handchimes', n='Hand chimes', f='Mallets & bells', kind='pluck', lo=60, hi=93, oct=12, cap=4,
       src='vcsl', dir='Idiophones/Struck Idiophones/Hand Chimes/',
       rx=r'sus_(?P<note>[A-G]#?\d)_r01_main', dyn=None, lic=LIC_VCSL,
       desc='Handbell choir chimes'),

  # ---------------- African
  dict(key='talkingdrum', n='Talking drum', f='African', kind='pluck', lo=None, hi=None, cap=1.2, glide=True,
       src='sultan', lic=LIC_SULTAN,
       desc='Nigerian talking drum (dundun / gangan): low, middle and high strokes, re-pitched per note, with the squeeze glide between notes'),
  dict(key='balafon', n='Balafon', f='African', kind='pluck', lo=60, hi=86, oct=12, cap=1.8,
       src='vcsl', dir='Idiophones/Struck Idiophones/Balafon/Traditional Mallet/',
       rx=r'EthnicXylo_tradM_(?P<note>[A-G]#?\d)_vl(?P<dyn>\d)_rr\d_Mid', dyn={'2':'s','3':'l'}, lic=LIC_VCSL,
       desc='West African gourd-resonated xylophone, traditional mallets'),
  dict(key='kalimba', n='Kalimba', f='African', kind='pluck', lo=43, hi=81, oct=12, cap=2.5,
       src='vcsl', dir='Idiophones/Plucked Idiophones/Kalimba, Tanzania/',
       rx=r'MBira3_pluck_Main_(?P<note>[A-G]#?\d)_k\d+(?:alt)?_50_100_rr2', dyn=None, lic=LIC_VCSL, measure=True,
       desc='Tanzanian kalimba (thumb piano)'),
  dict(key='mbira', n='Mbira', f='African', kind='pluck', lo=47, hi=84, oct=12, cap=2.5,
       src='vcsl', dir='Idiophones/Plucked Idiophones/Mbira dzaVadzimu Nyamaropa, Zimbabwe, Low B/',
       rx=r'MBira4_pluck_Main_(?P<note>[A-G]#?\d)_\d+_50_100_rr\d', dyn=None, lic=LIC_VCSL, measure=True,
       desc='Zimbabwean mbira dzaVadzimu, Nyamaropa tuning'),
  dict(key='nyunga', n='Nyunga nyunga', f='African', kind='pluck', lo=53, hi=77, oct=12, cap=2.5,
       src='vcsl', dir='Idiophones/Plucked Idiophones/Nyunga Nyunga, Mozambique, Low F/',
       rx=r'Mbira2_Normal_MainSpirit_(?P<note>[A-G]#?\d)_k\d+_vl3_rr\d', dyn=None, lic=LIC_VCSL, measure=True,
       desc='Mozambican nyunga nyunga mbira'),
]

# ---------------------------------------------------------------- kits
# each slot: list of (source, path) ; first is main, second (if any) is the
# alternate the player swaps to on repeated strokes.
def V(p): return ('vcsl', p)
def FS(id_, user, slug): return ('fs', (id_, user, slug))

KITS = [
  dict(key='dundun', n='Talking drum strokes', f='African', lic=LIC_SULTAN,
       desc='Five talking drum strokes: low, middle, high, the rising squeeze and the falling release',
       slots={'0':[('sultan','talkingdrum_lo_1.wav'),('sultan','talkingdrum_lo_5.wav')],
              '36':[('sultan','talkingdrum_mid_1.wav'),('sultan','talkingdrum_mid_3.wav')],
              '72':[('sultan','talkingdrum_hi_1.wav'),('sultan','talkingdrum_hi_3.wav')],
              '108':[('sultan','talkingdrum_lo_bend_1.wav'),('sultan','talkingdrum_lo_hi_bend.wav')],
              '144':[('sultan','talkingdrum_hi_desc.wav'),('sultan','talkingdrum_lo_double_1.wav')]}),
  dict(key='djembe', n='Djembe', f='African', lic=LIC_FS('domingus','Djembe Samples'),
       desc='Djembe: bass, tone, slap, flam and rim tick',
       slots={'0':[FS(54020,'domingus','DJEMBE_LO_KING'),FS(54018,'domingus','DJEMBE_LO_2')],
              '36':[FS(54021,'domingus','DJEMBE_MID_1'),FS(54022,'domingus','DJEMBE_MID_2')],
              '72':[FS(54014,'domingus','DJEMBE_HI_1'),FS(54015,'domingus','DJEMBE_HI_2')],
              '108':[FS(54013,'domingus','DJEMBE_DOBLE')],
              '144':[FS(54025,'domingus','DJEMBE_TICK')]}),
  dict(key='udu', n='Udu', f='African', lic=LIC_FS('iyankc',''),
       desc='Nigerian clay pot drum: the deep hole note, the body and the side',
       slots={'0':[FS(479245,'iyankc','Udu 1')], '36':[FS(479250,'iyankc','Udu 2')],
              '72':[FS(479249,'iyankc','Udu 3')], '108':[FS(479248,'iyankc','Udu 4')],
              '144':[FS(479247,'iyankc','Udu 5')]}),
  dict(key='shekere', n='Shekere & agogo', f='African', lic=('VCSL (agogo, shaker) and Freesound (shekere)', 'CC0 1.0', 'https://github.com/sgossner/VCSL'),
       desc='Agogo bells low and high, beaded shekere, shaker and claves',
       slots={'0':[V('Idiophones/Struck Idiophones/Agogo Bells/Agogo_Low_v2_rr1_Mid.wav')],
              '36':[FS(506383,'Sassaby','Shekere Hit'),FS(607221,'jonopodmore','Shekere Strike')],
              '72':[V('Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerDouble_Down_rr1.wav'),V('Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerDouble_Up_rr1.wav')],
              '108':[V('Idiophones/Struck Idiophones/Agogo Bells/Agogo_High_v2_rr1_Mid.wav')],
              '144':[V('Idiophones/Struck Idiophones/Claves/Claves1_Hit_v2_rr1_Mid.wav')]}),
  dict(key='congas', n='Congas & bongos', f='Drums & percussion', lic=LIC_VCSL,
       desc='Tumba, conga and quinto open tones, with high and low bongos',
       slots={'0':[V('Membranophones/Struck Membranophones/Conga/Tumba_HitN_v3_rr1_Sum.wav'),V('Membranophones/Struck Membranophones/Conga/Tumba_HitN_v3_rr2_Sum.wav')],
              '36':[V('Membranophones/Struck Membranophones/Conga/Conga_HitN_v3_rr1_Sum.wav'),V('Membranophones/Struck Membranophones/Conga/Conga_HitN_v3_rr2_Sum.wav')],
              '72':[V('Membranophones/Struck Membranophones/Bongos/BongoH_Hit1_v3_rr1_Mid.wav'),V('Membranophones/Struck Membranophones/Bongos/BongoH_Hit1_v3_rr2_Mid.wav')],
              '108':[V('Membranophones/Struck Membranophones/Conga/Quinto_HitN_v3_rr1_Sum.wav'),V('Membranophones/Struck Membranophones/Conga/Quinto_HitN_v3_rr2_Sum.wav')],
              '144':[V('Membranophones/Struck Membranophones/Bongos/BongoL_Hit1_v3_rr1_Mid.wav'),V('Membranophones/Struck Membranophones/Bongos/BongoL_Hit1_v3_rr2_Mid.wav')]}),
  dict(key='cajon', n='Cajon', f='Drums & percussion', lic=LIC_VCSL,
       desc='Cajon: bass, slap and edge',
       slots={'0':[V('Idiophones/Struck Idiophones/Cajon/Cajon_hit1_fff_rr1.wav'),V('Idiophones/Struck Idiophones/Cajon/Cajon_hit1_fff_rr2.wav')],
              '36':[V('Idiophones/Struck Idiophones/Cajon/Cajon_hit2_f_rr1.wav'),V('Idiophones/Struck Idiophones/Cajon/Cajon_hit2_f_rr2.wav')],
              '72':[V('Idiophones/Struck Idiophones/Cajon/Cajon_hit3_p_rr1.wav'),V('Idiophones/Struck Idiophones/Cajon/Cajon_hit3_p_rr2.wav')],
              '108':[V('Idiophones/Struck Idiophones/Cajon/Cajon_hit1_mp_rr1.wav'),V('Idiophones/Struck Idiophones/Cajon/Cajon_hit1_mp_rr2.wav')],
              '144':[V('Idiophones/Struck Idiophones/Cajon/Cajon_hit3_f_rr1.wav'),V('Idiophones/Struck Idiophones/Cajon/Cajon_hit3_f_rr2.wav')]}),
  dict(key='darbuka', n='Darbuka', f='Drums & percussion', lic=LIC_VCSL,
       desc='Goblet drum: doum, tek and ka strokes',
       slots={'0':[V('Membranophones/Struck Membranophones/Darbuka/Darbuka_1_hit_vl2_rr1.wav'),V('Membranophones/Struck Membranophones/Darbuka/Darbuka_1_hit_vl2_rr2.wav')],
              '36':[V('Membranophones/Struck Membranophones/Darbuka/Darbuka_2_hit_vl2_rr1.wav'),V('Membranophones/Struck Membranophones/Darbuka/Darbuka_2_hit_vl2_rr2.wav')],
              '72':[V('Membranophones/Struck Membranophones/Darbuka/Darbuka_3_hit_vl2_rr1.wav'),V('Membranophones/Struck Membranophones/Darbuka/Darbuka_3_hit_vl2_rr2.wav')],
              '108':[V('Membranophones/Struck Membranophones/Darbuka/Darbuka_4_hit_vl2_rr1.wav'),V('Membranophones/Struck Membranophones/Darbuka/Darbuka_4_hit_vl2_rr2.wav')],
              '144':[V('Membranophones/Struck Membranophones/Darbuka/Darbuka_5_hit_vl2_rr1.wav'),V('Membranophones/Struck Membranophones/Darbuka/Darbuka_5_hit_vl2_rr2.wav')]}),
]
