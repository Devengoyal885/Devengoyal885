PEOPLE = [
    ("Rishabh Verma", "RV", True),
    ("Divya Verma", "DV", True),
    ("Sushant Kumar", "SK", True),
    ("Utkrisht Utpal", "UU", True),
    ("Aditya Singh", "AS", False),
    ("Gurleen Kaur Bedi", "GB", True),
    ("Ridhi Bansal", "RB", True),
    ("Aryan Yadav", "AY", True),
    ("Bani Kaur", "BK", True),
    ("V. Naveen", "VN", True),
    ("Akash Singh", "AS", True),
    ("Dr. Vijay Mohan Shrimal", "VS", True),
    ("Ujjwal Upadhyay", "UU", True),
    ("Rashika Poonia", "RP", True),
    ("Naina Kumari", "NK", True),
    ("Sricharan Samala", "SS", True),
    ("Deepti Sharma", "DS", True),
    ("Dr. Deepika", "DD", True),
]

COLORS = ["#22d3ee", "#818cf8", "#f472b6", "#fbbf24"]

TEMPLATE = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
  <defs>
    <linearGradient id="g{i}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
  </defs>
  <rect width="100" height="100" fill="#0b1120"/>
  <circle cx="50" cy="50" r="38" fill="url(#g{i})">
    <animate attributeName="r" values="38;41;38" dur="3s" repeatCount="indefinite"/>
  </circle>
  <circle cx="50" cy="50" r="44" fill="none" stroke="{c1}" stroke-width="1.5" stroke-dasharray="6 8">
    <animateTransform attributeName="transform" type="rotate" from="0 50 50" to="360 50 50" dur="8s" repeatCount="indefinite"/>
  </circle>
  <text x="50" y="56" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="16" font-weight="bold" fill="#0b1120">{initials}</text>
  {badge}
</svg>'''

BADGE = '''<g transform="translate(76,76)">
    <circle cx="0" cy="0" r="9" fill="#3b82f6"/>
    <text x="0" y="4" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="11" fill="#ffffff">↗</text>
  </g>'''

for i, (name, initials, linked) in enumerate(PEOPLE, 1):
    c1 = COLORS[(i - 1) % 4]
    c2 = COLORS[i % 4]
    svg = TEMPLATE.format(i=i, c1=c1, c2=c2, initials=initials,
                          badge=BADGE if linked else "")
    with open(f"assets/people/{i:02d}.svg", "w") as f:
        f.write(svg)
