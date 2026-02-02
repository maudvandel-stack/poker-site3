from flask import Flask, request, render_template_string
from collections import Counter
from math import comb

app = Flask(__name__)

@app.route("/", methods=["GET","POST"])
def index():
    strength = None
    results = None
    r1 = r2 = s1 = s2 = fr1 = fr2 = fr3 = fs1 = fs2 = fs3 = None

    if request.method == "POST":
        r1 = request.form.get("r1")
        s1 = request.form.get("s1")
        r2 = request.form.get("r2")
        s2 = request.form.get("s2")
        fr1 = request.form.get("fr1")
        fs1 = request.form.get("fs1")
        fr2 = request.form.get("fr2")
        fs2 = request.form.get("fs2")
        fr3 = request.form.get("fr3")
        fs3 = request.form.get("fs3")

        if r1 and s1 and r2 and s2:
            hole = [(r1, s1), (r2, s2)]
            strength = get_preflop_strength(*hole)
        else:
            hole = None

        if hole and fr1 and fs1 and fr2 and fs2 and fr3 and fs3:
            flop = [(fr1, fs1), (fr2, fs2), (fr3, fs3)]
            results = analyse_hand(hole, flop)

    return render_template_string(HTML, strength=strength, results=results, ranks=list("AKQJT98765432"),
                                  r1=r1, s1=s1, r2=r2, s2=s2,
                                  fr1=fr1, fs1=fs1, fr2=fr2, fs2=fs2, fr3=fr3, fs3=fs3,
                                  suits_symbols=suits_symbols)


# =========================
# Preflop Hand Rankings (169 combinaties)
# =========================
hand_rank = {
    # Pocket pairs
    "AA":30,"KK":29,"QQ":28,"JJ":27,"TT":26,"99":25,"88":24,"77":23,"66":22,"55":21,"44":20,"33":19,"22":18,
    # Suited hands
    "AKs":29,"AQs":28,"AJs":27,"ATs":26,"A9s":25,"A8s":24,"A7s":23,"A6s":22,"A5s":21,"A4s":20,"A3s":19,"A2s":18,
    "KQs":27,"KJs":26,"KTs":25,"K9s":24,"K8s":23,"K7s":22,"K6s":21,"K5s":20,"K4s":19,"K3s":18,"K2s":17,
    "QJs":25,"QTs":24,"Q9s":23,"Q8s":22,"Q7s":21,"Q6s":20,"Q5s":19,"Q4s":18,"Q3s":17,"Q2s":16,
    "JTs":23,"J9s":22,"J8s":21,"J7s":20,"J6s":19,"J5s":18,"J4s":17,"J3s":16,"J2s":15,
    "T9s":21,"T8s":20,"T7s":19,"T6s":18,"T5s":17,"T4s":16,"T3s":15,"T2s":14,
    "98s":19,"97s":18,"96s":17,"95s":16,"94s":15,"93s":14,"92s":13,
    "87s":17,"86s":16,"85s":15,"84s":14,"83s":13,"82s":12,
    "76s":15,"75s":14,"74s":13,"73s":12,"72s":11,
    "65s":13,"64s":12,"63s":11,"62s":10,
    "54s":11,"53s":10,"52s":9,
    "43s":9,"42s":8,
    "32s":7,
    # Offsuit hands
    "AKo":28,"AQo":27,"AJo":26,"ATo":25,"A9o":24,"A8o":23,"A7o":22,"A6o":21,"A5o":20,"A4o":19,"A3o":18,"A2o":17,
    "KQo":26,"KJo":25,"KTo":24,"K9o":23,"K8o":22,"K7o":21,"K6o":20,"K5o":19,"K4o":18,"K3o":17,"K2o":16,
    "QJo":24,"QTo":23,"Q9o":22,"Q8o":21,"Q7o":20,"Q6o":19,"Q5o":18,"Q4o":17,"Q3o":16,"Q2o":15,
    "JTo":22,"J9o":21,"J8o":20,"J7o":19,"J6o":18,"J5o":17,"J4o":16,"J3o":15,"J2o":14,
    "T9o":20,"T8o":19,"T7o":18,"T6o":17,"T5o":16,"T4o":15,"T3o":14,"T2o":13,
    "98o":18,"97o":17,"96o":16,"95o":15,"94o":14,"93o":13,"92o":12,
    "87o":16,"86o":15,"85o":14,"84o":13,"83o":12,"82o":11,
    "76o":14,"75o":13,"74o":12,"73o":11,"72o":10,
    "65o":12,"64o":11,"63o":10,"62o":9,
    "54o":10,"53o":9,"52o":8,
    "43o":8,"42o":7,
    "32o":6
}

RANKS = "23456789TJQKA"
SUITS = "hdcs"
rank_idx = {r:i for i,r in enumerate(RANKS)}
suits_symbols = {"h":"♥","d":"♦","c":"♣","s":"♠"}

# =========================
# Preflop strength
# =========================
def get_preflop_strength(c1, c2):
    r1,s1 = c1
    r2,s2 = c2
    if r1==r2:
        return hand_rank.get(r1+r2,15)
    high = max(r1,r2,key=lambda x:rank_idx[x])
    low = min(r1,r2,key=lambda x:rank_idx[x])
    suited = "s" if s1==s2 else "o"
    return hand_rank.get(high+low+suited,15)

# =========================
# Helpers
# =========================
def remaining_deck(cards):
    return [(r,s) for r in RANKS for s in SUITS if (r,s) not in cards]

def kans_met_outs(outs):
    if outs<=0:
        return 0.0
    p_no = comb(47-outs,2)/comb(47,2)
    return round((1 - p_no)*100,1)

def kans_met_2outs(outs):
    if outs<=1:
        return 0.0
    return round(comb(outs,2)/comb(47,2)*100,1)

# =========================
# Hand Probabilities
# =========================
from collections import Counter
from math import comb


def pair_probability(hole, flop):
    """
    Bereken de kans op minstens één pair gebaseerd op je eigen hand.
    Alleen kaarten in je hand worden als outs meegeteld.
    Rekent combinatorisch exact voor turn + river.
    """
    cards = hole + flop
    rc = Counter(r for r,_ in cards)
    
    outs = 0
    
    # Kijk alleen naar kaarten in hand
    for r,_ in hole:
        remaining = 4 - rc[r]  # totaal 4 per rank, min aantal in hand + flop
        if remaining > 0:
            outs += remaining
    
    if outs == 0:
        return 0.0
    
    # Minstens 1 kaart nodig uit outs op turn of river
    prob = 1 - comb(47 - outs, 2) / comb(47, 2)
    return round(prob*100, 2)



def two_pair_probability(hole, flop):
    cards = hole + flop
    ranks = [r for r,_ in cards]
    rc = Counter(ranks)

    # Als er al twee paar is
    if sum(1 for v in rc.values() if v>=2) >= 2:
        return 100.0

    # Singles = rangen die 1x voorkomen
    single_ranks = [r for r,v in rc.items() if v==1]

    # Pairs = rangen die 2x voorkomen
    pair_ranks = [r for r,v in rc.items() if v==2]

    # Scenario 1: al één pair
    if len(pair_ranks) == 1:
        # 1 kaart nodig om tweede pair te maken
        g = 3 * len(single_ranks)  # outs = 3 kaarten per single
        if g == 0:
            return 0.0
        p_no = comb(47 - g, 2) / comb(47, 2)
        return round((1 - p_no) * 100, 1)

    # Scenario 2: geen pair
    elif len(pair_ranks) == 0:
        # Twee kaarten nodig om twee pair te maken
        # Alle singles kunnen nieuwe pair vormen → combinaties van 2
        k = 3 * len(single_ranks)  # totaal beschikbare kaarten
        if len(single_ranks) < 2:
            return 0.0
        return round(k / comb(47, 2) * 100, 1)

    # Andere gevallen
    else:
        return 0.0


from collections import Counter
from math import comb

def three_of_a_kind_probability(hole, flop):
    """
    Bereken de kans op Three-of-a-Kind (Trips) gebaseerd op je eigen hand.
    Rekent exact combinatorisch uit voor turn + river.
    """
    cards = hole + flop
    rc = Counter(r for r,_ in cards)
    
    outs = 0
    
    # Voor elke kaart in je hand, kijk hoeveel er nog over zijn in deck
    for r,_ in hole:
        remaining = 4 - rc[r]  # totaal 4 van elke rank, minus aantal al in hand/flop
        if remaining > 0:
            outs += remaining

    if outs < 2:
        # Te weinig kaarten om trips te maken in turn+river
        return 0.0
    
    # Combinatorische kans: 2 kaarten nodig uit 47
    prob = comb(outs, 2) / comb(47, 2)
    return round(prob*100, 2)


from itertools import combinations
from math import comb

def straight_probability(hole, flop):
    """
    Bereken de kans op een straight op turn + river, exact combinatorisch.
    Alleen kaarten in deck worden gebruikt; inside straights en multiple sets correct.
    """
    cards = hole + flop
    ranks_present = set([r for r,_ in cards])
    deck_ranks = "23456789TJQKA"
    SUITS = "hdcs"
    
    total_prob = 0.0
    deck = [(r,s) for r in deck_ranks for s in SUITS if (r,s) not in cards]

    for start in range(10):  # 0 = 2-3-4-5-6 ... 9 = T-J-Q-K-A
        # Wrap-around voor Ace-low straight
        straight_ranks = [deck_ranks[i % 13] for i in range(start, start+5)]
        missing = [r for r in straight_ranks if r not in ranks_present]
        
        if len(missing) == 0:
            return 100.0  # Straight al aanwezig
        elif len(missing) == 1:
            # Eén kaart nodig → klassieke kans
            outs = sum(1 for c in deck if c[0] == missing[0])
            p_no = comb(47 - outs, 2) / comb(47,2)
            total_prob = max(total_prob, 1 - p_no)
        elif len(missing) == 2:
            # Twee kaarten nodig → combinatorisch
            outs1 = sum(1 for c in deck if c[0] == missing[0])
            outs2 = sum(1 for c in deck if c[0] == missing[1])
            total_prob += (comb(outs1,1) * comb(outs2,1)) / comb(47,2)
        else:
            continue  # meer dan 2 missen → kan niet op turn+river

    return round(total_prob*100,2)





from collections import Counter

def flush_probability(hole, flop):
    cards = hole + flop
    suits = [s for _,s in cards]
    sc = Counter(suits)
    
    # Controleer of flush al aanwezig
    for count in sc.values():
        if count >= 5:
            return 100.0
    
    # Bepaal suit met meeste kaarten
    suit, count = sc.most_common(1)[0]
    
    # Kaarten van deze suit nog in deck
    deck = remaining_deck(cards)
    outs = [c for c in deck if c[1] == suit]
    g = len(outs)
    
    # Hoeveel kaarten hebben we nodig om flush te maken?
    cards_needed = 5 - count
    if cards_needed > 2:  # flush onmogelijk met alleen turn+river
        return 0.0
    
    if cards_needed == 1:
        # Minstens één out nodig op turn of river
        p_no = comb(47 - g, 2)/comb(47,2)
        p = 1 - p_no
    elif cards_needed == 2:
        # Exact 2 outs nodig in turn+river
        p = comb(g,2)/comb(47,2)
    
    return round(p*100,3)




def four_of_a_kind_probability(hole, flop):
    cards = hole + flop
    ranks = [r for r,_ in cards]
    rc = Counter(ranks)

    # Al quads aanwezig
    if any(v >= 4 for v in rc.values()):
        return 100.0

    # Trips aanwezig → 1 kaart nodig
    trip_ranks = [r for r,v in rc.items() if v==3]
    if trip_ranks:
        g = 1  # nog 1 kaart over voor quads
        p_no = comb(47-g,2)/comb(47,2)
        return round((1 - p_no)*100,1)

    # Pairs of singles → maximaal 1 kaart nodig
    pair_ranks = [r for r,v in rc.items() if v==2]
    if pair_ranks:
        # outs = 2 kaarten per pair
        g = 2 * len(pair_ranks)
        p_no = comb(47-g,2)/comb(47,2)
        return round((1 - p_no)*100,1)

    # Alleen singles → geen mogelijkheid
    return 0.0

def full_house_probability(hole, flop):
    cards = hole + flop
    rc = Counter(r for r,_ in cards)
    deck = remaining_deck(cards)

    trips = [r for r,v in rc.items() if v>=3]
    pairs = [r for r,v in rc.items() if v==2]
    singles = [r for r,v in rc.items() if v==1]

    # Al full house aanwezig
    if trips and (pairs or any(v>=4 for r,v in rc.items())):
        return 100.0

    # Scenario: trips aanwezig, geen pair
    if trips and not pairs:
        # 1-kaart nodig voor pair
        outs = sum(4-rc[r] for r in singles)
        if outs==0: return 0.0
        p_no = comb(47-outs,2)/comb(47,2)
        return round((1-p_no)*100,3)

    # Scenario: pair aanwezig, geen trips
    if pairs and not trips:
        outs = sum(4-2 for r in pairs)  # elke pair heeft 2 over
        if outs==0: return 0.0
        p_no = comb(47-outs,2)/comb(47,2)
        return round((1-p_no)*100,3)

    # Alleen singles → full house onmogelijk
    if not trips and not pairs:
        return 0.0



def four_of_a_kind_probability(hole, flop):
    rc = Counter(r for r,_ in hole+flop)
    
    # al vier van een soort
    if any(v >= 4 for v in rc.values()):
        return 100.0

    # trips aanwezig
    for r,v in rc.items():
        if v == 3:
            k = 1  # nog 1 kaart nodig
            p_no = comb(47-k,2)/comb(47,2)
            return round((1 - p_no)*100,3)

    # pocket pair
    for r,v in rc.items():
        if v == 2:
            k = 4 - v  # resterende kaarten van deze rang
            # kans dat beide vallen
            p_total = comb(k,2)/comb(47,2)
            return round(p_total*100,3)

    return 0.0


def straight_flush_probability(hole, flop):
    cards = hole + flop
    deck = remaining_deck(cards)

    outs = set()

    for suit in SUITS:
        suited_cards = [(r,s) for r,s in cards if s == suit]
        if len(suited_cards) < 3:
            continue

        idxs = set(rank_idx[r] for r,_ in suited_cards)
        if 12 in idxs:
            idxs.add(-1)

        for start in range(-1, 10):
            straight = {start+i for i in range(5)}
            missing = straight - idxs

            # Straight flush al compleet
            if len(missing) == 0:
                return 100.0

            # Exact 1 kaart nodig → echte out
            if len(missing) == 1:
                r = RANKS[next(iter(missing)) % 13]
                if (r, suit) in deck:
                    outs.add((r, suit))

    g = len(outs)
    if g == 0:
        return 0.0

    p_no = comb(47 - g, 2) / comb(47, 2)
    return round((1 - p_no) * 100, 1)



# =========================
# Analyse hand
# =========================
def analyse_hand(hole,flop):
    results={}
    results["Straight Flush"]=straight_flush_probability(hole,flop)
    results["Vier-van-een-soort"]=four_of_a_kind_probability(hole,flop)
    results["Full House"]=full_house_probability(hole,flop)
    results["Flush"]=flush_probability(hole,flop)
    results["Straight"]=straight_probability(hole,flop)
    results["Drie-van-een-soort"]=three_of_a_kind_probability(hole,flop)
    results["Twee paar"]=two_pair_probability(hole,flop)
    results["Een paar"]=pair_probability(hole,flop)
    return results

# =========================
# HTML Template
# =========================
HTML = r"""
<!doctype html>
<html>
<head>
<title>Poker Tool</title>
<style>
body { background:#0f172a; color:white; font-family:Arial; display:flex; justify-content:center; }
.container { width:650px; background:#020617; padding:25px; border-radius:12px; }
h2 { margin-top:25px; }
.bar { display:flex; margin:10px 0 }
.block { width:16px; height:16px; margin:1px; background:#334155 }
.active { background:#22c55e }
button { padding:8px 14px; background:#16a34a; border:none; color:white; border-radius:6px; cursor:pointer }
button:hover { background:#22c55e }
select { font-size:16px; margin:4px }
</style>
</head>
<body>
<div class="container">

<h2>Preflop</h2>
<form method="post">
{% for n in [1,2] %}
<select name="r{{n}}">
{% for r in ranks %}
<option value="{{r}}" {% if request.form.get('r'+n|string)==r %}selected{% endif %}>{{r}}</option>
{% endfor %}
</select>
<select name="s{{n}}">
{% for s,v in suits_symbols.items() %}
<option value="{{s}}" {% if request.form.get('s'+n|string)==s %}selected{% endif %}>{{v}}</option>
{% endfor %}
</select>
{% endfor %}
<button type="submit">Check</button>

{% if strength %}
<p><strong>Jouw preflop kaarten:</strong> {{r1}}{{suits_symbols[s1]}}, {{r2}}{{suits_symbols[s2]}}</p>
<div class="bar">
{% for i in range(30) %}
<div class="block {% if i < strength %}active{% endif %}"></div>
{% endfor %}
</div>
{% endif %}

<h2>Flop</h2>
{% for n in [1,2,3] %}
<select name="fr{{n}}">
{% for r in ranks %}
<option value="{{r}}" {% if request.form.get('fr'+n|string)==r %}selected{% endif %}>{{r}}</option>
{% endfor %}
</select>
<select name="fs{{n}}">
{% for s,v in suits_symbols.items() %}
<option value="{{s}}" {% if request.form.get('fs'+n|string)==s %}selected{% endif %}>{{v}}</option>
{% endfor %}
</select>
{% endfor %}
<button type="submit">Bereken flop</button>
</form>

{% if results %}
<h2>Flop resultaten</h2>
<p><strong>Jouw kaarten:</strong> {{r1}}{{suits_symbols[s1]}}, {{r2}}{{suits_symbols[s2]}}</p>
<p><strong>Flop kaarten:</strong> {{fr1}}{{suits_symbols[fs1]}}, {{fr2}}{{suits_symbols[fs2]}}, {{fr3}}{{suits_symbols[fs3]}}</p>
{% for h,k in results.items() %}
<p><strong>{{h}}</strong>: {{k}}%</p>
{% endfor %}
{% endif %}

</div>
</body>
</html>
"""


if __name__ == "__main__":
    app.run(debug=True)


