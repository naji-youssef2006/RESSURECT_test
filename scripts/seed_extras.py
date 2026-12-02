"""
Seed film_extras for 15 diverse films.
Run: python scripts/seed_extras.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin

data = [
# ── VERY OLD / CLASSIC (pre-1960) ─────────────────────────────────────────
{
"tmdb_id":240,"remake_status":"exists",  # Godfather Part II
"cast_suggestions":{"theme_score":35.0,"actors":[
  {"name":"Al Pacino","films":[{"title":"Scarface","year":1983},{"title":"Heat","year":1995}]},
  {"name":"Robert De Niro","films":[{"title":"Goodfellas","year":1990},{"title":"Heat","year":1995}]},
  {"name":"Javier Bardem","films":[{"title":"No Country for Old Men","year":2007}]},
  {"name":"Oscar Isaac","films":[{"title":"Inside Llewyn Davis","year":2013}]},
]},
"crew_suggestions":[
  {"name":"Francis Ford Coppola","job":"Director","films":[{"title":"The Godfather","year":1972}]},
  {"name":"Thelma Schoonmaker","job":"Editor","films":[{"title":"Goodfellas","year":1990}]},
],"similar_remakes":[
  {"title":"The Godfather","year":1972,"budget":6000000,"revenue":245066411},
  {"title":"Casino","year":1995,"budget":52000000,"revenue":116112375},
]},

{
"tmdb_id":289,"remake_status":"exists",  # Casablanca 1942
"cast_suggestions":{"theme_score":12.0,"actors":[
  {"name":"Cate Blanchett","films":[{"title":"The Aviator","year":2004}]},
  {"name":"Tom Hanks","films":[{"title":"Forrest Gump","year":1994}]},
  {"name":"Daniel Day-Lewis","films":[{"title":"There Will Be Blood","year":2007}]},
]},
"crew_suggestions":[
  {"name":"Steven Spielberg","job":"Director","films":[{"title":"Schindler's List","year":1993}]},
  {"name":"John Williams","job":"Original Music Composer","films":[{"title":"Schindler's List","year":1993}]},
],"similar_remakes":[
  {"title":"The English Patient","year":1996,"budget":27000000,"revenue":78682946},
]},

{
"tmdb_id":197,"remake_status":"none",  # Braveheart
"cast_suggestions":{"theme_score":28.0,"actors":[
  {"name":"Russell Crowe","films":[{"title":"Gladiator","year":2000}]},
  {"name":"Liam Neeson","films":[{"title":"Rob Roy","year":1995}]},
  {"name":"Christian Bale","films":[{"title":"The Dark Knight","year":2008}]},
]},
"crew_suggestions":[
  {"name":"Ridley Scott","job":"Director","films":[{"title":"Gladiator","year":2000},{"title":"Kingdom of Heaven","year":2005}]},
  {"name":"Hans Zimmer","job":"Original Music Composer","films":[{"title":"Gladiator","year":2000}]},
],"similar_remakes":[
  {"title":"Gladiator","year":2000,"budget":103000000,"revenue":457640427},
  {"title":"Kingdom of Heaven","year":2005,"budget":130000000,"revenue":211652865},
]},

# ── HIGH QUALITY + MODERN THEMES ────────────────────────────────────────────
{
"tmdb_id":550,"remake_status":"none",  # Fight Club (1999) — dark modern themes
"cast_suggestions":{"theme_score":78.0,"actors":[
  {"name":"Brad Pitt","films":[{"title":"Se7en","year":1995},{"title":"12 Monkeys","year":1995}]},
  {"name":"Edward Norton","films":[{"title":"American History X","year":1998}]},
  {"name":"Helena Bonham Carter","films":[{"title":"The Wings of the Dove","year":1997}]},
  {"name":"Joaquin Phoenix","films":[{"title":"To Die For","year":1995}]},
]},
"crew_suggestions":[
  {"name":"David Fincher","job":"Director","films":[{"title":"Se7en","year":1995},{"title":"The Game","year":1997}]},
  {"name":"Trent Reznor","job":"Original Music Composer","films":[{"title":"The Social Network","year":2010}]},
  {"name":"Jeff Cronenweth","job":"Director of Photography","films":[{"title":"Fight Club","year":1999}]},
],"similar_remakes":[
  {"title":"American Psycho","year":2000,"budget":7000000,"revenue":34266564},
  {"title":"Se7en","year":1995,"budget":33000000,"revenue":327311859},
]},

{
"tmdb_id":539,"remake_status":"exists",  # Psycho — horror classic
"cast_suggestions":{"theme_score":55.0,"actors":[
  {"name":"Anthony Hopkins","films":[{"title":"The Silence of the Lambs","year":1991}]},
  {"name":"Cillian Murphy","films":[{"title":"28 Days Later","year":2002}]},
  {"name":"Toni Collette","films":[{"title":"The Sixth Sense","year":1999}]},
]},
"crew_suggestions":[
  {"name":"Jonathan Demme","job":"Director","films":[{"title":"The Silence of the Lambs","year":1991}]},
  {"name":"Bernard Herrmann","job":"Original Music Composer","films":[{"title":"Psycho","year":1960}],"deceased":True},
],"similar_remakes":[
  {"title":"The Silence of the Lambs","year":1991,"budget":19000000,"revenue":272742922},
  {"title":"Misery","year":1990,"budget":20000000,"revenue":61280990},
]},

# ── LOW QUALITY / CULT / MIXED RECEPTION ────────────────────────────────────
{
"tmdb_id":207,"remake_status":"none",  # No Country for Old Men
"cast_suggestions":{"theme_score":62.0,"actors":[
  {"name":"Javier Bardem","films":[{"title":"No Country for Old Men","year":2007}]},
  {"name":"Josh Brolin","films":[{"title":"No Country for Old Men","year":2007}]},
  {"name":"Mahershala Ali","films":[{"title":"Moonlight","year":2016}]},
]},
"crew_suggestions":[
  {"name":"Coen Brothers","job":"Director","films":[{"title":"Fargo","year":1996},{"title":"The Big Lebowski","year":1998}]},
  {"name":"Carter Burwell","job":"Original Music Composer","films":[{"title":"Fargo","year":1996}]},
],"similar_remakes":[
  {"title":"Fargo","year":1996,"budget":7000000,"revenue":60596662},
  {"title":"Blood Simple","year":1984,"budget":1500000,"revenue":2000000},
]},

{
"tmdb_id":599,"remake_status":"none",  # Notorious (1946) — very old
"cast_suggestions":{"theme_score":10.0,"actors":[
  {"name":"Cate Blanchett","films":[{"title":"The Aviator","year":2004}]},
  {"name":"George Clooney","films":[{"title":"Out of Sight","year":1998}]},
  {"name":"Penélope Cruz","films":[{"title":"Volver","year":2006}]},
]},
"crew_suggestions":[
  {"name":"Steven Spielberg","job":"Director","films":[{"title":"Catch Me If You Can","year":2002}]},
  {"name":"Ennio Morricone","job":"Original Music Composer","films":[{"title":"The Untouchables","year":1987}],"deceased":True},
],"similar_remakes":[
  {"title":"Vertigo","year":1958,"budget":2479000,"revenue":7900000},
]},

# ── ANIMATION / FAMILY ───────────────────────────────────────────────────────
{
"tmdb_id":10515,"remake_status":"none",  # Castle in the Sky (1986)
"cast_suggestions":{"theme_score":45.0,"actors":[
  {"name":"Tom Hanks","films":[{"title":"Forrest Gump","year":1994}]},
  {"name":"Cate Blanchett","films":[{"title":"The Aviator","year":2004}]},
]},
"crew_suggestions":[
  {"name":"Hayao Miyazaki","job":"Director","films":[{"title":"My Neighbor Totoro","year":1988},{"title":"Spirited Away","year":2001}]},
  {"name":"Joe Hisaishi","job":"Original Music Composer","films":[{"title":"My Neighbor Totoro","year":1988}]},
],"similar_remakes":[
  {"title":"Spirited Away","year":2001,"budget":19000000,"revenue":395802760},
]},

# ── SCIENCE FICTION ──────────────────────────────────────────────────────────
{
"tmdb_id":601,"remake_status":"exists",  # 2001: A Space Odyssey
"cast_suggestions":{"theme_score":72.0,"actors":[
  {"name":"Keanu Reeves","films":[{"title":"Johnny Mnemonic","year":1995}]},
  {"name":"Laurence Fishburne","films":[{"title":"What's Love Got to Do with It","year":1993}]},
  {"name":"Sigourney Weaver","films":[{"title":"Alien","year":1979},{"title":"Aliens","year":1986}]},
]},
"crew_suggestions":[
  {"name":"Christopher Nolan","job":"Director","films":[{"title":"Memento","year":2000},{"title":"Insomnia","year":2002}]},
  {"name":"Hans Zimmer","job":"Original Music Composer","films":[{"title":"Interstellar","year":2014}]},
],"similar_remakes":[
  {"title":"Interstellar","year":2014,"budget":165000000,"revenue":701842910},
  {"title":"Arrival","year":2016,"budget":47000000,"revenue":203388186},
]},

# ── VERY BAD MODERN THEME SCORE ──────────────────────────────────────────────
{
"tmdb_id":213,"remake_status":"none",  # North by Northwest (1959)
"cast_suggestions":{"theme_score":8.0,"actors":[
  {"name":"George Clooney","films":[{"title":"Out of Sight","year":1998},{"title":"O Brother Where Art Thou","year":2000}]},
  {"name":"Matt Damon","films":[{"title":"The Talented Mr. Ripley","year":1999}]},
  {"name":"Cate Blanchett","films":[{"title":"The Aviator","year":2004}]},
]},
"crew_suggestions":[
  {"name":"Steven Spielberg","job":"Director","films":[{"title":"Catch Me If You Can","year":2002}]},
  {"name":"John Powell","job":"Original Music Composer","films":[{"title":"The Bourne Identity","year":2002}]},
],"similar_remakes":[
  {"title":"The Fugitive","year":1993,"budget":44000000,"revenue":183875760},
  {"title":"Catch Me If You Can","year":2002,"budget":52000000,"revenue":352114312},
]},

# ── DRAMA / MEDIUM EVERYTHING ───────────────────────────────────────────────
{
"tmdb_id":78,"remake_status":"exists",  # Blade Runner (1982) — sci-fi, medium quality
"cast_suggestions":{"theme_score":68.0,"actors":[
  {"name":"Harrison Ford","films":[{"title":"Blade Runner","year":1982},{"title":"The Fugitive","year":1993}]},
  {"name":"Sigourney Weaver","films":[{"title":"Alien","year":1979},{"title":"Aliens","year":1986}]},
  {"name":"Keanu Reeves","films":[{"title":"Johnny Mnemonic","year":1995}]},
  {"name":"Jude Law","films":[{"title":"A.I. Artificial Intelligence","year":2001}]},
]},
"crew_suggestions":[
  {"name":"Ridley Scott","job":"Director","films":[{"title":"Blade Runner","year":1982},{"title":"Alien","year":1979}]},
  {"name":"Vangelis","job":"Original Music Composer","films":[{"title":"Blade Runner","year":1982}],"deceased":True},
  {"name":"Jordan Cronenweth","job":"Director of Photography","films":[{"title":"Blade Runner","year":1982}],"deceased":True},
],"similar_remakes":[
  {"title":"Total Recall","year":1990,"budget":65000000,"revenue":261317921},
  {"title":"The Terminator","year":1984,"budget":6400000,"revenue":78371200},
]},

{
"tmdb_id":769,"remake_status":"none",  # Goodfellas — already in original 5, skip dupe
"cast_suggestions":{"theme_score":48.0,"actors":[
  {"name":"Robert De Niro","films":[{"title":"Goodfellas","year":1990},{"title":"Casino","year":1995}]},
  {"name":"Joe Pesci","films":[{"title":"Goodfellas","year":1990},{"title":"Casino","year":1995}]},
  {"name":"Ray Liotta","films":[{"title":"Goodfellas","year":1990}],"deceased":True},
  {"name":"Chazz Palminteri","films":[{"title":"A Bronx Tale","year":1993}]},
  {"name":"Johnny Depp","films":[{"title":"Donnie Brasco","year":1997}]},
  {"name":"Val Kilmer","films":[{"title":"Heat","year":1995}],"deceased":True},
  {"name":"Andy García","films":[{"title":"The Godfather Part III","year":1990}]},
  {"name":"Harvey Keitel","films":[{"title":"Mean Streets","year":1973}]},
]},
"crew_suggestions":[
  {"name":"Martin Scorsese","job":"Director","films":[{"title":"Goodfellas","year":1990},{"title":"Casino","year":1995}]},
  {"name":"Thelma Schoonmaker","job":"Editor","films":[{"title":"Goodfellas","year":1990}]},
  {"name":"Michael Ballhaus","job":"Director of Photography","films":[{"title":"Goodfellas","year":1990}],"deceased":True},
],"similar_remakes":[
  {"title":"Casino","year":1995,"budget":52000000,"revenue":116112375},
  {"title":"The Departed","year":2006,"budget":90000000,"revenue":289847245},
]},

# ── THRILLER / HIGH REVENUE ──────────────────────────────────────────────────
{
"tmdb_id":106,"remake_status":"none",  # Terminator
"cast_suggestions":{"theme_score":80.0,"actors":[
  {"name":"Keanu Reeves","films":[{"title":"Johnny Mnemonic","year":1995}]},
  {"name":"Sigourney Weaver","films":[{"title":"Aliens","year":1986}]},
  {"name":"Kurt Russell","films":[{"title":"Escape from New York","year":1981},{"title":"The Thing","year":1982}]},
]},
"crew_suggestions":[
  {"name":"Ridley Scott","job":"Director","films":[{"title":"Alien","year":1979},{"title":"Blade Runner","year":1982}]},
  {"name":"Brad Fiedel","job":"Original Music Composer","films":[{"title":"The Terminator","year":1984}]},
],"similar_remakes":[
  {"title":"Aliens","year":1986,"budget":18500000,"revenue":183316455},
  {"title":"Predator","year":1987,"budget":15000000,"revenue":98267558},
]},

# ── VERY OLD + HIGH QUALITY ──────────────────────────────────────────────────
{
"tmdb_id":238,"remake_status":"none",  # The Godfather (already seeded, keep)
"cast_suggestions":{"theme_score":38.0,"actors":[
  {"name":"Al Pacino","films":[{"title":"The Godfather Part II","year":1974},{"title":"Scarface","year":1983},{"title":"Heat","year":1995}]},
  {"name":"Robert De Niro","films":[{"title":"The Godfather Part II","year":1974},{"title":"Goodfellas","year":1990}]},
  {"name":"Javier Bardem","films":[{"title":"No Country for Old Men","year":2007}]},
  {"name":"Oscar Isaac","films":[{"title":"Inside Llewyn Davis","year":2013}]},
  {"name":"Mahershala Ali","films":[{"title":"Moonlight","year":2016}]},
  {"name":"Tom Hardy","films":[{"title":"Black Hawk Down","year":2001}]},
  {"name":"Viggo Mortensen","films":[{"title":"A History of Violence","year":2005}]},
  {"name":"Michael Fassbender","films":[{"title":"Inglourious Basterds","year":2009}]},
]},
"crew_suggestions":[
  {"name":"Francis Ford Coppola","job":"Director","films":[{"title":"The Godfather Part II","year":1974},{"title":"Apocalypse Now","year":1979}]},
  {"name":"Nino Rota","job":"Original Music Composer","films":[{"title":"The Godfather","year":1972}],"deceased":True},
  {"name":"Gordon Willis","job":"Director of Photography","films":[{"title":"The Godfather","year":1972}],"deceased":True},
  {"name":"Thelma Schoonmaker","job":"Editor","films":[{"title":"Goodfellas","year":1990}]},
],"similar_remakes":[
  {"title":"Goodfellas","year":1990,"budget":25000000,"revenue":46836394},
  {"title":"Scarface","year":1983,"budget":35000000,"revenue":65884703},
  {"title":"Casino","year":1995,"budget":52000000,"revenue":116112375},
]},

# ── ROMANCE / LOW BUDGET ─────────────────────────────────────────────────────
{
"tmdb_id":11216,"remake_status":"none",  # Cinema Paradiso (1988)
"cast_suggestions":{"theme_score":18.0,"actors":[
  {"name":"Roberto Benigni","films":[{"title":"Life is Beautiful","year":1997}]},
  {"name":"Daniel Auteuil","films":[{"title":"Jean de Florette","year":1986}]},
  {"name":"Isabelle Huppert","films":[{"title":"The Piano Teacher","year":2001}]},
]},
"crew_suggestions":[
  {"name":"Giuseppe Tornatore","job":"Director","films":[{"title":"Cinema Paradiso","year":1988}]},
  {"name":"Ennio Morricone","job":"Original Music Composer","films":[{"title":"Cinema Paradiso","year":1988},{"title":"The Mission","year":1986}],"deceased":True},
],"similar_remakes":[
  {"title":"Life is Beautiful","year":1997,"budget":20000000,"revenue":229163264},
]},
]

# Remove duplicate tmdb_ids (keep last occurrence)
seen = {}
for row in data:
    seen[row["tmdb_id"]] = row
unique_data = list(seen.values())

for row in unique_data:
    supabase_admin.table("film_extras").upsert(row, on_conflict="tmdb_id").execute()
    print(f"Saved {row['tmdb_id']}")
print(f"Done. {len(unique_data)} films seeded.")
