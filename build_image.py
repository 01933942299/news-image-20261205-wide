"""Draw a deterministic, entirely illustrated newspaper front page."""
from pathlib import Path
import base64
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PAPER = '#f5eedc'
NAVY = '#152b43'
INK = '#182936'
MUTED = '#52616b'
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')


def font(size, bold=False, serif=False):
    face = 'DejaVuSerif' if serif else 'DejaVuSans'
    return ImageFont.truetype(str(FONT_DIR / (face + ('-Bold' if bold else '') + '.ttf')), size)


# Each fact is represented exactly once. Supporting lines preserve exact figures.
STORIES = [
    (1, 'EUROPE', 'Ukraine strikes kill\nat least 12', 'Kaniv Dnipro dam targeted; Russia launches\n123 drones and 25 cruise missiles.', 'REUTERS', 'dam'),
    (2, 'EUROPE', 'France + 3 Baltic\nstates sign accord', 'Against Russian hybrid operations.', 'REPORTED', None),
    (3, 'EUROPE', 'Sarov nuclear\ncentre blast kills 5', 'Russia: no radiation release indicated.', 'REUTERS', None),
    (4, 'EUROPE', 'Belgium PM calls\nMonday talks', 'Coalition seeks to avert collapse.', 'REUTERS', None),
    (5, 'EUROPE', 'Greece takes tax\nportal offline', 'Cyberattack on government systems.', 'AFP', None),
    (6, 'EUROPE', 'Chelsea beat\nLiverpool 3-0', '10-man visitors at Stamford Bridge.', 'SKY SPORTS', None),
    (7, 'MIDDLE EAST', 'Gaza storms flood\n12 camps', 'Over 4,000 affected. WHO meningitis\nwarning: 570 cases since mid-October.', 'AL JAZEERA / WHO', 'flood'),
    (8, 'MIDDLE EAST', 'Houthis threaten\nRiyadh landmarks', 'If Saudi Arabia strikes Sanaa.', 'REPORTED', None),
    (9, 'MIDDLE EAST', 'Doha Forum opens', 'Qatar pushes US-Iran mediation; UN\nchief urges free Hormuz navigation.', 'DOHA FORUM', None),
    (10, 'MIDDLE EAST', 'IRGC claims\n5 tankers hit', 'Near Hormuz. CLAIM: not verified.', 'IRGC CLAIM', None),
    (11, 'MIDDLE EAST', 'US F-16 down\nnear Hormuz', 'Pilot rescued; cause under investigation.', 'CENTCOM', 'jet'),
    (12, 'MIDDLE EAST', 'Hezbollah backers\nprotest in Beirut', 'Against government pressure.', 'THE NATIONAL', None),
    (13, 'AFRICA', 'Gambia votes\nwith marbles', 'Ballots dropped in drums; Barrow seeks\nthird term; 7 candidates contest vote.', 'AP', 'ballot'),
    (14, 'AFRICA', 'Plateau attacks:\nat least 50 dead', 'Nigeria village toll reported;\nover 1,000 homes burnt.', 'AFP', None),
    (15, 'AFRICA', 'Tunisia boat\nsinking kills 23', 'Migrant boat; includes 4 children.', 'STATE RADIO', 'boat'),
    (16, 'AFRICA', 'Somalia parliament\nerupts in scuffles', 'Over electoral-law amendments.', 'REPORTED', None),
    (17, 'AFRICA', 'Ebola cases\ntop 12,500', 'Outbreak death toll reaches 6,166.', 'AFRICA CDC', None),
    (18, 'AFRICA', 'South Sudan voter\nregistration closes', '2.86 million registered.', 'NEC', None),
    (19, 'ASIA-PACIFIC', 'Reko Diq mine\nsiege ends', 'Pakistan: 8 hostages dead, all 7 gunmen\nkilled; over 1,000 evacuated.', 'PAKISTAN GOVT / BARRICK', 'mine'),
    (20, 'ASIA-PACIFIC', 'Fujian tunnel\nfire kills 26', 'China: truck fire.', 'STATE MEDIA', 'tunnel'),
    (21, 'ASIA-PACIFIC', 'SpiceJet halts\nscheduled flights', 'From 5 to 10 December.', 'AIRLINE', None),
    (22, 'ASIA-PACIFIC', 'Bangladesh seeks\nfence deadline', 'Asks India to remove disputed\nborder fence.', 'REPORTED', None),
    (23, 'ASIA-PACIFIC', 'Japan scrambles\nfighters', 'Russian helicopter flight\nnear Senkaku islands.', 'JAPAN TIMES', None),
    (24, 'ASIA-PACIFIC', 'Australia heat:\nSydney near 40C', 'Southeast: high bushfire danger.', 'REUTERS', 'sun'),
    (25, 'ASIA-PACIFIC', 'Nauru requires\nHIV travel test', 'For travellers transiting Fiji.', 'ABC', None),
    (26, 'ASIA-PACIFIC', 'Cheetah births:\n4 cubs at Kuno', 'India; mother born in Botswana.', 'PTI', 'cheetah'),
    (27, 'AMERICAS', 'Nidal Hasan\nexecuted', 'Fort Hood gunman; first US military\nexecution in 65 years.', 'US ARMY', None),
    (28, 'AMERICAS', 'Trump pardons\nBillie Holiday', 'Posthumous pardon for jazz singer.', 'REPORTED', None),
    (29, 'AMERICAS', 'Cuba condemns\nleaflet plane', 'Over Havana, calling for elections.', 'BBC', None),
    (30, 'AMERICAS', 'Stones hit\nMachado convoy', 'Venezuela; no one hurt.', 'REUTERS', None),
    (31, 'AMERICAS', 'Bitcoin falls 12%', '$41,541 intraday; ends near $45,194.', 'MARKET DATA', 'chart'),
    (32, 'AMERICAS', 'Hadjar takes\nfirst F1 pole', 'Abu Dhabi: 1:23.956.', 'REUTERS', 'car'),
]
assert len(STORIES) == len({s[0] for s in STORIES}) == 32
assert {s[0] for s in STORIES} == set(range(1, 33))

im = Image.new('RGB', (1024, 1024), PAPER)
d = ImageDraw.Draw(im)


def text(x, y, value, size, bold=False, fill=INK, spacing=2, serif=False):
    f = font(size, bold, serif)
    d.multiline_text((x, y), value, font=f, fill=fill, spacing=spacing)


def fitted_text(x, y, value, size, max_width, **kwargs):
    f = font(size, kwargs.get('bold', False), kwargs.get('serif', False))
    for line in value.split('\n'):
        assert d.textbbox((0, 0), line, font=f)[2] <= max_width, (value, max_width)
    text(x, y, value, size, **kwargs)


def wrap_detail(value, max_width):
    """Keep supporting copy readable at 10px without spilling across columns."""
    lines=[]
    current=''
    for word in value.split():
        candidate=(current+' '+word).strip()
        if d.textlength(candidate,font=font(10))>max_width and current:
            lines.append(current)
            current=word
        else:
            current=candidate
    if current:
        lines.append(current)
    return '\n'.join(lines)


def scene(kind, box):
    x, y, w, h = box
    d.rectangle((x, y, x+w, y+h), fill='#d8e4e2')
    if kind == 'dam':
        d.rectangle((x, y+54, x+w, y+h), fill='#6795a3')
        for a in range(0, w, 24):
            d.line((x+a, y+78, x+a+14, y+78), fill='#bfd4d7', width=2)
        d.polygon([(x+29,y+41),(x+180,y+41),(x+201,y+76),(x+17,y+76)], fill='#9c9b8b')
        for a in range(38, 177, 25):
            d.rectangle((x+a,y+49,x+a+11,y+74),fill=NAVY)
            d.line((x+a+5,y+74,x+a+2,y+90),fill='#e5eee5',width=4)
        d.line((x+18,y+41,x+182,y+41),fill=NAVY,width=3)
        for a,b in [(223,18),(275,33),(179,10)]:
            d.line((x+a-26,y+b-9,x+a-5,y+b-2),fill='#faf6e9',width=3)
            d.polygon([(x+a-10,y+b-5),(x+a+8,y+b+2),(x+a-7,y+b+3)],fill=NAVY)
        d.ellipse((x+230,y+58,x+245,y+69),fill='#b65b3c')
    elif kind == 'mine':
        d.polygon([(x,y+64),(x+61,y+12),(x+114,y+64),(x+187,y+8),(x+252,y+65),(x+w,y+30),(x+w,y+h),(x,y+h)],fill='#7e8f8b')
        d.polygon([(x+147,y+42),(x+187,y+8),(x+218,y+40),(x+189,y+29)],fill='#eee5ce')
        d.polygon([(x,y+62),(x+85,y+48),(x+180,y+61),(x+w,y+54),(x+w,y+h),(x,y+h)],fill='#c08a55')
        for i in range(4):
            yy=y+64+i*8
            d.line((x+24+i*8,yy,x+w-22-i*10,yy),fill='#735542',width=3)
        d.line((x+50,y+35,x+50,y+67),fill=NAVY,width=3)
        d.line((x+37,y+35,x+95,y+35,x+109,y+48),fill=NAVY,width=3)
        d.rectangle((x+239,y+67,x+269,y+80),fill='#e8c35d')
        for a in [245,264]: d.ellipse((x+a-4,y+77,x+a+4,y+85),fill=NAVY)
    elif kind == 'ballot':
        d.rectangle((x,y+66,x+w,y+h),fill='#d0bea0')
        for a,c in [(36,'#558e8b'),(132,'#c69b42'),(228,'#b4674b')]:
            d.rounded_rectangle((x+a,y+27,x+a+58,y+87),radius=8,fill=c,outline=NAVY,width=2)
            d.ellipse((x+a,y+22,x+a+58,y+38),fill='#eee1bc',outline=NAVY,width=2)
            d.line((x+a+19,y+29,x+a+38,y+29),fill=NAVY,width=4)
            d.ellipse((x+a+25,y+7,x+a+33,y+15),fill=NAVY)
            d.ellipse((x+a+20,y+49,x+a+39,y+68),outline=PAPER,width=2)
    d.rectangle((x,y,x+w,y+h),outline='#85938c',width=1)


def icon(kind, x, y):
    # Small 24 x 24 editorial pictograms, drawn only in reserved space.
    c = '#46797e'
    if kind == 'flood':
        d.polygon([(x+2,y+15),(x+12,y+2),(x+22,y+15)],outline=c,fill='#dbb970')
        d.polygon([(x+9,y+15),(x+12,y+7),(x+15,y+15)],fill=NAVY)
        for yy in [19,23]:
            d.line([(x,y+yy-1),(x+5,y+yy+1),(x+11,y+yy-1),(x+17,y+yy+1),(x+24,y+yy-1)],fill=c,width=2)
    elif kind == 'tunnel':
        d.ellipse((x+1,y+1,x+23,y+25),fill='#7c8585')
        d.rectangle((x,y+14,x+24,y+25),fill='#7c8585')
        d.ellipse((x+6,y+7,x+19,y+28),fill=NAVY)
        d.polygon([(x+9,y+24),(x+8,y+18),(x+13,y+12),(x+13,y+18),(x+18,y+15),(x+17,y+24)],fill='#c36c37')
    elif kind == 'jet':
        d.polygon([(x+12,y),(x+15,y+10),(x+24,y+17),(x+15,y+15),(x+15,y+22),(x+19,y+25),(x+6,y+25),(x+10,y+22),(x+10,y+15),(x,y+17),(x+9,y+10)],fill=c)
    elif kind == 'boat':
        d.polygon([(x,y+13),(x+24,y+13),(x+18,y+21),(x+6,y+21)],fill=c)
        d.line((x+12,y+1,x+12,y+12),fill=NAVY,width=2)
        d.polygon([(x+14,y+2),(x+22,y+10),(x+14,y+10)],fill='#b28b41')
        d.line((x,y+24,x+24,y+24),fill=c,width=2)
    elif kind == 'sun':
        d.ellipse((x+7,y+7,x+18,y+18),fill='#c08c36')
        for a in range(0,360,45):
            r=math.radians(a)
            d.line((x+12+8*math.cos(r),y+12+8*math.sin(r),x+12+12*math.cos(r),y+12+12*math.sin(r)),fill='#b27d2f',width=2)
    elif kind == 'chart':
        d.line((x+1,y+1,x+1,y+24,x+25,y+24),fill=c,width=2)
        d.line((x+4,y+5,x+10,y+11,x+15,y+8,x+23,y+20),fill='#ae5745',width=3)
        d.polygon([(x+17,y+19),(x+24,y+22),(x+24,y+14)],fill='#ae5745')
    elif kind == 'car':
        d.rectangle((x+3,y+10,x+23,y+18),fill=c)
        d.polygon([(x+8,y+11),(x+11,y+5),(x+17,y+5),(x+20,y+11)],fill=c)
        for a in [3,19]:
            for b in [7,18]: d.rectangle((x+a,y+b,x+a+4,y+b+5),fill=NAVY)
        d.line((x,y+11,x+26,y+11),fill=NAVY,width=2)
    elif kind == 'cheetah':
        d.ellipse((x+2,y+5,x+22,y+24),fill='#c29b4d')
        d.ellipse((x,y+1,x+8,y+10),fill='#c29b4d')
        d.ellipse((x+17,y+1,x+25,y+10),fill='#c29b4d')
        for a,b in [(7,8),(17,7),(12,13),(6,17),(19,17),(12,21)]:
            d.ellipse((x+a,y+b,x+a+2,y+b+2),fill=NAVY)


# Masthead and frame.
d.rectangle((12,12,1011,1011),outline=NAVY,width=2)
d.rectangle((22,22,1002,101),fill=NAVY)
masthead='SATURDAY 5 DECEMBER 2026'
mf=font(45,True)
mw=d.textbbox((0,0),masthead,font=mf)[2]
d.text(((1024-mw)/2,32),masthead,font=mf,fill=PAPER)
subtitle='32 dated stories - 6 continents - a source on every story'
sf=font(17)
sw=d.textbbox((0,0),subtitle,font=sf)[2]
d.text(((1024-sw)/2,109),subtitle,font=sf,fill=NAVY)

lead_ids=[1,19,13]
shown=[]
for k, sid in enumerate(lead_ids):
    story=next(s for s in STORIES if s[0]==sid)
    num,region,headline,detail,source,art=story
    x=26+k*329
    scene(art,(x,141,314,94))
    fitted_text(x,241,headline,23,314,bold=True,spacing=0,serif=True)
    fitted_text(x,299,detail,11,314,spacing=3)
    fitted_text(x,337,'5 DEC - '+source,10,314,bold=True,fill=MUTED)
    shown.append(num)

d.line((26,363,998,363),fill=NAVY,width=2)
regions=[('EUROPE','#486e8c'),('MIDDLE EAST','#a86b48'),('AFRICA','#678255'),('ASIA-PACIFIC','#477c7d'),('AMERICAS','#8c5964')]
for col,(region,color) in enumerate(regions):
    x=26+col*197
    width=184
    if col:
        d.line((x-7,379,x-7,975),fill='#bdb8a8',width=1)
    d.rectangle((x,379,x+width,405),fill=color)
    label=region if region!='AMERICAS' else 'AMERICAS'
    hf=font(15,True)
    hw=d.textbbox((0,0),label,font=hf)[2]
    d.text((x+(width-hw)/2,382),label,font=hf,fill='#fff9eb')
    items=[s for s in STORIES if s[1]==region and s[0] not in lead_ids]
    row_height=557/len(items)
    for j,story in enumerate(items):
        num,_,headline,detail,source,art=story
        y=int(415+j*row_height)
        if region=='AMERICAS' and num==31:
            d.rectangle((x,y-9,x+width,y+3),fill='#e4d7c0')
            text(x+3,y-10,'MONEY / SPORT',9,True,fill=color)
            y+=6
        fitted_text(x,y,headline,16,width,bold=True,spacing=0)
        lines=len(headline.split('\n'))
        dy=y+lines*16+3
        detail=wrap_detail(detail,width-32 if art else width)
        fitted_text(x,dy,detail,10,width,spacing=2)
        tag_y=dy+len(detail.split('\n'))*12+2
        fitted_text(x,tag_y,'5 DEC - '+source,9,width,bold=True,fill=MUTED)
        if art:
            # Reserve bottom-right space away from the headline and source.
            icon(art,x+width-27,int(415+(j+1)*row_height)-36)
        if j<len(items)-1:
            yy=int(415+(j+1)*row_height)-7
            d.line((x,yy,x+width,yy),fill='#cec5b2',width=1)
        shown.append(num)

assert len(shown)==len(set(shown))==32, 'Exactly 32 distinct stories must be drawn'
d.line((26,980,998,980),fill=NAVY,width=2)
footer='All stories happened or were first reported on 5 December 2026. Claims are labelled as claims.'
ff=font(10)
fw=d.textbbox((0,0),footer,font=ff)[2]
d.text(((1024-fw)/2,988),footer,font=ff,fill=NAVY)
target=ROOT/'entry.png'
im.save(target,optimize=True)
(ROOT/'entry.png.b64').write_text(base64.b64encode(target.read_bytes()).decode('ascii'),encoding='ascii')
print(f'Drew {len(shown)} distinct stories; {target.stat().st_size} PNG bytes')
