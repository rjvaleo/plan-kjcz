# Builds the five pages of the Pika pitch site into this folder.
# Run: python build.py
import html, os
HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
READ = 'November 22, 2026'

NAV = [('index.html', 'The plan'), ('evidence.html', 'The evidence'), ('prototype.html', 'The prototype'), ('how.html', 'How I built it'), ('why.html', 'Why me')]

def page(fn, title, desc, body, script=''):
    nav = ''.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == fn else '', t) for h, t in NAV)
    out = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><script>if(/thedigitalpolymath[.]com$/.test(location.hostname)){window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag("js",new Date());gtag("config","G-C206274WSE");var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id=G-C206274WSE";document.head.appendChild(s)}</script>'
           '<meta name="robots" content="noindex,nofollow"><title>%s</title><meta name="description" content="%s">'
           '<link rel="stylesheet" href="assets/site.css"></head><body><a class="skip" href="#main">Skip to content</a>'
           '<div class="flag"><div class="w"><b>Unofficial.</b> A job application for Pika&rsquo;s Product Manager role, built from public pages. Not affiliated with Pika.</div></div>'
           '<header class="w nav"><a class="me" href="index.html"><i></i>Richard J. Valeo</a><nav aria-label="Pages">%s</nav></header>'
           '<main id="main">%s</main>'
           '<footer class="w foot"><span>Richard J. Valeo &middot; Georgetown, Colorado &middot; <a href="https://rjvaleo.github.io/">rjvaleo.github.io</a> &middot; <a href="https://www.linkedin.com/in/rjvaleo">LinkedIn</a></span>'
           '<span>Public pages read on %s. Nothing here comes from inside Pika.</span></footer>%s</body></html>') % (E(title), E(desc), nav, body, READ, script)
    open(os.path.join(HERE, fn), 'w', encoding='utf-8', newline='\n').write(out)
    print('wrote', fn, len(out))

def a(url, text): return '<a href="%s">%s</a>' % (url, text)

# ---------------------------------------------------------------- the plan
# A made-up track: 128 beats per minute, four beats to the bar, so one bar is 1.875 seconds.
BAR = 1.875
SECTIONS = [('Intro', 'intro', 8), ('Verse', 'verse', 16), ('Build', 'build', 8), ('Drop', 'drop', 16), ('Break', 'break', 8),
            ('Verse 2', 'verse', 16), ('Build 2', 'build', 8), ('Drop 2', 'drop', 16), ('Outro', 'outro', 8)]
TOTAL = sum(b for _, _, b in SECTIONS) * BAR   # 195 seconds
def clock(s): return '%d:%02d' % (int(s) // 60, int(s) % 60)

secs = ''; t = 0
for name, typ, bars in SECTIONS:
    secs += '<span class="t-%s" style="flex-grow:%d">%s<small>%s</small></span>' % (typ, bars, name, clock(t)); t += bars * BAR
SHADE = {'intro': 'n', 'outro': 'n', 'verse': '', 'build': 'g', 'drop': 'd', 'break': 'k'}

def trow(view, label, note, bar, wk=None):
    badge = '<span class="wk">weeks %s</span>' % wk if wk else ''
    return '<div class="trk-row %s"><b>%s%s<small>%s</small></b>%s</div>' % (view, label, badge, note, bar)
def reach(seconds, plus=0):
    w = 100.0 * seconds / TOTAL
    extra = '<i class="plus" style="left:%.2f%%;width:%.2f%%"></i>' % (w, 100.0 * plus / TOTAL) if plus else ''
    return '<div class="reach"><i style="width:%.2f%%"></i>%s</div>' % (w, extra)
OTHER = '<div class="reach"><i class="other"></i></div>'
def full(parts): return '<div class="reach full">%s</div>' % ''.join('<span class="%s" style="flex-grow:%d"></span>' % (c, g) for c, g in parts)

# shots: one per 8 bars, or per 4 bars where the energy is high
shots = []
for name, typ, bars in SECTIONS:
    size = 4 if typ in ('build', 'drop') else 8
    shots += [(SHADE[typ], size)] * (bars // size)
first_drop = [i for i, s in enumerate(SECTIONS) if s[1] == 'drop'][0]

TRACK = ('<div class="trk" id="trk" data-view="today">'
  '<div class="trk-row"><b>The track<small>Made-up. %s, 128 beats per minute, %d bars.</small></b><div class="secs">%s</div></div>' % (clock(TOTAL), sum(b for _, _, b in SECTIONS), secs)
  + trow('today', 'Audio reference, Pika H3 Flex', 'Up to 15 seconds, and only beside an image or a clip.', reach(15))
  + trow('today', 'Audio reference, Seedance 2.5', 'Up to 30 seconds of audio in one generation.', reach(30))
  + trow('today', 'Pikaformance', 'A photo sings along to up to 30 seconds of audio.', reach(30))
  + trow('today', 'One Video Studio generation', 'Up to 30 seconds. Extend Video adds up to 8 more.', reach(30, 8))
  + '<div class="trk-sub today">Pika&rsquo;s sound tools do reach the whole track, in the other direction:</div>'
  + trow('today', 'Pika Soundtrack', 'Up to 20 minutes. Video goes in, sound comes out.', OTHER)
  + trow('today', 'Pika Music', 'Up to 6 minutes. It writes a new song.', OTHER)
  + trow('after', 'Track map', 'Tempo, bars and sections, found for the creator and fixable by them.', full([(SHADE[ty], b) for _, ty, b in SECTIONS]), '3 to 7')
  + trow('after', 'Shot plan', '%d shots, each cut on a bar line. Shorter where the energy is high.' % len(shots), full(shots), '3 to 7')
  + trow('after', 'Drafts on the fast model', 'Every shot drafted on Pika H3 Flex, with the cost of the whole video shown first.', full([('', g) for _, g in shots]), '6 to 10')
  + trow('after', 'Finish and export', 'The full length over the creator&rsquo;s own audio file, and a 30-second vertical cut of the first drop.', full([('d' if i == first_drop else 'p', b) for i, (_, _, b) in enumerate(SECTIONS)]), '6 to 10')
  + '</div>'
  '<div class="tally today"><span><b>0:30</b>of %s is the longest stretch of a creator&rsquo;s own track that one generation can follow</span></div>' % clock(TOTAL)
  + '<div class="tally after" hidden><span><b>%s</b>of %s, cut on the bar, in one place</span></div>' % (clock(TOTAL), clock(TOTAL)))

def lane(label, cls, start, end, text):
    return '<div class="lane"><b>%s</b><div class="bar %s" style="grid-column:%d/%d">%s</div></div>' % (label, cls, start + 1, end + 2, text)
GANTT = ('<div class="gantt" role="img" aria-label="Twelve-week timeline in four overlapping phases: weeks 1 to 3, 3 to 7, 6 to 10 and 10 to 12."><div class="gin">'
         '<div class="wkrow"><span>Week</span>' + ''.join('<span>%d</span>' % i for i in range(1, 13)) + '</div>'
         + lane('Listen and size', 'a', 1, 3, 'Interviews and counts')
         + lane('Map the track, plan the shots', 'b', 3, 7, 'Upload, track map, shot plan, total cost')
         + lane('Draft, finish, export', 'c', 6, 10, 'Drafts, retakes, finishing, export')
         + lane('Launch and learn', 'e', 10, 12, 'Open to all, tutorial')
         + '<div class="gates"><b>Gates</b><span style="grid-column:2/6">End of week 3: build it, shrink it, or stop</span><span style="grid-column:6/10">End of week 7: invited creators reach a full shot plan</span><span style="grid-column:10/14">End of week 12: review, then replan</span></div>'
         '</div></div>')

def phase(when, title, why, items, know):
    lis = ''
    for t_, d, tags in items:
        lis += '<li><b>%s</b><span>%s</span>%s</li>' % (t_, d, ''.join('<span class="tag">%s</span>' % x for x in tags))
    return '<div class="phase"><span class="when">%s</span><h3>%s</h3><p class="note" style="margin-top:8px">%s</p><ul>%s</ul><p class="know"><b>How I will know.</b> %s</p></div>' % (when, title, why, lis, know)

PHASES = '<div class="phases">' + phase('Weeks 1 to 3', 'Listen and size',
    'I found no public request from Pika&rsquo;s creators for this. That is not the same as no demand, and three weeks is a cheap way to find out.', [
    ('Talk to a dozen musicians who already use Pika.', 'Find them where they are: the Discord, and people who picked the Music video type or sent music to Pikaformance. Ask to watch them make a video, not what they want.', ['Creators', 'Community']),
    ('Count what already happens.', 'How many audio uploads are music. How many people start a Music video type, and how many of them export. Where they stop.', ['Data', 'Research']),
    ('Make five videos by hand.', 'For five creators, with today&rsquo;s tools, on their real tracks. Every place it breaks is a requirement.', ['Creators', 'Design']),
    ('Put the prototype in front of them.', 'The one on this site, before anything is built.', ['Design'])],
    'A short list of what musicians need, with a count behind each line, and one decision: build it, shrink it, or stop.') + phase('Weeks 3 to 7', 'Map the track, plan the shots',
    'The first thing a creator should see is their own song, read correctly. Everything else hangs off that.', [
    ('Upload a track of up to six minutes.', 'The same ceiling Pika Music already sets. One plain line at upload says how the file is used and asks the creator to confirm the rights, as Pika Music does.', ['Design', 'Legal']),
    ('A track map.', 'Tempo, bars and sections, drawn on the waveform. The creator can rename a section or move its edge by a bar.', ['Audio research', 'Engineering']),
    ('A shot plan.', 'One shot per phrase, cut on the bar, shorter where the energy is high. Each shot gets a starting prompt from the chosen look, and all of it can be edited.', ['Design', 'Engineering']),
    ('The cost of the whole video, before a credit is spent.', 'Pika already shows the cost of a clip. A video is many clips.', ['Engineering'])],
    'Invited creators get from upload to a full shot plan without help, and I can see how often they had to correct the map.') + phase('Weeks 6 to 10', 'Draft, finish, export',
    'Pika H3 Flex drafts a clip with sound for about ten credits per five seconds. That price is what makes a whole song affordable to try.', [
    ('Draft every shot on the fast model.', 'One click, at draft resolution. Each shot can be retaken alone, and a new take never erases the last one.', ['Engineering']),
    ('Finish only the takes that are kept.', 'Upscale after the creator has chosen, as H3 Flex already allows.', ['Engineering']),
    ('Export the full length over the creator&rsquo;s own audio.', 'Their file, not a re-encode of it. Plus a 30-second vertical cut from the same plan.', ['Engineering', 'Design']),
    ('A failed shot gives its credits back without a message to support.', 'Today that is a support request. Across twenty shots it has to be automatic.', ['Engineering', 'Support'])],
    'The invited group exports full-length videos, and the share of generated shots that survive to the export is known.') + phase('Weeks 10 to 12', 'Launch and learn',
    'Pika puts every app on every plan. This one should launch the same way.', [
    ('Open it to everyone, as an app in the catalog.', 'With the Music video type in Video Studio Pro pointing to it.', ['Marketing', 'Engineering']),
    ('A tutorial in Pika Academy, made with a real release.', 'I would make the first one with my own next track.', ['Community', 'Marketing']),
    ('A weekly note to creators on what changed.', 'Posted where they already talk. I found no public changelog to post it in.', ['Community']),
    ('Decide what is next from the numbers.', 'Lyric timing, performance shots for vocal sections, or motion that follows the stems.', ['Research', 'Design'])],
    'The five measures below have baselines, and the next plan is written from them.') + '</div>'

def li(b, s): return '<li><b>%s</b><span>%s</span></li>' % (b, s)

SPEC = ('<div class="spec"><h3>Track to video</h3>'
  '<div class="meta"><span>One-page spec, draft 1</span><span>' + READ + '</span><span>Owner: product manager, creative platform</span><span>For review with design, engineering and audio research</span></div>'
  '<div class="cols">'
  '<div><h4>Problem</h4><p>A creator with a finished track cannot make a video that follows it without leaving Pika. A generation stops at 30 seconds. A song does not.</p></div>'
  '<div><h4>Who it is for</h4><p>Musicians and small labels releasing their own tracks. It is not for a creator who wants the song written for them. Pika Music does that.</p></div>'
  '<div><h4>Goal</h4><p>One upload in, one full-length video out, cut on the bar, without opening another editor.</p></div>'
  '<div><h4>Not in this release</h4><p>Frame-by-frame audio reactivity. Lyric timing. Writing the song. Import from streaming links. Lip sync across a whole song.</p></div>'
  '<div class="wide"><h4>The flow</h4><ol class="two-list"><li>Upload a track and confirm the rights to it.</li><li>Check the map: tempo, bars, sections.</li><li>Pick a look, a shape and how often to cut.</li>'
  '<li>Edit the shot plan and see the total cost.</li><li>Draft, retake and keep shots.</li><li>Finish the kept takes and export.</li></ol></div>'
  '<div class="wide"><h4>Requirements</h4><ol class="two-list">'
  '<li>Accept WAV, MP3 and FLAC, up to six minutes.</li>'
  '<li>Find tempo, downbeat and sections, and draw them on the waveform while the creator watches.</li>'
  '<li>Let the creator rename a section, move its edge by one bar, split or merge it, and halve or double the tempo.</li>'
  '<li>Plan every shot on a bar line. No shot is longer than the chosen model allows.</li>'
  '<li>Show the credit cost of the whole plan before anything is generated, and again after every change.</li>'
  '<li>Draft any shot alone. Keep every take. Never overwrite one.</li>'
  '<li>A failed shot returns its credits without a support request.</li>'
  '<li>Export lays the picture over the uploaded audio file, unchanged.</li>'
  '<li>A vertical cut of any section comes from the same plan.</li>'
  '<li>Say at upload, in one sentence, how the file is used, and ask the creator to confirm they hold the rights.</li></ol></div>'
  '<div><h4>Open questions</h4><ul><li>Can the timing work behind Pika Soundtrack read a song, or is this a new model?</li><li>Does the plan live in the project timeline or in its own app?</li>'
  '<li>What does a full draft cost on each plan, and will a Starter creator pay it?</li><li>How should a vocal section offer a performance shot?</li></ul></div>'
  '<div><h4>Measures</h4><ul><li>Finished videos per track loaded.</li><li>Time from upload to a first full draft.</li><li>Share of generated shots kept in the export.</li><li>Share of tracks where the map was corrected.</li><li>Creators who return with a second track.</li></ul>'
  '<h4 style="margin-top:14px">Before launch</h4><p>It works in the iPhone app. The help center entry and the Academy tutorial are live. Support can see a video&rsquo;s shots as one job. The upload wording is approved.</p></div>'
  '</div></div>')

INDEX = ('<div class="w hero"><h1>A roadmap for music-led video on Pika.</h1>'
  '<p class="lead">Pika&rsquo;s posting for Product Manager asks for someone to own the roadmap and lead projects from initial idea to launch for a key area of the creative platform. This is one area, taken from idea to launch: who it is for, what ships, how I would measure it, how I would test it with creators, and the spec. I built it in one day from Pika&rsquo;s public pages, with AI agents doing the reading.</p>'
  '<div class="bottom"><div><b>The bottom line</b><span>Pika can write a song and score a film. A musician with a finished track has no described way to bring it in and get a video that follows it.</span></div>'
  '<div><b>So the order is</b><span>Ask musicians first. Then map the track and plan the shots. Then draft, finish and export.</span></div>'
  '<div><b>Done means</b><span>A creator loads a three-minute track and leaves with a full-length video cut on the bar, without opening another editor.</span></div></div>'
  '<div class="next"><a class="btn" href="prototype.html">Try the prototype</a><a class="btn ghost" href="evidence.html">Read the evidence</a></div></div>'

  '<section class="w" id="track"><div class="shead"><div><h2>A three-minute track, and how much of it a video can follow</h2>'
  '<p>The top row is a made-up track with the sections most dance tracks have. Under it is what each of Pika&rsquo;s tools can do with a creator&rsquo;s own audio, as its public pages describe them on ' + READ + '.</p></div>'
  '<div class="seg" role="group" aria-label="Track view"><button type="button" aria-pressed="true" data-view="today">Today</button><button type="button" aria-pressed="false" data-view="after">With this plan</button></div></div>'
  + TRACK +
  '<p class="note" style="margin-top:14px">The limits come from Pika&rsquo;s public app pages. A flow like this may already exist behind the login, or in Director&rsquo;s Suite, which is open by application. I can only see what a visitor sees. <a href="evidence.html">Sources are on the evidence page.</a></p></section>'

  '<section class="w"><h2>Who it is for, and what is in the way</h2><div class="cards3" style="margin-top:8px">'
  '<div class="card"><h3>The creator</h3><p>A musician or a small label with a finished track and a release date. They need one full-length video and a few vertical cuts for the feeds. They are not a filmmaker, and the song is not up for negotiation.</p>'
  '<p>I am one. I release music as Isomer Transition and RJ Valeo, and I make my own videos with generative tools: audio-reactive visuals, Deforum and Stable Video. ' + a('https://rjvaleo.github.io/case-visualizers.html', 'Six of them are on my portfolio.') + '</p></div>'
  '<div class="card"><h3>The problem</h3><p>Video models make clips of 15 to 30 seconds. A song runs three to six minutes and has a shape: a build wants a different picture from a drop.</p>'
  '<p>So the creator cuts the song up by hand, generates a clip for each part, and lines the clips up against the master in a video editor, nudging every cut onto the beat. Two rivals publish that workflow as their own advice to musicians. ' + a('evidence.html', 'Evidence') + '</p></div>'
  '<div class="card"><h3>What Pika has today</h3><ul class="plain">'
  '<li><b>Music video is already a named use.</b><span>A video type in Video Studio Pro, and an example in Director&rsquo;s Suite.</span></li>'
  '<li><b>Audio is already an input.</b><span>Three video models take it as a reference, and Pikaformance makes a photo sing along.</span></li>'
  '<li><b>Full-length sound is already solved.</b><span>Pika Music and Pika Soundtrack, the other way round.</span></li>'
  '<li><b>The missing piece is small.</b><span>The track as the timeline.</span></li></ul></div>'
  '</div></section>'

  '<section class="w" id="weeks"><div class="shead"><div><h2>The roadmap</h2><p>Four phases over about twelve weeks. The timings are an outsider&rsquo;s. Phase one replaces them with the team&rsquo;s, and it can stop the project.</p></div></div>'
  + GANTT + PHASES + '</section>'

  '<section class="w"><div class="two"><div><h2>What I would cut</h2><ul class="plain">'
  + li('Frame-by-frame audio-reactive picture.', 'Specialist tools own that. Cuts and motion that follow the sections come first.')
  + li('Lyric videos.', 'Timing words to singing is its own problem. Dynamic Captions times speech today.')
  + li('Writing the song.', 'Pika Music does that. This starts from a finished track.')
  + li('A second editor.', 'Pika has a timeline. This feeds it.')
  + li('Import from streaming links.', 'It raises rights questions I would not open in a first release. Upload only.')
  + '</ul></div><div><h2>What would change this plan</h2><ul class="plain">'
  + li('If this already exists behind the login or in Director&rsquo;s Suite,', 'I join that work, and this becomes its test plan.')
  + li('If musicians mostly want a singer on screen,', 'taking Pikaformance past 30 seconds comes first.')
  + li('If few people send music to Pika today,', 'it shrinks to a template inside the Music video type.')
  + li('If sections cannot be found reliably,', 'the first release lets the creator mark them, and detection follows.')
  + li('If a full draft costs more than a Starter creator will pay,', 'the first release is the 30-second cut.')
  + '</ul></div></div></section>'

  '<section class="w"><div class="two"><div><h2>How I would measure it</h2><p class="lead">Five numbers, reported every two weeks.</p>'
  '<p class="note" style="margin-top:12px;margin-bottom:8px">I can see no baseline for any of them from outside. Setting them is phase one work.</p><ul class="plain">'
  + li('Finished videos.', 'Of the creators who load a track, the share who export a full-length video. The number this area exists to move.')
  + li('Time to a first full draft.', 'From upload to every shot drafted.')
  + li('Shots kept.', 'Of the shots generated, the share that reach the export. The rest is credits a creator spent on nothing.')
  + li('Map corrections.', 'The share of tracks where the creator moved a section. It tells the audio team how good the reading is.')
  + li('A second video.', 'Creators who come back with another track.')
  + '</ul></div><div><h2>How I would test it with creators</h2><p class="lead">The posting asks for someone who connects directly with creators. This is how.</p><ul class="plain" style="margin-top:20px">'
  + li('Watch before asking.', 'Sit in on a creator making a video their own way before showing them anything.')
  + li('Prototype before build.', 'The clickable page first, then an invited group, then everyone.')
  + li('One open hour a week in the Discord.', 'The same hour each week, with whoever is building it in the room.')
  + li('Use it myself.', 'Every tool I build is tested on my own music first. This would be too.')
  + li('Show what changed.', 'A short note each week on what creators said and what moved because of it.')
  + '</ul></div></div></section>'

  '<section class="w" id="spec"><div class="shead"><div><h2>The one-page spec</h2><p>The posting asks for clear specs. This is the one I would bring to the first meeting with design, engineering and audio research, to be argued with.</p></div></div>'
  + SPEC +
  '<div class="next"><a class="btn" href="prototype.html">See the flow as a working page</a><a class="btn ghost" href="how.html">How I built this with AI</a></div></section>')

TRACK_JS = ('<script>(function(){var b=document.getElementById("trk"),bs=document.querySelectorAll(".seg button"),t=document.querySelectorAll(".tally");'
  'function set(v){b.dataset.view=v;bs.forEach(function(x){x.setAttribute("aria-pressed",x.dataset.view===v)});'
  't.forEach(function(x){x.hidden=!x.classList.contains(v)});'
  'b.querySelectorAll(".trk-row.after").forEach(function(i){i.classList.remove("changed");void i.offsetWidth;if(v==="after")i.classList.add("changed")})}'
  'bs.forEach(function(x){x.addEventListener("click",function(){set(x.dataset.view)})});set("today")})();</script>')

page('index.html', 'A roadmap for music-led video on Pika · Richard J. Valeo',
     'A roadmap, spec and prototype for music-led video, written for Pika’s Product Manager role by Richard J. Valeo. Unofficial, built from public pages.', INDEX, TRACK_JS)

# ---------------------------------------------------------------- the evidence
NF = '<span class="note">Not found</span>'
NC = '<span class="note">Not checked</span>'
DASH = '<span class="note">&ndash;</span>'
RIV = [
 ('us', 'Pika', 'https://create.pika.art/apps/create-video', 'As a reference for 15 to 30 seconds, and for a 30-second sing-along', NF, '30 seconds, with a project timeline', 'Yes'),
 ('', 'Runway', 'https://runway.com/resources/can-ai-generate-videos-with-sound', 'As a reference to hosted models, and for lip sync', 'Not found. Its own article calls audio-to-video a separate kind of tool.', '30 seconds on a hosted model, with a timeline editor', 'On hosted models'),
 ('', 'Luma', 'https://lumalabs.ai/ray', 'For lip sync only', NF, '5 or 10 seconds', 'Not on its own model'),
 ('', 'Kling', 'https://kling.ai/blog/free-ai-music-video-generator-kling-guide', 'For lip sync and avatars', 'Not found. Its own guide has musicians cut the shots to the beat in an outside editor.', '30 seconds', 'Yes'),
 ('', 'OpenAI Sora', 'https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation', 'Discontinued in 2026', DASH, DASH, DASH),
 ('', 'Google Flow', 'https://support.google.com/flow/answer/16353334', NF, NF, '15 seconds on a paid plan, with a scene builder', 'Yes'),
 ('', 'Google Flow Music', 'https://support.google.com/flow/answer/17084421', 'Yes', NF, NF, NC),
 ('', 'Kaiber', 'https://helpcenter.kaiber.ai/en/articles/8727958-how-to-choose-your-music-video-workflow-in-kaiber', 'Yes', 'Yes. Scenes mapped to the song&rsquo;s structure, and beat-synced cuts.', 'Up to 4 minutes', NC),
 ('', 'Neural Frames', 'https://www.neuralframes.com/ai-music-video-generator', 'Yes, at any length', 'Yes. It reads stems, lyrics and tempo.', 'The full song', NF),
 ('', 'Freebeat', 'https://freebeat.ai/', 'Yes, as a file or a link', 'Yes. Tempo, beats, drops and sections.', 'About 6 minutes', NF),
 ('', 'LTX', 'https://ltx.io/model/capabilities/audio-to-video', 'Yes', 'Within a clip. Its own guide has the creator split the song by hand.', '20 seconds a clip, with a timeline editor', 'Yes'),
]
rows = ''.join('<tr%s><td><b>%s</b></td>%s</tr>' % (' class="us"' if c else '', a(u, n), ''.join('<td>%s</td>' % x for x in cells)) for c, n, u, *cells in RIV)
EVID = ('<div class="w hero"><h1>The evidence.</h1><p class="lead">Everything on this site comes from pages any visitor can open, read on ' + READ + '. I created no account, submitted no form and tested no system.</p></div>'
  '<section class="w"><h2>Where Pika already leads</h2><ul class="plain">'
  + li('A full sound stack of its own.', 'Pika Music writes tracks of up to six minutes. Pika Soundtrack scores up to twenty minutes of video to picture. Both arrived in August 2026, with effects and speech beside them. ' + a('https://create.pika.art/apps/pika-music', 'Pika Music') + ', ' + a('https://create.pika.art/apps/pika-soundtrack', 'Pika Soundtrack'))
  + li('A fast video model with open weights.', 'Pika H3 Flex drafts a clip with sound for about 10 credits per five seconds at 768p, and can return dialogue, music and effects as separate files. ' + a('https://pika.art/pika-h3-flex', 'Pika H3 Flex') + ', ' + a('https://pika.art/pricing', 'Pricing'))
  + li('Audio is already a reference.', 'H3 Flex, MiniMax H3 and Seedance 2.5 on Pika all take audio beside images and clips, and the prompt can name each one. ' + a('https://create.pika.art/apps/create-video', 'Video Studio') + ', ' + a('https://create.pika.art/apps/pika-h3-flex', 'H3 Flex app'))
  + li('Every model on every plan, and the cost shown first.', 'No plan adds a watermark, and each app shows its credit cost before it generates. ' + a('https://pika.art/pricing', 'Pricing') + ', ' + a('https://pika.art/faq', 'Help center'))
  + li('Long form is already being explored.', 'Director&rsquo;s Suite is an agent-run timeline editor, open by application. One of its twelve examples is a music video. ' + a('https://pika.art/directors-suite', 'Director&rsquo;s Suite'))
  + '</ul></section>'
  '<section class="w"><div class="shead"><div><h2>Pika beside ten other tools</h2><p>What a musician with a finished track can establish from each tool&rsquo;s own public pages. Each name links to the page the row leans on most.</p></div></div>'
  '<div class="tw"><table><thead><tr><th>Tool</th><th>Takes your own track</th><th>Follows beat or structure</th><th>Longest single video</th><th>Sound made with the picture</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
  '<p class="note" style="margin-top:14px">&ldquo;Not found&rdquo; means not found on public pages, not that the tool lacks it. An AI research agent gathered the rival rows from each vendor&rsquo;s own pages. I checked the Pika row against saved page text and spot-checked the others. Kaiber&rsquo;s row comes from a summarised copy of its help center, because its site would not load as text.</p></section>'
  '<section class="w"><div class="two"><div><h2>What a reader should know about this market</h2><p class="lead">The field has split in two, and this plan sits in the gap between the halves.</p></div><ul class="plain">'
  + li('General tools make short clips. Specialists make whole songs.', 'None of the general tools I read describes a mode where a full track drives the video. Three specialists do little else.')
  + li('Two rivals tell musicians to finish the job elsewhere.', 'Kling&rsquo;s guide and LTX&rsquo;s guide both walk a musician through splitting the song and assembling the cut by hand. ' + a('https://kling.ai/blog/free-ai-music-video-generator-kling-guide', 'Kling') + ', ' + a('https://ltx.io/blog/how-to-make-an-ai-music-video', 'LTX'))
  + li('The field moved this year.', 'OpenAI discontinued Sora. Google launched Flow Music, whose music-video section accepts a creator&rsquo;s own audio. ' + a('https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation', 'OpenAI') + ', ' + a('https://support.google.com/flow/answer/17084421', 'Google'))
  + li('A master is the most valuable file a musician owns.', 'Pika&rsquo;s terms describe how uploads may be used to improve its models, and Pika Music already asks creators to confirm their rights. A track upload should say both things plainly, at the moment it happens. ' + a('https://pika.art/terms-of-service', 'Terms'))
  + li('The demand evidence is thin.', 'I found no public request from Pika&rsquo;s creators for this. Their Discord cannot be read without joining, and Reddit was closed to me. That is why the plan starts with listening.')
  + '</ul></div></section>'
  '<section class="w"><div class="two"><div><h2>What is not on this page</h2></div><div><p>While reading, I found ten places where Pika&rsquo;s public pages disagree with each other. Most are small: a count or a limit that differs between two pages.</p>'
  '<p>Those are in a findings report I will send to Pika directly. A public page is the wrong place for them.</p>'
  '<div class="next"><a class="btn" href="index.html">Back to the plan</a><a class="btn ghost" href="how.html">How the research was run</a></div></div></div></section>')
page('evidence.html', 'The evidence · Richard J. Valeo', 'What Pika offers a musician with a finished track, beside ten other tools, with sources.', EVID)

# ---------------------------------------------------------------- how
def step(who, cls, title, text): return '<div class="step"><span class="who %s">%s</span><b>%s</b><span>%s</span></div>' % (cls, who, title, text)
HOW = ('<div class="w hero"><h1>How I built this.</h1><p class="lead">I ran this with Claude as my lead agent. AI agents did the research and built the pages. Here is the workflow, what was checked, and where the AI was wrong or thin.</p></div>'
  '<section class="w"><h2>The workflow</h2><div class="flow">'
  + step('Me', 'me', 'Set the brief', 'Pitch the role with a plan and a working prototype. Read Pika the way one of its creators would, before pitching anything.')
  + step('AI', 'ai', 'Read everything public', 'Two research agents: one on Pika, one on its rivals. Every page in Pika&rsquo;s two public sitemaps, 112 in all, saved and searched.')
  + step('AI', 'ai', 'Check each finding', 'Every claim about Pika was checked against the saved page text. Thirteen suspected disagreements became ten.')
  + step('AI', 'ai', 'Build', 'The plan, the prototype and a private findings report.')
  + step('Me', 'me', 'Read it and stand behind it', 'I read every page of this site before sending it.')
  + '</div><p class="note" style="margin-top:16px">The lead agent was Claude. It ran the research agents, did the checking and wrote the pages. One working day, ' + READ + '.</p></section>'
  '<section class="w"><div class="two"><div><h2>The rules the agents worked under</h2><ul class="plain">'
  + li('Every claim carries its source.', 'A page address and where on the page. The page text is saved, so any claim can be checked again.')
  + li('&ldquo;Not found&rdquo; is never rewritten as &ldquo;missing&rdquo;.', 'The agents had to say where they looked. Only a statement by Pika itself counts as confirmed absent.')
  + li('Read only.', 'No account, no login, no form, no testing of any system. So nothing behind Pika&rsquo;s login was seen.')
  + li('Separate agents for Pika and for rivals.', 'So what one vendor says about another never stood in for that vendor&rsquo;s own page.')
  + li('The starting idea was allowed to lose.', 'The lead agent proposed music-led video because I make music videos with generative tools. The research agents were told to say so if Pika already did it well, or if creators were asking for something else.')
  + '</ul></div><div><h2>Where the AI was wrong or thin</h2><ul class="plain">'
  + li('The starting picture of Pika was out of date.', 'The brief assumed a video tool. The pages show a platform with its own music, scoring, speech and effects models. The plan was rewritten around what already exists.')
  + li('Three suspected disagreements did not survive checking.', 'Each had an innocent explanation further down the same page. They were dropped.')
  + li('No request from a Pika creator was found.', 'The community is on Discord, which cannot be read without joining. The plan says so and starts with listening.')
  + li('The rival list had to change.', 'One rival named in the brief has been discontinued. The agent found three specialists the brief did not name, and they turned out to matter most.')
  + li('The rival rows are thinner than the Pika row.', 'They were spot-checked, not checked line by line. One vendor&rsquo;s site would not load as text, so its row rests on a summarised copy.')
  + li('The rivals agent read about twice as many pages as it was asked to.', 'It reported that itself. Several vendors had moved their sites.')
  + li('Third-party roundups were set aside.', 'Several say Pika has no beat sync, but vendors who sell one wrote them. Nothing here rests on them.')
  + '</ul></div></div></section>'
  '<section class="w"><div class="two"><div><h2>Where my judgment came in</h2><p class="lead">Agents can read a hundred pages in a few minutes. Five calls were mine.</p></div><ul class="plain">'
  + li('Pitch with a plan and a working prototype.', 'A r&eacute;sum&eacute; says I can do the work. A plan and a page you can click show it.')
  + li('Read the company as its creator would, before pitching anything.', 'A plan that opens with &ldquo;add beat sync&rdquo; is a guess. One that opens with what a musician finds on Pika today is a finding.')
  + li('Report what turned up, privately.', 'If I find holes, I bring them up. They went into a report for Pika, not onto this site.')
  + li('Say what I cannot see.', 'The plan has a section on what would change it, because I have no view behind the login or into the usage numbers.')
  + li('Stand behind the output.', 'I read every page of this site before sending it. If something here is wrong, that is mine, not the agent&rsquo;s.')
  + '</ul></div>'
  '<div class="next"><a class="btn" href="why.html">Why me</a><a class="btn ghost" href="index.html">Back to the plan</a></div></section>')
page('how.html', 'How I built this · Richard J. Valeo', 'The AI workflow behind this roadmap, what was checked, and where judgment came in.', HOW)

# ---------------------------------------------------------------- why me
def row(ask, have): return '<tr><td><b>%s</b></td><td>%s</td></tr>' % (ask, have)
P = 'https://rjvaleo.github.io/'
WHY = ('<div class="w hero"><h1>Why me.</h1><p class="lead">I have never held the title Product Manager. I am the user this roadmap is for, and I am the product owner and builder of the creative tools I use.</p></div>'
  '<section class="w"><h2>What the posting asks, and what I have done</h2><div class="tw"><table><thead><tr><th style="width:32%">The posting asks for</th><th>What I have done</th></tr></thead><tbody>'
  + row('Passion for products that empower creative people', 'I am one of them. I release electronic music as Isomer Transition and RJ Valeo, on six labels, with tracks licensed for two fabric mix CDs. I make my own music videos with generative tools: audio-reactive visuals, Deforum and Stable Video. ' + a(P + 'case-visualizers.html', 'The videos') + ', ' + a(P + 'case-records.html', 'the records'))
  + row('Own a roadmap and lead projects from idea to launch', 'Four music products shipped with AI agents, as product owner and builder. Audio Edit &amp; Tag is a desktop sound editor with a staged roadmap from product hygiene to a plugin. idM, an algorithmic composer, reached a public alpha in the browser four days after the first commit and now ships in five formats. ' + a(P + 'case-audio-edit-tag.html', 'Audio Edit &amp; Tag') + ', ' + a(P + 'case-idm.html', 'idM'))
  + row('Write clear specs', 'Every feature in Audio Edit &amp; Tag was written up before it was coded. idM&rsquo;s manual became 180 numbered capabilities, each one a test. idMLab has a numbered spec and a script that flags any requirement no test covers. The one-page spec on this site is how I write. ' + a('index.html#spec', 'The spec'))
  + row('Define and track success metrics', 'On the planning board I built for a ten-team program, every metric is declared with the query that produces it, and a gate with no data shows a dash, never green. I check the numbers agents give me: a reported 682 tests turned out to be 384. ' + a(P + 'case-pi-dashboard.html', 'Case study'))
  + row('Connect directly with creators and the community', 'I founded BAPLAB, a non-profit festival for electronic music and digital art in Brooklyn, and ran it for two years with more than fifty volunteers. On my current program I interviewed every workstream lead before planning. For Southeast Toyota I planned, ran and presented a user-testing study with a colleague. ' + a(P + 'case-baplab.html', 'BAPLAB'))
  + row('Work with engineers, designers and researchers on AI', 'At Meta I produced the voice recordings that trained its AI voices, sitting between audio creatives and backend developers, and supported the voice in the Ray-Ban Stories glasses through launch. At an AI startup I was delivery lead for teams fine-tuning models on customer data. My own sound lab runs four audio models on a local machine. ' + a(P + 'case-ray-ban-stories.html', 'Meta') + ', ' + a(P + 'case-sound-lab.html', 'sound lab'))
  + row('Consumer and media-rich products', 'Eight years as an agency producer on consumer work for American Express, Citi and Toyota. Then delivery for two streaming apps at A+E Networks, History Vault and Lifetime Movie Club, shipped together on web, iOS, tvOS, Android and Roku, and the iOS and mobile web teams at Paperless Post. ' + a(P + 'case-history-vault.html', 'A+E Networks'))
  + row('Blank-page work and technical fluency', 'I started as a front-end developer. I build in Rust, TypeScript and C++ with AI agents, test-first. One effects library I wrote runs in a desktop app and in the browser from the same code. ' + a(P + 'case-prism-fx.html', 'prism-fx') + ', ' + a(P + 'how-i-work.html', 'how I work'))
  + '</tbody></table></div></section>'
  '<section class="w"><div class="two"><div><h2>The gap, plainly</h2></div><div><p class="lead">The posting asks for four or more years of product management in creative tech, consumer platforms or startups. I do not have that.</p>'
  '<p>I have never held the title Product Manager. My product work is on my own creative tools, where I am the owner, the builder and the first user. I have not owned the roadmap of a consumer product at a company. My consumer work was as a producer, and later as the Scrum Master and delivery lead beside the product managers.</p>'
  '<p>What I can show instead is on this site: I read a product as its user, I write the plan down, and I build the first version to argue with. I would rather you judge that than the title.</p>'
  '<div class="next"><a class="btn" href="https://rjvaleo.github.io/">See my work</a><a class="btn ghost" href="https://www.linkedin.com/in/rjvaleo">LinkedIn</a></div></div></div></section>')
page('why.html', 'Why me · Richard J. Valeo', 'Richard J. Valeo’s record against Pika’s Product Manager role.', WHY)

# ---------------------------------------------------------------- prototype (markup here, behaviour in assets/proto.js)
PROTO = open(os.path.join(HERE, '_proto.html'), encoding='utf-8').read()
page('prototype.html', 'Track to video prototype · Richard J. Valeo', 'A clickable prototype of a music-led video flow: load a track, check the map, plan the shots, draft and export. Sample data. No video is generated.', PROTO, '<script src="assets/proto.js"></script>')
