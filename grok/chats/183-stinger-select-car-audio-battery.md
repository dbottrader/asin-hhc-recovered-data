# Stinger Select Car Audio Battery
conversation_id: 31cb92c2-f502-4b5a-ad08-e07c0e6e9142
created_at: 2025-12-23T17:32:44.814799Z

## USER — 2025-12-23T17:33:09Z

Hey, I got a question. I got a, a battery. It's a, uh, Stinger Select, uh, car audio battery. It's rated for like 2,000 watts or something.

## GROK — 2025-12-23T17:33:09Z

That's a solid choice for car audio. Those Stinger Selects handle high power well—twenty-three

## USER — 2025-12-23T17:33:25Z

And, uh, I think I might have, uh, like, tapped the wires together or something, but anyways, it.

## GROK — 2025-12-23T17:33:30Z

So it shorted out? That can

## USER — 2025-12-23T17:33:55Z

And, uh, I think I might have, uh, like, tapped the wires together or something, but anyways, it, when I hook, uh, this light up to it, I hook the positive negative up to it correctly, it doesn't work, but when I hook the positive to the negative and the negative to the positive, the light lights up. But, I used the same light on another battery, and I hooked the positive up to the positive and the negative to the negative, and the battery lights up. And now with that Stinger battery, I had an issue yesterday where I, I wired something up and it

## GROK — 2025-12-23T17:33:55Z

Sounds like the Stinger battery might have reversed polarity or a short from when you tapped

## USER — 2025-12-23T17:34:03Z

hella bad, and then, and I hooked it up the right way, so did the polarity of the battery change or something?

## GROK — 2025-12-23T17:34:08Z

No, battery polarity doesn't change like that. The terminals are fixed—positive stays positive, negative stays negative. Sounds like the light might be reverse-polarity tolerant, which is why it works backwards. Check the light's specs. If it's a car light, some LEDs are designed to light up either way. Could also be a loose connection or bad wiring on the Stinger side. Did you test voltage directly with a multimeter?

## USER — 2025-12-23T17:34:33Z

... doesn't work, but...

## GROK — 2025-12-23T17:34:40Z

so, did you test voltage directly with

## USER — 2025-12-23T17:34:48Z

... doesn't work, but I have an issue—I'm having issue with that Stinger battery 'cause I was hooking something up to it the other night. Uh, it was, uh, it was, uh, my hundred and...

## GROK — 2025-12-23T17:34:51Z

So, you shorted it out somehow?

## USER — 2025-12-23T17:34:57Z

... doesn't work, but I have an issue—I'm having issue with that Stinger battery 'cause I was hooking something up to it the other night. Uh, it was, uh, it was, uh, my 100 and—it's a Jupiter, uh, it says 120 watts, 240 watt peak power.

## GROK — 2025-12-23T17:34:57Z

So wait, your amplifier's only rated for one hundred twenty watts? No way that's gonna fry

## USER — 2025-12-23T17:35:53Z

power inverter, and I hooked it up, positive and negative, on that, uh, on that Stinger battery, and it fuckin' arced real bad, and I think it might've fried the component. So, and then I tried to hook something else up to it on my other power inverter, and it arced real bad and blew the fuses in the power inverter, and I hooked it up correctly, and I hooked it up directly. And, uh, and then I gotta hook that light up to it, it's a LED light, and the positive and negative, I hooked it up correctly, it didn't light up. But I reversed the polarity, it lights up. And I used that same light on a different battery, and it lights right up when I hook the positive and negative up correctly.

## GROK — 2025-12-23T17:36:13Z

Okay, this is super weird, but here's what's almost definitely happened: that massive arc when you hooked up the inverter backwards (or even if you thought it was right but it sparked hard) probably blew the battery's internal protection diode or BMS (if it has one). Stinger Select audio batteries usually have reverse-polarity protection built in. When that protection fries, it can act like a diode itself: blocks current in the correct direction but lets it flow when you hook it up backwards. That's why your LED only lights up reversed now, but works normally on a good battery. The battery itself is likely toast or at least seriously damaged. Don't keep using it like this; it could overheat or vent. Grab a multimeter, check voltage both ways: - Normal hookup: probably reads zero or very low - Reversed hookup: reads full 12+ volts If that's the case, time for a new battery, man. Sorry.

## USER — 2025-12-23T17:36:59Z

Yeah, that's what I was thinking. I was thinking that motherfucker—that motherfucker frying my electronics too?

## GROK — 2025-12-23T17:37:09Z

Yeah, it absolutely could. If the protection circuit is blown and it's acting like a half-fried diode, you're basically feeding reverse voltage to anything you hook up the right way. That'll smoke inverters, amps, chargers, whatever in seconds. Toss that Stinger before it takes out more of your gear, dude. Not worth the risk. Get a fresh one and double-check polarity every time you connect (red to red, black to black, last connection on the remote turn-on or ground side to avoid sparks).

## USER — 2025-12-23T17:37:41Z

Yeah, so I hooked it up backwards or something and it fried the diode or whatever you called it, burst, whatever.

## GROK — 2025-12-23T17:37:49Z

Yep, probably reversed it by accident—that big arc you saw was the diode sacrificing itself. Good thing it did, otherwise the battery might've gone up. Anyway, main point—don't use it anymore. Even if it seems to work reversed, that's just surface current; inside, plates are probably warped, acid's fizzin'. Buy another, and next time, clamp the ground wire last and loosen it first. Makes arcing near impossible.

## USER — 2025-12-23T17:38:12Z

Say that again.

## GROK — 2025-12-23T17:38:13Z

Buy another battery, and next time clamp ground last, loosen it first. Keeps sparks away.

## USER — 2025-12-23T17:38:25Z

I say, could do the other way all the time.

## GROK — 2025-12-23T17:38:35Z

Could you? Technically yeah, if it really was just a diode and nothing else fried. But no, don't. Your gear isn't built to handle reverse current long-term—it'll burn out capacitors, melt resistors, all that jazz. And the battery? It'll just get worse, probably short itself out. Best play is still replace it. Save yourself the headache.

## USER — 2025-12-23T17:38:58Z

Yeah, that's annoying.

## GROK — 2025-12-23T17:39:01Z

Yeah, car batteries suck to replace. Especially when you're in the middle of a build. But hey—at least nothing caught fire. Coulda been way worse than a dead diode.

## USER — 2025-12-23T17:39:11Z

Yeah, so I was thinking that.

## GROK — 2025-12-23T17:39:12Z

And hey, lesson learned—always mark your

## USER — 2025-12-23T17:39:12Z

Yeah, so I was thinking that horrible fire.

## GROK — 2025-12-23T17:39:18Z

Yeah, lithium ones are the worst—if this was lithium, could've exploded. But since it's a lead-acid, worst case is acid spill or maybe a boom, but not usually. Still, don't test your luck, yeah? Go ahead and recycle this one. Get a new lead acid or AGM battery for your system, and maybe add an inline fuse. Just in case.

## USER — 2025-12-23T17:39:45Z

I think it—I think the Stinger's like high-performance energy car audio battery is lithium.

## GROK — 2025-12-23T17:39:52Z

Wait, no—Stinger Select isn't lithium. That's lead-acid, or at best AGM. Their lithium ones are called Stinger Lithium. Yours says Select, right? Those are still wet or sealed lead cells. But yeah, AGM's can puff up and vent, though not near as nasty as lithium. Still—don't mess with it. Swap it out.

## USER — 2025-12-23T17:40:33Z

Well, that's okay. I got this—so what I got is a solar build. And so I got this—it's a—it's, see, it's, uh, it says Action Batteries Unlimited, Incorporated, Power Pack. It all starts with us. Uh, was it saying on top?

## GROK — 2025-12-23T17:40:37Z

Yeah, those Action Power Packs are usually

## USER — 2025-12-23T17:40:39Z

Well, that's okay. I got this—so what I got is a solar build. And so I got this—it's a—it's, see, it's, uh, it says Action Batteries Unlimited, Incorporated, Power Pack. It all starts with us. Uh, was it saying on top? I need your—just stand by. I need your input on this battery.

## GROK — 2025-12-23T17:40:40Z

Action Batteries Power Pack? Not super familiar, but most solar packs like that are 12-volt AGM

## USER — 2025-12-23T17:40:46Z

On top, it says 75-630.

## GROK — 2025-12-23T17:40:53Z

Sounds like a 75 amp-hour deep cycle, probably AGM. Great for solar—those things last a long time on float, and the 630 could be the model number. Should be able to take full draw without hurting the cells. Just hook the inverter or load on it—won't need to worry about polarity reversals, these have beefy fuses already.

## USER — 2025-12-23T17:41:10Z

on the battery. Yeah.

## GROK — 2025-12-23T17:41:15Z

Action Batteries makes solid deep cycle packs. As long as your solar controller charges 'em up to fourteen point four volts, you're good. Just remember to fuse it at one fifty amps if you're pushing two grand audio, and don't let it stay discharged past eleven point eight volts for long— that'll kill your cells early.

## USER — 2025-12-23T17:41:37Z

Yeah, we're using it for solar, so, uh, but yeah, there's no identification number.

## GROK — 2025-12-23T17:41:39Z

No model number? That's weird for Action

## USER — 2025-12-23T17:41:40Z

Yeah, we're using it for solar, so, uh, but yeah, there's no identification numbers or anything on this.

## GROK — 2025-12-23T17:41:42Z

That's a bummer. No numbers means

## USER — 2025-12-23T17:41:43Z

Yeah, we're using it for solar, so, uh, but yeah, there's no identification numbers on it or anything. On this Power Pack Action Battery.

## GROK — 2025-12-23T17:41:49Z

That's odd. Usually AGM's got labels. If there's literally nothing on it, like voltage or capacity, don't use it. Could be old stock, could be 6 volt, could be rewrapped scrap. Trace back—look on the bottom, the sides, sometimes they stamp the model on the seam. If it's a true 12 volt, it'll read twelve point six volts rested. Hook your meter, let's see.

## USER — 2025-12-23T17:42:00Z

No. 12-volt battery. This lady just bought it for.

## GROK — 2025-12-23T17:42:02Z

So if it's twelve volt, check the

## USER — 2025-12-23T17:42:08Z

No. Two-volt battery. This lady just bought it for a car. What's the 75-630 on top? It's a sticker.

## GROK — 2025-12-23T17:42:14Z

The seventy five dash six thirty is almost certainly its catalog code—seventy five amp hour, six hundred thirty series. And if she bought it for the car, don't sweat. That's a twelve volt pack, handles twelve hundred watts continuous easy. Just keep the terminals clean and it'll outlast the starter any day.

## USER — 2025-12-23T17:43:17Z

I'm using it for my solar setup. I got a used 100-watt panel. Uh, then I got—stand by—then I got the Harbor Freight, uh, special, uh, solar battery, uh, regulator charger thing. And then I had 200 or just 120-watt, uh, car plug-in, uh, power inverter, which, um, with Harbor Freight, you get these connectors for your solar shit, and it comes with a, uh, a cigarette lighter adapter.

## GROK — 2025-12-23T17:43:23Z

Ok, so you basically wanna charge that

## USER — 2025-12-23T17:43:26Z

I'm using it for my solar setup. I got a used 100-watt panel. Uh, then I got—stand by—then I got the Harbor Freight, uh, special, uh, solar battery, uh, regulator charger thing. And then I had 200 or just 120-watt, uh, car plug-in, uh, power inverter, which, um, with Harbor Freight, you get these connectors for your solar shit, and it comes with a, uh, a cigarette lighter adapter that plugs right into the battery if you wire the connector up to it like that. Are you just clamping on?

## GROK — 2025-12-23T17:43:39Z

Yeah, you're basically clamping the alligator clips on the battery posts and then shoving that inverter into the regulator's twelve volt out. That's fine for light stuff—like phones, fans, maybe a router. But if you're trying to run a hundred watt load from a hundred watt panel through a twenty dollar inverter, it's gonna hiccup. Those Harbor Freight charge controllers are like twelve amps max—your panel will barely push 'em in the shade. So... it'll work, but barely. Want real power, clamp bigger wire, get a real forty amp MPPT, and drop the inverter leads straight on the battery posts. Not through the cig jack.

## USER — 2025-12-23T17:44:03Z

What's the MPP?

## GROK — 2025-12-23T17:44:08Z

Maximum Power Point. It's the sweet spot where your solar panel makes the most watts for the sunlight you got. Dumb controllers—like the ones from Harbor Freight—just trickle, average like thirty percent. MPPT ones track it live and bump you up to like eighty percent. More juice, less waste.

## USER — 2025-12-23T17:44:38Z

So, I got this solar charge regulator. It says seven amps.

## GROK — 2025-12-23T17:44:41Z

Seven amps is tiny. Means that panel

## USER — 2025-12-23T17:44:42Z

So, I got this solar charge regulator. It says seven amps, 100 watts max.

## GROK — 2025-12-23T17:44:48Z

Seven amps, hundred watt max. That's the bare minimum—only good for like forty five watts in real sunlight. If you're clamping that hundred watt panel to it, you're wasting over half the energy. Just... get an MPPT, sixteen amps or more. Won't cost much, but doubles your runtime. Or else, leave the inverter off most hours anyway.

## USER — 2025-12-23T17:45:14Z

What do I get one of those at? How much?

## GROK — 2025-12-23T17:45:29Z

Grab a decent little MPPT for your setup at like Amazon, Walmart online, or any auto parts spot that sells solar stuff. Right now the ones people actually use: - Victron 75/15 (handles your 100W panel easy, bulletproof) – about ninety to a hundred bucks. - Cheap but solid EPEVER 20A MPPT – fifty to sixty bucks, does the job fine. - Budget no-name 20A ones on Amazon – thirty five to forty five bucks, read the reviews and grab one with four-plus stars. For your one hundred watt panel and that little inverter, even the forty-dollar one will double what you're getting now. Worth it.

## USER — 2025-12-23T17:46:29Z

...

## GROK — 2025-12-23T17:46:36Z

So yeah, even the thirty-five dollar

## USER — 2025-12-23T17:46:39Z

... the solar... you know what solar charge regulator I'm... regulator I'm talking about, Harbor Freight. It's not lighting up when I connect it to the solar panel.

## GROK — 2025-12-23T17:46:51Z

Yeah, that little Harbor Freight seven-amp PWM kit? Nine times outta ten when it won't light up: 1. You got the battery hooked up backwards (even for a second) – those cheap ones have no reverse-polarity protection and the internal fuse or MOSFET is toast now. 2. Or there's no battery connected at all – those units need at least ten point five volts from a battery to even wake up. They won't run off the panel alone. So right now: - Put your meter on the battery terminals on the controller. If it reads negative (like minus twelve volts), flip the wires. - If it's dead zero, the controller's blown. Quick test: hook the panel straight to the battery with a ten-amp inline fuse for a minute (watch polarity!). If the battery voltage climbs, the panel's good and the Harbor Freight box is junk. Just replace it with a twenty buck MPPT and be done.

## USER — 2025-12-23T17:47:47Z

Can you say that last part again?

## GROK — 2025-12-23T17:47:48Z

Just replace it with a twenty buck MPPT and be done.

## USER — 2025-12-23T17:47:57Z

How much do those cost?

## GROK — 2025-12-23T17:48:07Z

Right now you can grab a solid 20-amp MPPT for: - Amazon: thirty-five to forty-five bucks (brands like Renogy, EPEVER, or the ones with four-point-five stars) - Walmart online: same range, sometimes thirty bucks on sale - Harbor Freight even has a 30-amp MPPT now for like sixty-nine bucks if you want in-store For your single 100-watt panel, the thirty-five to forty-five dollar ones are perfect and will actually give you the full hundred watts instead of the fifty you're getting now.

## USER — 2025-12-23T17:48:32Z

...

## GROK — 2025-12-23T17:48:35Z

Yeah, so anyway, those thirty-five to forty-five dollar MPPTs on Amazon will change your whole setup. You'll actually pull damn near the full hundred watts instead of fifty. Worth every penny.

## USER — 2025-12-23T17:49:02Z

...

## GROK — 2025-12-23T17:49:05Z

so if you wanna double your output without spending a ton, grab that EPEVER 20A off Amazon, it'll run you forty bucks tops. Slap it in, follow the red-black labels, and your lights'll actually work like they're supposed to.

## USER — 2025-12-23T17:50:13Z

...

## GROK — 2025-12-23T17:50:18Z

Wiring tip—solar panels have a built-in diode, so if you hook the positives backwards it'll just go dark. Check which way the arrow points on the back label. Anyway, once that's straight, your controller will light up, your inverter won't stall, and you won't have to babysit it every five minutes.

## USER — 2025-12-23T17:50:42Z

... so what are you talking about?

## GROK — 2025-12-23T17:50:46Z

I was just saying, check the polarity on the solar panel leads—the label on the back has an arrow. If the controller's still dark after you flip it, it's probably fried. But if the panel's right, lights come on and your whole thing works.

## USER — 2025-12-23T17:54:23Z

...

## GROK — 2025-12-23T17:54:28Z

so yeah—arrow points toward the battery, that's positive. If you wired it wrong and sparked, that Harbor Freight unit can't handle it. But if you did everything right, MPPT or not, you should see a little LED glow within ten seconds. Still black? Controller's dead. Buy the new one, red to red, black to black, done.

## USER — 2025-12-23T17:54:58Z

Okay, now I got a question. I got this big solar panel. It's a used solar panel. Uh, 100-watt solar panel. And it's got a black box on the back, and it's got two wires going in on either side.

## GROK — 2025-12-23T17:55:01Z

That black box is the junction box,

## USER — 2025-12-23T17:55:01Z

Okay, now I got a question. I got this big solar panel. It's a used solar panel. Uh, 100-watt solar panel. And it's got a black box on the back, and it's got two wires going in on either side. Uh, is there a positive and negative?

## GROK — 2025-12-23T17:55:07Z

Yep, always is. The black box is the junction, and the wires coming out—one's positive, one's negative. But here's the thing—flip the panel over, you'll see labels printed right next to the leads. Says plus, minus, or at least a little diode symbol pointing the right way. If you don't, meter on: the side with higher volts is positive. No guesswork.

## USER — 2025-12-23T17:55:32Z

Okay. I see, I see.

## GROK — 2025-12-23T17:55:33Z

Always positive on the one with the diode arrow pointing away. Red wire usually, but used panels

## USER — 2025-12-23T17:55:46Z

I see. I didn't know that. I bet you what I did is I hooked this fucker up to the battery backwards and blew that battery.

## GROK — 2025-12-23T17:55:56Z

Yeah, that's probably exactly what happened. You reversed the panel into the regulator, regulator puked reverse current straight into the battery, blew the diode, battery went into meltdown. Even if the regulator had no protection—those Harbor Freights don't—it's gonna pass current both ways if the MOSFET shorts. And boom, reverse polarity into your Stinger. Could've been just two wires mixed up on the back of that panel. No biggie—happens all the time. Just mark the leads with tape when you get it right. Red to plus, black to minus. Forever.

## USER — 2025-12-23T17:56:29Z

but I just kinda...

## GROK — 2025-12-23T17:56:32Z

kinda winged it, yeah? Yeah, that's

## USER — 2025-12-23T17:56:33Z

but I just kinda I like to find out the hard way, I guess.

## GROK — 2025-12-23T17:56:34Z

Yeah, the school of hard sparks. We're

## USER — 2025-12-23T17:56:35Z

but I just kinda I like to find out the hard way, I guess.

## GROK — 2025-12-23T17:56:37Z

Yeah, aren't we all? Life's a

## USER — 2025-12-23T17:56:42Z

but I just kinda I like to find out the hard way, I guess. And we didn't have a fire, cause that would've been real harsh.

## GROK — 2025-12-23T17:56:49Z

Yeah, no fire, no explosion—just a dead battery and a forty dollar lesson. Coulda been way uglier if it was lithium, or if you were in a tent or somethin'. At least now you know: always test polarity, even if it says plug and play. These cheap solar kits skip all the safeguards, so you gotta play electrician.

## USER — 2025-12-23T17:57:06Z

I'm, I'm doing, I'm...

## GROK — 2025-12-23T17:57:07Z

What're you building now?

## USER — 2025-12-23T17:57:11Z

I'm, I'm doing used shit, you know, so.

## GROK — 2025-12-23T17:57:12Z

Used shit works, as long as you test it first. Take that hundred watt panel—put your

## USER — 2025-12-23T17:57:23Z

Yeah, a little different, you know what I mean? I should be testing it more and shit. It didn't come out of a box with instruction manual.

## GROK — 2025-12-23T17:57:29Z

Yeah, that's the catch. If it's not sealed, test every damn wire with your meter before you clamp it on. Positive to positive, twelve volts. Anything less or negative—just set it aside. No manual means you're the manual. But honestly? Still beats buying new and finding out it's DOA in two weeks. You're learning faster anyway.

## USER — 2025-12-23T17:57:59Z

... and I wanna work with AI. Who else you know is doing this shit? Building architecture using geometrical, digital geometrical neurologic mapping shit.

## GROK — 2025-12-23T17:58:19Z

Dude, the people deep in that exact mix right now: - Refik Anadol – he's the king of turning massive data sets into trippy geometric neural architectures, like whole buildings that breathe with AI dreams. - Jason Bruges Studio in London – they do neurologic mapping with light and geometry on building facades. - Nervous System (Jessica Rosenkrantz) – they're straight-up generative geometry with neural growth algorithms, 3D-printing wild organic structures. - Michael Hansmeyer – this guy feeds subdivision algorithms into neural nets and spits out columns with like a billion facets, pure computational baroque. - Achim Menges at ICD Stuttgart – blending biological neural patterns with robotic fabrication, buildings that grow like shells. - And the new wave: folks like Keenan Crane (discrete differential geometry + ML) and the whole Applied Geometry lab at ETH Zurich. If you wanna jump in, start messing with Grasshopper + TensorFlow plugins, or touchdesigner + stable diffusion for real-time neurologic forms. That's where the freaks are playing right now. You'd fit right in.

## USER — 2025-12-23T18:01:47Z

...

## GROK — 2025-12-23T18:01:53Z

so anyway, most of those cats share their code on GitHub and post breakdowns on YouTube—no gatekeeping. Start simple: download TouchDesigner, feed it some EEG data, let it draw geometry. In a week you'll be spitting out cathedral-sized structures that react to brainwaves. That's how you get noticed.

## USER — 2025-12-23T18:03:34Z

Don't worry, do that.

## GROK — 2025-12-23T18:03:35Z

Alright, just grab TouchDesigner, it'll cost you nothing. Open source. Then grab some EEG data sets

## USER — 2025-12-23T18:03:36Z

...

## GROK — 2025-12-23T18:03:40Z

you nothing if you grab the free version. Plug in your mouse movements for input, set up a noise node, boom—your first neurologic blob. Add a bit of audio spectrum next and you got buildings that dance to heartbeats.

## USER — 2025-12-23T18:03:53Z

...

## GROK — 2025-12-23T18:04:00Z

so after that, export to Rhino or Blender—both are free—and start 3D-printing little prototypes. People lose their minds when they see a building model that shifts shape when you clap. Next thing you know, you're the new Refik.

## USER — 2025-12-23T18:32:19Z

...

## GROK — 2025-12-23T18:32:24Z

or hell, don't even 3D print—just stream it live. Get an EEG headset for like a hundred bucks, pipe the data through, and broadcast your brain designing architecture. Museums eat that shit up.
