// simple SVG characters; palette passed in
function boss(p){return `<svg viewBox="0 0 300 420" width="100%" height="100%">
<ellipse cx="150" cy="400" rx="120" ry="14" fill="${p.shadow}"/>
<path d="M40 420 Q40 250 150 245 Q260 250 260 420Z" fill="${p.shirt}" stroke="${p.line}" stroke-width="${p.sw}"/>
<path d="M120 250 L150 300 L180 250" fill="none" stroke="${p.line}" stroke-width="${p.sw}"/>
<circle cx="150" cy="150" r="92" fill="${p.skin}" stroke="${p.line}" stroke-width="${p.sw}"/>
<path d="M62 125 Q80 50 150 55 Q220 50 238 125 Q200 95 150 98 Q100 95 62 125Z" fill="${p.hair}"/>
<path d="M98 128 L132 140 M202 128 L168 140" stroke="${p.line}" stroke-width="9" stroke-linecap="round"/>
<circle cx="120" cy="158" r="9" fill="${p.line}"/><circle cx="180" cy="158" r="9" fill="${p.line}"/>
<ellipse cx="150" cy="208" rx="30" ry="22" fill="${p.mouth}" stroke="${p.line}" stroke-width="5"/>
<path d="M232 120 q12 18 0 30 q-12 -12 0 -30z" fill="${p.sweat}"/>
<rect x="225" y="270" width="58" height="96" rx="10" fill="${p.phone}" stroke="${p.line}" stroke-width="${p.sw}" transform="rotate(14 254 318)"/>
</svg>`}
function girl(p){return `<svg viewBox="0 0 300 420" width="100%" height="100%">
<ellipse cx="150" cy="400" rx="110" ry="14" fill="${p.shadow}"/>
<path d="M55 420 Q55 265 150 258 Q245 265 245 420Z" fill="${p.blazer}" stroke="${p.line}" stroke-width="${p.sw}"/>
<path d="M150 262 L125 330 L150 420 L175 330Z" fill="${p.inner}"/>
<path d="M70 175 Q60 60 150 52 Q240 60 230 175 L230 250 Q200 230 205 175 L95 175 Q100 230 70 250Z" fill="${p.hair}"/>
<ellipse cx="150" cy="165" rx="72" ry="84" fill="${p.skin}" stroke="${p.line}" stroke-width="${p.sw}"/>
<path d="M78 140 Q110 70 160 78 Q210 80 224 140 Q190 110 150 118 Q105 112 78 140Z" fill="${p.hair}"/>
<path d="M112 168 q12 -10 24 0 M164 168 q12 -10 24 0" stroke="${p.line}" stroke-width="7" fill="none" stroke-linecap="round"/>
<path d="M136 210 q14 10 28 0" stroke="${p.line}" stroke-width="6" fill="none" stroke-linecap="round"/>
<rect x="20" y="285" width="95" height="120" rx="8" fill="${p.book}" stroke="${p.line}" stroke-width="${p.sw}" transform="rotate(-10 67 345)"/>
<circle cx="214" cy="370" r="13" fill="none" stroke="${p.accent}" stroke-width="6"/>
</svg>`}
