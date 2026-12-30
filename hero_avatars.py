"""Original animated comic-style SVG hero avatars + speaking Hero Stage.

Pure SVG + CSS + browser speechSynthesis:
- Zero external image assets (no broken links, no copyright takedowns)
- Mouth/jaw lip-syncs while browser voice speaks
- Voice tone changes per hero (pitch, speed, volume) so each hero sounds distinct
- Word-by-word subtitle highlight inside the hero's speech bubble
"""

from __future__ import annotations

import html as _html
import json

import streamlit.components.v1 as components

from heroes import get_hero


def _hulk_svg() -> str:
    return """
<g class="h-body">
  <!-- Rising rage flames -->
  <g opacity="0.55">
    <path class="flame f1" d="M42 250 Q30 210 48 185 Q45 215 62 225 Q70 195 62 175 Q90 205 78 250 Z" fill="#ef4444"/>
    <path class="flame f2" d="M180 250 Q170 205 190 180 Q188 210 200 222 Q212 192 204 170 Q232 205 218 250 Z" fill="#22c55e"/>
    <path class="flame f3" d="M110 260 Q105 225 125 205 Q122 232 138 240 Q145 218 140 200 Q162 230 155 260 Z" fill="#4ade80"/>
  </g>
  <!-- Purple torn waistband -->
  <path d="M56 246 L88 236 L106 245 L128 236 L152 245 L172 236 L204 246 L208 262 L52 262 Z" fill="#6d28d9" stroke="#4c1d95" stroke-width="3"/>
  <!-- Torso -->
  <path d="M42 244 L50 186 Q62 156 96 150 L164 150 Q198 156 210 186 L218 244 Z" fill="#16a34a" stroke="#14532d" stroke-width="3"/>
  <path d="M54 178 Q70 164 95 168 L95 196 Q72 198 58 192 Z" fill="#22c55e" opacity="0.8"/>
  <path d="M206 178 Q190 164 165 168 L165 196 Q188 198 202 192 Z" fill="#15803d" opacity="0.8"/>
  <path d="M96 154 L92 196 M164 154 L168 196 M130 158 L130 238 M106 208 Q130 214 154 208 M106 224 Q130 230 154 224" stroke="#14532d" stroke-width="3.5" fill="none" stroke-linecap="round"/>
  <!-- Arms / fists -->
  <g class="arm-left"><path d="M48 184 Q28 196 28 226 L34 246 L56 242 L58 200 Z" fill="#15803d" stroke="#14532d" stroke-width="3"/><rect x="24" y="234" width="34" height="24" rx="8" fill="#22c55e" stroke="#14532d" stroke-width="3"/></g>
  <g class="arm-right"><path d="M212 184 Q232 196 232 226 L226 246 L204 242 L202 200 Z" fill="#15803d" stroke="#14532d" stroke-width="3"/><rect x="202" y="234" width="34" height="24" rx="8" fill="#22c55e" stroke="#14532d" stroke-width="3"/></g>
  <!-- Neck -->
  <rect x="106" y="126" width="48" height="30" rx="8" fill="#15803d"/>
  <g class="h-head">
    <!-- Ears -->
    <rect x="83" y="94" width="10" height="20" rx="4" fill="#16a34a" stroke="#14532d" stroke-width="2"/>
    <rect x="167" y="94" width="10" height="20" rx="4" fill="#16a34a" stroke="#14532d" stroke-width="2"/>
    <!-- Head -->
    <path d="M90 74 Q90 54 130 54 Q170 54 170 74 L172 112 Q170 138 130 142 Q90 138 88 112 Z" fill="#22c55e" stroke="#14532d" stroke-width="3"/>
    <!-- Hair -->
    <path d="M88 78 L86 50 L100 42 L115 46 L130 40 L148 45 L165 43 L174 52 L172 78 L162 68 L150 72 L138 65 L120 70 L105 65 L94 70 Z" fill="#111827"/>
    <!-- Angry brows -->
    <path d="M102 85 L123 93" stroke="#111827" stroke-width="7" stroke-linecap="round"/>
    <path d="M158 85 L137 93" stroke="#111827" stroke-width="7" stroke-linecap="round"/>
    <!-- Anger vein -->
    <path d="M159 76 L159 82 M156 79 L162 79" stroke="#dc2626" stroke-width="2.5" stroke-linecap="round"/>
    <!-- Eyes -->
    <g class="h-eyes">
      <ellipse cx="111" cy="96" rx="7.5" ry="4.5" fill="#ecfccb"/>
      <circle cx="112" cy="96" r="2.6" fill="#14532d"/>
      <ellipse cx="149" cy="96" rx="7.5" ry="4.5" fill="#ecfccb"/>
      <circle cx="148" cy="96" r="2.6" fill="#14532d"/>
    </g>
    <path d="M127 97 L123 110 L135 110" stroke="#15803d" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <!-- Talking mouth -->
    <g class="h-mouth">
      <rect x="111" y="118" width="38" height="14" rx="5" fill="#3f0d0d" stroke="#14532d" stroke-width="2"/>
      <rect x="114" y="119" width="32" height="4" fill="#f8fafc"/>
      <rect x="114" y="127" width="32" height="3" fill="#e2e8f0"/>
    </g>
  </g>
</g>
"""


def _ironman_svg() -> str:
    return """
<g>
  <circle class="spin-slow" cx="130" cy="105" r="98" fill="none" stroke="#38bdf8" stroke-opacity="0.45" stroke-width="2" stroke-dasharray="10 7"/>
  <circle class="spin-rev" cx="130" cy="105" r="84" fill="none" stroke="#f59e0b" stroke-opacity="0.4" stroke-width="2" stroke-dasharray="3 6"/>
</g>
<g class="h-body">
  <!-- Shoulders / armor -->
  <path d="M34 262 L42 190 Q60 162 96 156 L164 156 Q200 162 218 190 L226 262 Z" fill="#b91c1c" stroke="#7f1d1d" stroke-width="3"/>
  <path d="M42 190 Q62 166 92 166 L86 198 L40 208 Z" fill="#ef4444"/>
  <path d="M218 190 Q198 166 168 166 L174 198 L220 208 Z" fill="#ef4444"/>
  <path d="M92 158 L168 158 L158 236 L102 236 Z" fill="#f59e0b" stroke="#b45309" stroke-width="3"/>
  <path d="M104 158 L118 172 L142 172 L156 158 Z" fill="#d97706"/>
  <!-- Arc reactor -->
  <circle cx="130" cy="198" r="22" fill="#0f172a" stroke="#fbbf24" stroke-width="4"/>
  <circle cx="130" cy="198" r="15" fill="#22d3ee" opacity="0.4" class="arc-pulse"/>
  <circle cx="130" cy="198" r="11" fill="#cffafe" class="arc-pulse"/>
  <!-- Neck & Helmet -->
  <rect x="104" y="134" width="52" height="26" rx="6" fill="#b45309"/>
  <g class="h-head">
    <rect x="75" y="86" width="11" height="28" rx="3" fill="#f59e0b" stroke="#7f1d1d" stroke-width="2"/>
    <rect x="174" y="86" width="11" height="28" rx="3" fill="#f59e0b" stroke="#7f1d1d" stroke-width="2"/>
    <path d="M86 58 Q130 36 174 58 L180 108 Q176 140 130 146 Q84 140 80 108 Z" fill="#dc2626" stroke="#7f1d1d" stroke-width="3"/>
    <path d="M94 68 L166 68 L164 104 L152 134 L108 134 L96 104 Z" fill="#fbbf24"/>
    <path d="M96 104 L108 134 L112 122 L102 102 Z" fill="#d97706"/>
    <path d="M164 104 L152 134 L148 122 L158 102 Z" fill="#d97706"/>
    <path d="M96 86 L122 90 L138 90 L164 86" stroke="#92400e" stroke-width="3.5" fill="none" stroke-linecap="round"/>
    <g class="h-eyes" style="filter: drop-shadow(0 0 6px #22d3ee);">
      <path d="M100 92 L121 95 L119 101 L101 99 Z" fill="#ecfeff"/>
      <path d="M160 92 L139 95 L141 101 L159 99 Z" fill="#ecfeff"/>
    </g>
    <g class="h-mouth">
      <rect x="115" y="119" width="30" height="7" rx="3" fill="#450a0a"/>
      <rect x="118" y="121" width="24" height="3" rx="1.5" fill="#67e8f9"/>
    </g>
  </g>
</g>
"""


def _thor_svg() -> str:
    return """
<g>
  <polyline class="bolt b1" points="222,14 202,52 222,56 198,96" stroke="#7dd3fc" stroke-width="5" fill="none" stroke-linejoin="round" style="filter: drop-shadow(0 0 8px #38bdf8);"/>
  <polyline class="bolt b2" points="32,22 52,60 34,64 58,104" stroke="#e0f2fe" stroke-width="4" fill="none" stroke-linejoin="round" style="filter: drop-shadow(0 0 8px #38bdf8);"/>
</g>
<g class="h-body">
  <!-- Red cape -->
  <path d="M50 164 L28 262 L232 262 L210 164 Z" fill="#b91c1c" stroke="#7f1d1d" stroke-width="3"/>
  <!-- Armor -->
  <path d="M58 260 L64 182 Q84 156 102 154 L158 154 Q176 156 196 182 L202 260 Z" fill="#1e293b" stroke="#0f172a" stroke-width="3"/>
  <g fill="#cbd5e1" stroke="#64748b" stroke-width="2">
    <circle cx="96" cy="182" r="10"/><circle cx="130" cy="178" r="10"/><circle cx="164" cy="182" r="10"/>
    <circle cx="96" cy="214" r="10"/><circle cx="130" cy="210" r="10"/><circle cx="164" cy="214" r="10"/>
  </g>
  <!-- Mjolnir -->
  <g class="arm-right">
    <ellipse cx="216" cy="204" rx="10" ry="14" fill="none" stroke="#92400e" stroke-width="4"/>
    <rect x="211" y="132" width="10" height="66" rx="3" fill="#78350f"/>
    <rect x="186" y="98" width="60" height="36" rx="5" fill="#94a3b8" stroke="#334155" stroke-width="3"/>
    <rect x="192" y="103" width="48" height="8" rx="2" fill="#cbd5e1"/>
  </g>
  <!-- Neck & hair -->
  <rect x="110" y="130" width="40" height="26" fill="#fcd34d"/>
  <path d="M88 68 L80 128 L100 130 L98 72 Z" fill="#f59e0b"/>
  <path d="M172 68 L180 128 L160 130 L162 72 Z" fill="#f59e0b"/>
  <g class="h-head">
    <ellipse cx="130" cy="94" rx="36" ry="40" fill="#fde68a" stroke="#d97706" stroke-width="1.5"/>
    <!-- Beard -->
    <path d="M94 102 L98 128 Q112 150 130 152 Q148 150 162 128 L166 102 L158 120 L146 126 L114 126 L102 120 Z" fill="#d97706"/>
    <!-- Helmet -->
    <path d="M90 76 Q92 44 130 42 Q168 44 170 76 Z" fill="#cbd5e1" stroke="#64748b" stroke-width="2.5"/>
    <rect x="88" y="70" width="84" height="10" rx="3" fill="#94a3b8" stroke="#475569" stroke-width="2"/>
    <path d="M92 72 L62 52 L56 38 L76 48 L66 32 L95 58 Z" fill="#e2e8f0" stroke="#64748b" stroke-width="2"/>
    <path d="M168 72 L198 52 L204 38 L184 48 L194 32 L165 58 Z" fill="#e2e8f0" stroke="#64748b" stroke-width="2"/>
    <!-- Brows & eyes -->
    <path d="M106 84 L122 87" stroke="#92400e" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M154 84 L138 87" stroke="#92400e" stroke-width="3.5" stroke-linecap="round"/>
    <g class="h-eyes">
      <ellipse cx="114" cy="94" rx="6" ry="4" fill="#ffffff"/>
      <circle cx="114" cy="94" r="3" fill="#0284c7"/>
      <ellipse cx="146" cy="94" rx="6" ry="4" fill="#ffffff"/>
      <circle cx="146" cy="94" r="3" fill="#0284c7"/>
    </g>
    <path d="M127 96 L125 108 L133 108" stroke="#d97706" stroke-width="2.5" fill="none" stroke-linecap="round"/>
    <path d="M110 115 Q130 108 150 115 L146 121 Q130 118 114 121 Z" fill="#b45309"/>
    <g class="h-mouth">
      <rect x="119" y="119" width="22" height="9" rx="3" fill="#450a0a"/>
      <rect x="121" y="120" width="18" height="3" fill="#fff"/>
    </g>
  </g>
</g>
"""


def _cap_svg() -> str:
    return """
<g class="spin-slow" opacity="0.22">
  <polygon points="130,10 138,45 122,45" fill="#60a5fa"/><polygon points="130,200 138,165 122,165" fill="#60a5fa"/>
  <polygon points="35,110 70,102 70,118" fill="#60a5fa"/><polygon points="225,110 190,102 190,118" fill="#60a5fa"/>
</g>
<g class="h-body">
  <!-- Torso -->
  <path d="M52 260 L62 185 Q78 158 102 156 L158 156 Q182 158 198 185 L208 260 Z" fill="#1d4ed8" stroke="#1e3a8a" stroke-width="3"/>
  <path d="M60 234 L200 234 L202 248 L58 248 Z" fill="#dc2626"/>
  <rect x="118" y="231" width="24" height="20" rx="2" fill="#fbbf24" stroke="#92400e" stroke-width="2"/>
  <polygon points="130,172 135.5,186 150.5,186 138.5,195 143,209 130,200 117,209 121.5,195 109.5,186 124.5,186" fill="#f8fafc"/>
  <!-- Neck -->
  <rect x="112" y="132" width="36" height="26" fill="#fdba74"/>
  <g class="h-head">
    <circle cx="94" cy="105" r="7" fill="#fdba74"/><circle cx="166" cy="105" r="7" fill="#fdba74"/>
    <path d="M96 86 L164 86 L162 122 Q156 142 130 144 Q104 142 98 122 Z" fill="#fed7aa"/>
    <!-- Cowl -->
    <path d="M91 106 L90 72 Q90 44 130 44 Q170 44 170 72 L169 106 L161 106 L161 84 Q130 76 99 84 L99 106 Z" fill="#1e40af" stroke="#1e3a8a" stroke-width="2"/>
    <path d="M93 78 L78 64 L86 56 L97 70 Z" fill="#f8fafc"/>
    <path d="M167 78 L182 64 L174 56 L163 70 Z" fill="#f8fafc"/>
    <path d="M120 73 L130 52 L140 73 L134 73 L132 67 L128 67 L126 73 Z" fill="#f8fafc"/>
    <!-- Eyes & brows -->
    <path d="M106 91 L122 90" stroke="#7c2d12" stroke-width="3.5" stroke-linecap="round"/>
    <path d="M154 91 L138 90" stroke="#7c2d12" stroke-width="3.5" stroke-linecap="round"/>
    <g class="h-eyes">
      <ellipse cx="114" cy="97" rx="5.5" ry="3.8" fill="#fff"/><circle cx="114" cy="97" r="2.8" fill="#1e3a8a"/>
      <ellipse cx="146" cy="97" rx="5.5" ry="3.8" fill="#fff"/><circle cx="146" cy="97" r="2.8" fill="#1e3a8a"/>
    </g>
    <path d="M127 99 L125 111 L133 111" stroke="#d97706" stroke-width="2.5" fill="none" stroke-linecap="round"/>
    <g class="h-mouth">
      <rect x="116" y="121" width="28" height="10" rx="5" fill="#7f1d1d"/>
      <rect x="118" y="122" width="24" height="3.5" fill="#fff"/>
    </g>
  </g>
</g>
<!-- Vibranium shield -->
<g class="shield-gleam">
  <circle cx="218" cy="216" r="38" fill="#dc2626" stroke="#7f1d1d" stroke-width="3"/>
  <circle cx="218" cy="216" r="29" fill="#f8fafc"/>
  <circle cx="218" cy="216" r="20" fill="#dc2626"/>
  <circle cx="218" cy="216" r="11.5" fill="#1d4ed8"/>
  <polygon points="218,207 220.2,213 226.6,213 221.4,217 223.2,223 218,219.5 212.8,223 214.6,217 209.4,213 215.8,213" fill="#f8fafc"/>
</g>
"""


def _spiderman_svg() -> str:
    return """
<line x1="30" y1="0" x2="72" y2="130" stroke="#e2e8f0" stroke-width="2.5" stroke-dasharray="6 4" opacity="0.55"/>
<g class="h-body sway-group">
  <!-- Blue shoulders -->
  <path d="M48 260 L60 185 Q80 156 102 154 L158 154 Q180 156 200 185 L212 260 Z" fill="#1d4ed8" stroke="#1e3a8a" stroke-width="3"/>
  <!-- Red chest + arms with web pattern -->
  <path d="M96 154 L164 154 L178 260 L82 260 Z" fill="#dc2626" stroke="#7f1d1d" stroke-width="2"/>
  <path d="M48 260 L60 185 L88 168 L80 260 Z" fill="#dc2626" stroke="#7f1d1d" stroke-width="2"/>
  <path d="M212 260 L200 185 L172 168 L180 260 Z" fill="#dc2626" stroke="#7f1d1d" stroke-width="2"/>
  <g stroke="#111827" stroke-width="1.4" fill="none" opacity="0.85">
    <path d="M130 156 L130 258 M112 158 L104 258 M148 158 L156 258 M96 158 L90 256 M164 158 L170 256"/>
    <path d="M92 178 Q130 190 168 178 M88 200 Q130 212 172 200 M86 222 Q130 234 174 222"/>
  </g>
  <!-- Black spider emblem -->
  <ellipse cx="130" cy="190" rx="4.5" ry="10" fill="#111827"/>
  <path d="M126 184 L117 176 M126 188 L115 186 M126 192 L115 196 M127 196 L119 205 M134 184 L143 176 M134 188 L145 186 M134 192 L145 196 M133 196 L141 205" stroke="#111827" stroke-width="2.2" stroke-linecap="round"/>
  <!-- Mask head -->
  <g class="h-head">
    <ellipse cx="130" cy="98" rx="40" ry="46" fill="#dc2626" stroke="#7f1d1d" stroke-width="3"/>
    <g stroke="#111827" stroke-width="1.6" fill="none" opacity="0.9">
      <path d="M130 82 L130 52 M130 82 L104 58 M130 82 L156 58 M130 82 L92 78 M130 82 L168 78 M130 92 L98 122 M130 92 L162 122 M130 92 L118 142 M130 92 L142 142"/>
      <path d="M104 62 Q130 70 156 62 M96 74 Q130 84 164 74 M104 126 Q130 118 156 126"/>
    </g>
    <!-- Big spider eyes -->
    <g class="h-eyes">
      <path d="M94 98 Q105 78 125 85 L117 110 Q102 111 94 98 Z" fill="#111827"/>
      <path d="M99 97 Q107 84 120 88 L113 104 Q103 105 99 97 Z" fill="#f8fafc"/>
      <path d="M166 98 Q155 78 135 85 L143 110 Q158 111 166 98 Z" fill="#111827"/>
      <path d="M161 97 Q153 84 140 88 L147 104 Q157 105 161 97 Z" fill="#f8fafc"/>
    </g>
  </g>
</g>
<g class="talk-burst" opacity="0">
  <path d="M196 48 L206 56 L220 50 L222 64 L236 70 L226 80 L230 94 L214 92 L204 102 L196 90 L182 88 L188 74 L180 62 Z" fill="#fbbf24" stroke="#111827" stroke-width="2.5"/>
  <circle cx="198" cy="75" r="3" fill="#111827"/><circle cx="207" cy="75" r="3" fill="#111827"/><circle cx="216" cy="75" r="3" fill="#111827"/>
</g>
"""


def _strange_svg() -> str:
    return """
<g class="spin-slow" style="filter: drop-shadow(0 0 6px #f59e0b);">
  <circle cx="130" cy="105" r="104" fill="none" stroke="#f59e0b" stroke-width="2.5" stroke-dasharray="14 5 3 5"/>
  <circle cx="130" cy="105" r="95" fill="none" stroke="#fb923c" stroke-width="1.5"/>
  <polygon points="130,15 208,150 52,150" fill="none" stroke="#f59e0b" stroke-width="1.3" opacity="0.55"/>
  <polygon points="130,195 208,60 52,60" fill="none" stroke="#f59e0b" stroke-width="1.3" opacity="0.55"/>
</g>
<g class="spin-rev" style="filter: drop-shadow(0 0 6px #fbbf24);">
  <circle cx="130" cy="105" r="76" fill="none" stroke="#fbbf24" stroke-width="2" stroke-dasharray="6 4"/>
</g>
<g class="h-body">
  <!-- High cloak collar (red inner) -->
  <path d="M52 176 L44 74 Q70 94 94 118 L166 118 Q190 94 216 74 L208 176 Z" fill="#991b1b" stroke="#dc2626" stroke-width="3"/>
  <!-- Blue outer cloak & tunic -->
  <path d="M40 262 L48 164 L84 148 L176 148 L212 164 L220 262 Z" fill="#1e3a8a" stroke="#172554" stroke-width="3"/>
  <path d="M82 262 L88 150 L172 150 L178 262 Z" fill="#1d4ed8"/>
  <rect x="84" y="222" width="92" height="16" rx="4" fill="#f59e0b" stroke="#92400e" stroke-width="2"/>
  <path d="M88 150 L98 222 M172 150 L162 222" stroke="#fbbf24" stroke-width="3"/>
  <!-- Eye of Agamotto -->
  <ellipse cx="130" cy="184" rx="19" ry="23" fill="#d97706" stroke="#fbbf24" stroke-width="3"/>
  <ellipse cx="130" cy="184" rx="12" ry="15" fill="#78350f"/>
  <circle cx="130" cy="184" r="8" fill="#10b981" class="arc-pulse" style="filter: drop-shadow(0 0 8px #10b981);"/>
  <circle cx="130" cy="184" r="3" fill="#a7f3d0"/>
  <!-- Neck & face -->
  <rect x="112" y="132" width="36" height="22" fill="#fdba74"/>
  <g class="h-head">
    <ellipse cx="130" cy="96" rx="35" ry="42" fill="#fed7aa" stroke="#d97706" stroke-width="1.2"/>
    <!-- Hair with white temple streaks -->
    <path d="M93 88 Q88 46 130 44 Q172 46 167 88 L162 72 Q145 58 118 62 L98 74 Z" fill="#1f2937"/>
    <path d="M95 80 L103 66 L107 83 Z" fill="#f8fafc"/>
    <path d="M165 80 L157 66 L153 83 Z" fill="#f8fafc"/>
    <path d="M107 87 Q114 83 122 86" stroke="#1f2937" stroke-width="3" fill="none" stroke-linecap="round"/>
    <path d="M153 87 Q146 83 138 86" stroke="#1f2937" stroke-width="3" fill="none" stroke-linecap="round"/>
    <g class="h-eyes">
      <ellipse cx="114" cy="95" rx="5.5" ry="3.5" fill="#fff"/><circle cx="114" cy="95" r="2.8" fill="#1f2937"/>
      <ellipse cx="146" cy="95" rx="5.5" ry="3.5" fill="#fff"/><circle cx="146" cy="95" r="2.8" fill="#1f2937"/>
    </g>
    <path d="M127 96 L125 109 L133 109" stroke="#d97706" stroke-width="2.2" fill="none" stroke-linecap="round"/>
    <!-- Goatee -->
    <path d="M115 125 L145 125 L139 143 L121 143 Z" fill="#1f2937"/>
    <path d="M113 117 Q130 112 147 117 L143 122 Q130 119 117 122 Z" fill="#1f2937"/>
    <g class="h-mouth">
      <rect x="121" y="119" width="18" height="7" rx="3" fill="#450a0a"/>
      <rect x="122" y="120" width="16" height="2.5" fill="#fff"/>
    </g>
  </g>
</g>
"""


def _normal_svg() -> str:
    return """
<g class="h-body">
  <rect x="70" y="165" width="120" height="95" rx="24" fill="#4c1d95" stroke="#8b5cf6" stroke-width="3"/>
  <rect x="118" y="140" width="24" height="26" fill="#6d28d9"/>
  <g class="h-head">
    <line x1="130" y1="36" x2="130" y2="22" stroke="#a78bfa" stroke-width="4"/>
    <circle cx="130" cy="20" r="7" fill="#22d3ee" class="arc-pulse"/>
    <rect x="78" y="38" width="104" height="104" rx="26" fill="#ede9fe" stroke="#6d28d9" stroke-width="4"/>
    <!-- Graduation cap -->
    <polygon points="56,40 130,20 204,40 130,60" fill="#1e293b" stroke="#334155" stroke-width="2"/>
    <rect x="104" y="44" width="52" height="14" rx="4" fill="#1e293b"/>
    <path d="M198 40 L202 66" stroke="#fbbf24" stroke-width="3.5" stroke-linecap="round"/>
    <circle cx="202" cy="68" r="5" fill="#fbbf24"/>
    <g class="h-eyes">
      <circle cx="108" cy="88" r="9" fill="#4c1d95"/><circle cx="110" cy="86" r="3" fill="#fff"/>
      <circle cx="152" cy="88" r="9" fill="#4c1d95"/><circle cx="154" cy="86" r="3" fill="#fff"/>
    </g>
    <g class="h-mouth">
      <path d="M114 114 Q130 128 146 114 Z" fill="#4c1d95"/>
    </g>
  </g>
</g>
"""


_SVG_MAP = {
    "hulk": _hulk_svg,
    "ironman": _ironman_svg,
    "thor": _thor_svg,
    "cap": _cap_svg,
    "spiderman": _spiderman_svg,
    "strange": _strange_svg,
    "normal": _normal_svg,
}


def hero_svg(hero_key: str | None) -> str:
    h = get_hero(hero_key)
    # find canonical key
    k = (hero_key or "normal").strip().lower()
    fn = _SVG_MAP.get(k, _normal_svg)
    return f'<svg viewBox="0 0 260 262" xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" aria-label="{_html.escape(h["name"])}">{fn()}</svg>'


# Shared CSS for animated avatars (used in both pure-markdown cards and the speaking stage)
AVATAR_CSS = """
@keyframes avBreathe { 0%,100% { transform: translateY(0) scale(1); } 50% { transform: translateY(-3px) scale(1.012); } }
@keyframes avHeadBob { 0%,100% { transform: rotate(0deg); } 50% { transform: rotate(-1.6deg); } }
@keyframes avBlink { 0%,91%,100% { transform: scaleY(1); } 94% { transform: scaleY(0.12); } 97% { transform: scaleY(1); } }
@keyframes avMouth { 0% { transform: scaleY(0.35); } 100% { transform: scaleY(1.55); } }
@keyframes avSpin { to { transform: rotate(360deg); } }
@keyframes avSpinRev { to { transform: rotate(-360deg); } }
@keyframes avArc { 0%,100% { opacity: 0.65; } 50% { opacity: 1; } }
@keyframes avFlash { 0%,88%,100% { opacity: 0.15; } 90%,94% { opacity: 1; } 92% { opacity: 0.2; } }
@keyframes avRage { 0%,100% { transform: translate(0,0) rotate(0deg); } 25% { transform: translate(-2.5px,-1px) rotate(-0.8deg); } 75% { transform: translate(2.5px,1px) rotate(0.8deg); } }
@keyframes avSway { 0%,100% { transform: rotate(-2.6deg); } 50% { transform: rotate(2.6deg); } }
@keyframes avFlame { 0%,100% { transform: translateY(0) scaleY(1); opacity: 0.55; } 50% { transform: translateY(-8px) scaleY(1.18); opacity: 0.9; } }
@keyframes avBurst { 0%,100% { opacity: 1; transform: scale(0.9); } 50% { opacity: 1; transform: scale(1.12); } }

.h-body { transform-origin: 130px 245px; animation: avBreathe 3.4s ease-in-out infinite; }
.h-head { transform-origin: 130px 125px; animation: avHeadBob 4.5s ease-in-out infinite; }
.h-eyes { transform-box: fill-box; transform-origin: center; animation: avBlink 4.2s infinite; }
.h-mouth { transform-box: fill-box; transform-origin: center top; transform: scaleY(0.7); }
.spin-slow { transform-origin: 130px 105px; animation: avSpin 26s linear infinite; }
.spin-rev { transform-origin: 130px 105px; animation: avSpinRev 20s linear infinite; }
.arc-pulse { animation: avArc 1.8s ease-in-out infinite; }
.bolt { animation: avFlash 2.4s infinite; }
.bolt.b2 { animation-duration: 3.1s; animation-delay: 0.7s; }
.flame { transform-origin: center bottom; transform-box: fill-box; animation: avFlame 1.1s ease-in-out infinite; }
.flame.f2 { animation-duration: 0.9s; animation-delay: 0.2s; }
.flame.f3 { animation-duration: 1.3s; animation-delay: 0.4s; }
.sway-group { transform-origin: 40px 0px; animation: avSway 3.2s ease-in-out infinite; }
.talk-burst { transform-box: fill-box; transform-origin: center; }

.hm-angry .h-body { animation: avRage 0.32s linear infinite; }
.talking.hm-angry .h-body { animation-duration: 0.16s; }
.talking .h-mouth { animation: avMouth 0.16s infinite alternate ease-in-out; }
.talking.hm-fun .h-head { animation: avHeadBob 0.4s ease-in-out infinite; transform: translateY(1.5px); }
.talking.hm-fun .h-eyes { transform: scaleY(0.85); }
.talking .talk-burst { animation: avBurst 0.35s infinite; }
.shield-gleam { transform-origin: 218px 216px; }
"""


def hero_stage_card_html(hero_key: str | None, subtitle: str | None = None) -> str:
    """Pure HTML/CSS card for st.markdown (no iframe) — used in the top Hero Bar."""
    h = get_hero(hero_key)
    k = (hero_key or "normal") if (hero_key or "normal") in _SVG_MAP else "normal"
    c = h["colors"]
    sub = subtitle or h["style_desc"]
    return f"""
<div style="background: linear-gradient(135deg, {c['bg1']}, {c['bg2']}); border:1px solid {c['c1']}66; border-radius:20px; padding:14px 18px; display:flex; align-items:center; gap:18px; box-shadow:0 10px 30px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.08); margin-bottom:8px;">
  <div style="width:92px; height:94px; flex-shrink:0; border-radius:16px; background:radial-gradient(circle at 50% 45%, {c['glow']}, transparent 75%); padding:2px;">
    {hero_svg(k)}
  </div>
  <div style="flex:1; min-width:0;">
    <div style="display:flex; align-items:center; flex-wrap:wrap; gap:8px;">
      <span style="font-weight:800; font-size:1.25rem; color:#fff;">{_html.escape(h['name'])}</span>
      <span style="font-size:0.72rem; font-weight:700; letter-spacing:0.04em; padding:3px 9px; border-radius:999px; background:{c['c1']}26; color:{c['c1']}; border:1px solid {c['c1']}55;">{_html.escape(h['mood_label'])}</span>
    </div>
    <div style="font-size:0.84rem; font-weight:600; color:#CBD5E1; margin-top:2px;">{_html.escape(h['title'])}</div>
    <div style="font-size:0.84rem; color:#94A3B8; margin-top:5px; line-height:1.45;">{_html.escape(sub)}</div>
  </div>
</div>
"""


def render_hero_stage(
    hero_key: str | None,
    speech_text: str,
    caption: str = "",
    speech_id: str = "",
    auto_speak: bool = True,
    rate: float = 1.0,
    compact: bool = False,
    height: int | None = None,
) -> None:
    """Renders the waifu-style animated character stage with lip-synced voice and live subtitles."""
    h = get_hero(hero_key)
    k = (hero_key or "normal") if (hero_key or "normal") in _SVG_MAP else "normal"
    c = h["colors"]
    vc = h["voice"]
    mood_class = f"hm-{h['mood']}"

    speech_clean = (speech_text or "").strip()
    caption_clean = (caption or h["tagline"]).strip()

    tpl = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* { box-sizing: border-box; }
body { margin: 0; background: transparent; font-family: 'Segoe UI', system-ui, sans-serif; }
.stage {
  position: relative;
  background: linear-gradient(135deg, __BG1__, __BG2__);
  border: 1px solid __C1A__;
  border-radius: 20px;
  padding: 12px 14px;
  display: flex;
  gap: 14px;
  align-items: stretch;
  overflow: hidden;
  box-shadow: 0 12px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.08);
}
.glow-orb {
  position: absolute; left: -40px; top: -50px; width: 240px; height: 240px;
  border-radius: 50%; pointer-events: none;
  background: radial-gradient(circle, __GLOW__ 0%, transparent 70%);
  opacity: 0.8;
}
.avatar-box {
  position: relative; z-index: 1;
  width: __AVW__px; min-width: __AVW__px; height: __AVH__px;
  align-self: center;
  border-radius: 18px;
  background: radial-gradient(circle at 50% 50%, __C1B__ 0%, rgba(15,23,42,0.55) 80%);
  border: 1px solid __C1A__;
  padding: 4px;
  overflow: hidden;
}
.right-col { position: relative; z-index: 1; flex: 1; min-width: 0; display: flex; flex-direction: column; justify-content: space-between; gap: 6px; }
.top-row { display: flex; align-items: center; flex-wrap: wrap; gap: 7px; }
.hero-name { font-weight: 800; color: #fff; font-size: 1.05rem; }
.badge { font-size: 0.66rem; font-weight: 800; letter-spacing: 0.05em; padding: 2px 8px; border-radius: 999px; background: __C1B__; color: __C1__; border: 1px solid __C1A__; }
.eq { display: inline-flex; align-items: flex-end; gap: 2px; height: 13px; margin-left: 2px; opacity: 0.35; }
.eq span { width: 3px; height: 4px; background: __C1__; border-radius: 2px; transition: height 0.1s; }
.talking .eq { opacity: 1; }
.talking .eq span:nth-child(1) { animation: eqB 0.35s infinite alternate; }
.talking .eq span:nth-child(2) { animation: eqB 0.28s 0.1s infinite alternate; }
.talking .eq span:nth-child(3) { animation: eqB 0.42s 0.05s infinite alternate; }
.talking .eq span:nth-child(4) { animation: eqB 0.3s 0.15s infinite alternate; }
@keyframes eqB { from { height: 3px; } to { height: 13px; } }

.bubble {
  position: relative;
  background: rgba(15, 23, 42, 0.72);
  border: 1px solid rgba(255,255,255,0.14);
  border-left: 3px solid __C1__;
  border-radius: 12px;
  padding: 9px 12px;
  color: #E2E8F0;
  font-size: 0.86rem;
  line-height: 1.45;
  max-height: __BMAX__px;
  overflow-y: auto;
  box-shadow: 0 4px 14px rgba(0,0,0,0.25);
}
.bubble .hl { background: __C1__; color: #0B1020; font-weight: 700; border-radius: 4px; padding: 0 2px; }
.voice-meta { font-size: 0.71rem; color: #94A3B8; display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
.controls { display: flex; align-items: center; flex-wrap: wrap; gap: 7px; margin-top: 2px; }
button {
  cursor: pointer; border-radius: 9px; padding: 6px 12px; font-size: 0.78rem; font-weight: 700;
  border: 1px solid __C1A__; color: #fff; background: linear-gradient(135deg, __C1B__, rgba(15,23,42,0.5));
  transition: transform 0.1s ease, filter 0.15s ease;
}
button:hover { filter: brightness(1.2); transform: translateY(-1px); }
button.stop { background: rgba(239,68,68,0.18); border-color: rgba(239,68,68,0.45); }
.status-pill { font-size: 0.74rem; color: #CBD5E1; margin-left: auto; font-weight: 600; }
__AVATAR_CSS__
</style>
</head>
<body>
<div id="stage" class="stage __MOODCLS__">
  <div class="glow-orb"></div>
  <div class="avatar-box">__SVG__</div>
  <div class="right-col">
    <div class="top-row">
      <span class="hero-name">__EMOJI__ __NAME__</span>
      <span class="badge">__MOODLABEL__</span>
      <span class="eq"><span></span><span></span><span></span><span></span></span>
    </div>
    <div class="bubble" id="bubble">__CAPTION_ESC__</div>
    <div class="controls">
      <button id="playBtn">🔊 Speak in __NAME__'s voice</button>
      <button id="stopBtn" class="stop">⏹ Stop</button>
      <span class="status-pill" id="statusPill">Voice tone: pitch __PITCH__ • speed __RATE__x</span>
    </div>
  </div>
</div>
<script>
  const TEXT = __JS_TEXT__;
  const CAPTION = __JS_CAP__;
  const SID = __JS_SID__;
  const AUTOSPEAK = __JS_AUTO__;
  const RATE_BASE = __JS_RATE__;
  const PITCH = __PITCHJS__;
  const VOICE_HINTS = __HINTSJS__;
  const VOLUME = __VOLJS__;
  const RATE_SHOWN = (__VRATE__);

  const synth = window.parent.speechSynthesis || window.speechSynthesis;
  const Utterance = window.parent.SpeechSynthesisUtterance || window.SpeechSynthesisUtterance;
  const stage = document.getElementById('stage');
  const bubble = document.getElementById('bubble');
  const statusPill = document.getElementById('statusPill');
  let voices = [];
  let talkTimer = null;
  let mouthBeat = 0;

  function loadV() { voices = synth ? synth.getVoices() : []; }
  if (synth) { loadV(); if (typeof synth.addEventListener === 'function') synth.addEventListener('voiceschanged', loadV); else synth.onvoiceschanged = loadV; }

  function pickVoice() {
    if (!voices.length) return null;
    for (const hint of VOICE_HINTS) {
      const found = voices.find(v => (v.name || '').toLowerCase().includes(hint) && (v.lang || '').toLowerCase().startsWith('en'));
      if (found) return found;
    }
    const prefs = [
      v => (v.lang || '').toLowerCase() === 'en-in' && (v.name || '').toLowerCase().includes('google'),
      v => (v.lang || '').toLowerCase() === 'en-in',
      v => (v.name || '').toLowerCase().includes('natural') && (v.lang || '').toLowerCase().startsWith('en'),
      v => (v.lang || '').toLowerCase().startsWith('en')
    ];
    for (const fn of prefs) { const found = voices.find(fn); if (found) return found; }
    return voices[0];
  }

  function splitChunks(t, size) {
    const sentences = t.match(/[^.!?\n]+[.!?]+|[^.!?\n]+$/g) || [t];
    const chunks = []; let cur = '';
    for (const s of sentences) {
      const st = s.trim();
      if (!st) continue;
      if ((cur + ' ' + st).length > size && cur) { chunks.push(cur.trim()); cur = st; }
      else { cur = (cur + ' ' + st).trim(); }
      if (st.length > size) { chunks.push(cur.trim()); cur = ''; }
    }
    if (cur) chunks.push(cur.trim());
    return chunks;
  }

  function escapeHtml(s) {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function showHighlighted(chunk, charIdx) {
    if (charIdx == null || charIdx < 0 || charIdx >= chunk.length) {
      bubble.textContent = chunk;
      return;
    }
    let end = charIdx;
    while (end < chunk.length && /\S/.test(chunk[end])) end++;
    const before = escapeHtml(chunk.slice(0, charIdx));
    const word = escapeHtml(chunk.slice(charIdx, end));
    const after = escapeHtml(chunk.slice(end));
    bubble.innerHTML = before + '<span class="hl">' + word + '</span>' + after;
  }

  function setTalking(on) {
    if (on) stage.classList.add('talking');
    else {
      stage.classList.remove('talking');
      if (talkTimer) { clearInterval(talkTimer); talkTimer = null; }
    }
  }

  function stopSpeech() {
    window.__heroStopToken = (window.__heroStopToken || 0) + 1;
    if (synth) synth.cancel();
    setTalking(false);
    bubble.textContent = CAPTION;
    statusPill.textContent = '⏹ Voice stopped — ready';
  }

  function speakNow() {
    if (!synth) { statusPill.textContent = 'Speech not supported in this browser'; return; }
    synth.cancel();
    setTalking(false);
    if (!TEXT) { statusPill.textContent = 'Nothing to read yet'; return; }
    statusPill.textContent = '🔊 Starting ' + '__NAME__' + ' voice...';
    const myToken = (window.__heroStopToken || 0);
    // Chrome/Edge need a tiny gap after cancel() or they abort newly queued speech
    setTimeout(function() {
      if (myToken !== (window.__heroStopToken || 0)) return;
      const v = pickVoice();
      const chunks = splitChunks(TEXT, 170);
      if (!chunks.length) return;
      let idxCounter = 0;
      chunks.forEach((c, i) => {
        const u = new Utterance(c);
        if (v) { u.voice = v; u.lang = v.lang; } else { u.lang = 'en-IN'; }
        u.pitch = Math.max(0.1, Math.min(2.0, PITCH));
        u.rate = Math.max(0.5, Math.min(3.0, RATE_SHOWN * RATE_BASE));
        u.volume = VOLUME;
        u.onstart = function() {
          idxCounter = i + 1;
          setTalking(true);
          statusPill.textContent = '🔊 __NAME__ speaking (' + (i + 1) + '/' + chunks.length + ')';
          bubble.textContent = c;
          if (talkTimer) clearInterval(talkTimer);
          let beats = 0;
          talkTimer = setInterval(() => {
            if (!stage.classList.contains('talking')) return;
            beats++;
            const approx = Math.min(c.length - 1, Math.floor((beats * 0.16) * 13 * (RATE_SHOWN * RATE_BASE)));
            if (approx > 0) showHighlighted(c, approx);
          }, 160);
        };
        u.onboundary = function(ev) {
          if (ev.charIndex != null) showHighlighted(c, ev.charIndex);
        };
        u.onerror = function(ev) {
          const kind = ev && ev.error ? ev.error : '';
          if (kind === 'interrupted' || kind === 'canceled') return;
          if (i === chunks.length - 1) {
            setTalking(false);
            statusPill.textContent = 'Tap Speak to hear the voice';
            bubble.textContent = CAPTION;
          }
        };
        if (i === chunks.length - 1) {
          u.onend = function() {
            setTalking(false);
            statusPill.textContent = '✅ Finished — click Speak to hear again!';
            bubble.textContent = CAPTION;
          };
        }
        synth.speak(u);
      });
    }, 120);
  }

  document.getElementById('playBtn').onclick = speakNow;
  document.getElementById('stopBtn').onclick = stopSpeech;

  if (!window.parent.__heroSpoken) window.parent.__heroSpoken = {};
  if (AUTOSPEAK && TEXT) {
    const keyId = SID || TEXT.slice(0, 80);
    if (!window.parent.__heroSpoken[keyId]) {
      window.parent.__heroSpoken[keyId] = true;
      setTimeout(speakNow, 300);
    } else {
      statusPill.textContent = '🔊 Voice ready — click Speak to replay';
    }
  }
</script>
</body>
</html>
"""
    bmax = 72 if compact else 96
    html_code = (
        tpl.replace("__BG1__", c["bg1"])
        .replace("__BG2__", c["bg2"])
        .replace("__C1A__", c["c1"] + "66")
        .replace("__C1B__", c["c1"] + "26")
        .replace("__C1__", c["c1"])
        .replace("__GLOW__", c["glow"])
        .replace("__AVW__", "128" if compact else "158")
        .replace("__AVH__", "132" if compact else "164")
        .replace("__BMAX__", str(bmax))
        .replace("__MOODCLS__", mood_class)
        .replace("__SVG__", hero_svg(k))
        .replace("__EMOJI__", _html.escape(h["emoji"]))
        .replace("__NAME__", _html.escape(h["name"]))
        .replace("__MOODLABEL__", _html.escape(h["mood_label"]))
        .replace("__PITCH__", f"{vc['pitch']:.2f}")
        .replace("__RATE__", f"{vc['rate']:.2f}")
        .replace("__PITCHJS__", str(vc["pitch"]))
        .replace("__HINTSJS__", json.dumps(vc["hints"]))
        .replace("__VOLJS__", str(vc["volume"]))
        .replace("__VRATE__", str(vc["rate"]))
        .replace("__CAPTION_ESC__", _html.escape(caption_clean))
        .replace("__JS_TEXT__", json.dumps(speech_clean[:14000]))
        .replace("__JS_CAP__", json.dumps(caption_clean[:600]))
        .replace("__JS_SID__", json.dumps(speech_id))
        .replace("__JS_AUTO__", "true" if auto_speak else "false")
        .replace("__JS_RATE__", str(float(rate)))
        .replace("__AVATAR_CSS__", AVATAR_CSS)
    )
    if height is None:
        height = 232 if compact else 262
    components.html(html_code, height=height, scrolling=False)


def render_voice_preview(hero_key: str | None, rate: float = 1.0, label: str | None = None) -> None:
    """Small one-click voice preview button using the hero's voice profile."""
    h = get_hero(hero_key)
    vc = h["voice"]
    sample = h["sample"]
    tpl = r"""<!DOCTYPE html>
<html>
<body style="margin:0; background:transparent; font-family:'Segoe UI',sans-serif;">
<button id="b" style="width:100%; cursor:pointer; border-radius:10px; padding:8px 12px; font-weight:700; font-size:0.84rem; color:#fff; background:linear-gradient(135deg, __C1__, __C2__); border:1px solid rgba(255,255,255,0.25);">__LABEL__</button>
<script>
  const synth = window.parent.speechSynthesis || window.speechSynthesis;
  const Utterance = window.parent.SpeechSynthesisUtterance || window.SpeechSynthesisUtterance;
  let voices = [];
  function loadV() { voices = synth ? synth.getVoices() : []; }
  if (synth) { loadV(); if (typeof synth.addEventListener === 'function') synth.addEventListener('voiceschanged', loadV); }
  document.getElementById('b').onclick = function() {
    if (!synth) return;
    synth.cancel();
    setTimeout(function() {
      const u = new Utterance(__TEXT__);
      for (const hint of __HINTS__) {
        const f = voices.find(v => (v.name||'').toLowerCase().includes(hint) && (v.lang||'').toLowerCase().startsWith('en'));
        if (f) { u.voice = f; u.lang = f.lang; break; }
      }
      u.pitch = __PITCH__;
      u.rate = __RATE__;
      u.volume = __VOL__;
      synth.speak(u);
    }, 120);
  };
</script>
</body>
</html>
"""
    html_code = (
        tpl.replace("__C1__", h["colors"]["c1"])
        .replace("__C2__", h["colors"]["c2"])
        .replace("__LABEL__", _html.escape(label or f"🎙️ Hear {h['name']}'s voice"))
        .replace("__TEXT__", json.dumps(sample))
        .replace("__HINTS__", json.dumps(vc["hints"]))
        .replace("__PITCH__", str(vc["pitch"]))
        .replace("__RATE__", str(round(vc["rate"] * float(rate), 2)))
        .replace("__VOL__", str(vc["volume"]))
    )
    components.html(html_code, height=44, scrolling=False)
