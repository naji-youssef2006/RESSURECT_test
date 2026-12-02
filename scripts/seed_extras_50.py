"""
Seed film_extras for 35 new films (total ~50 with existing 15).
Covers: sci-fi, horror, animation, western, war, romance, comedy, drama, action, thriller.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv; load_dotenv()
from app.db import supabase_admin

data = [
# ── SCI-FI ───────────────────────────────────────────────────────────────────
{"tmdb_id":603,"remake_status":"exists",
 "cast_suggestions":{"theme_score":88.0,"actors":[
   {"name":"Keanu Reeves","films":[{"title":"The Matrix","year":1999}]},
   {"name":"Laurence Fishburne","films":[{"title":"The Matrix","year":1999}]},
   {"name":"Carrie-Anne Moss","films":[{"title":"The Matrix","year":1999}]},
   {"name":"Hugo Weaving","films":[{"title":"The Matrix","year":1999}]},
   {"name":"Sigourney Weaver","films":[{"title":"Alien","year":1979}]},
 ]},"crew_suggestions":[
   {"name":"Lana & Lilly Wachowski","job":"Director","films":[{"title":"The Matrix","year":1999}]},
   {"name":"Don Davis","job":"Original Music Composer","films":[{"title":"The Matrix","year":1999}]},
 ],"similar_remakes":[
   {"title":"Blade Runner","year":1982,"budget":28000000,"revenue":33786661},
   {"title":"Total Recall","year":1990,"budget":65000000,"revenue":261317921},
 ]},

{"tmdb_id":62,"remake_status":"exists",
 "cast_suggestions":{"theme_score":72.0,"actors":[
   {"name":"Keanu Reeves","films":[{"title":"The Matrix","year":1999}]},
   {"name":"Sam Neill","films":[{"title":"Jurassic Park","year":1993}]},
   {"name":"Sigourney Weaver","films":[{"title":"Alien","year":1979},{"title":"Aliens","year":1986}]},
 ]},"crew_suggestions":[
   {"name":"Christopher Nolan","job":"Director","films":[{"title":"Memento","year":2000}]},
   {"name":"Hans Zimmer","job":"Original Music Composer","films":[{"title":"Interstellar","year":2014}]},
 ],"similar_remakes":[
   {"title":"Interstellar","year":2014,"budget":165000000,"revenue":701842910},
   {"title":"Contact","year":1997,"budget":90000000,"revenue":171119529},
 ]},

{"tmdb_id":348,"remake_status":"exists",
 "cast_suggestions":{"theme_score":60.0,"actors":[
   {"name":"Sigourney Weaver","films":[{"title":"Alien","year":1979},{"title":"Aliens","year":1986}]},
   {"name":"Michael Biehn","films":[{"title":"Aliens","year":1986},{"title":"The Terminator","year":1984}]},
   {"name":"Kurt Russell","films":[{"title":"The Thing","year":1982}]},
 ]},"crew_suggestions":[
   {"name":"Ridley Scott","job":"Director","films":[{"title":"Alien","year":1979},{"title":"Blade Runner","year":1982}]},
   {"name":"Jerry Goldsmith","job":"Original Music Composer","films":[{"title":"Alien","year":1979}],"deceased":True},
 ],"similar_remakes":[
   {"title":"Aliens","year":1986,"budget":18500000,"revenue":183316455},
   {"title":"Predator","year":1987,"budget":15000000,"revenue":98267558},
 ]},

# ── ACTION / THRILLER ────────────────────────────────────────────────────────
{"tmdb_id":807,"remake_status":"none",
 "cast_suggestions":{"theme_score":65.0,"actors":[
   {"name":"Brad Pitt","films":[{"title":"Se7en","year":1995},{"title":"Fight Club","year":1999}]},
   {"name":"Morgan Freeman","films":[{"title":"Se7en","year":1995},{"title":"The Shawshank Redemption","year":1994}]},
   {"name":"Kevin Spacey","films":[{"title":"Se7en","year":1995},{"title":"The Usual Suspects","year":1995}]},
   {"name":"Denzel Washington","films":[{"title":"Man on Fire","year":2004}]},
 ]},"crew_suggestions":[
   {"name":"David Fincher","job":"Director","films":[{"title":"Se7en","year":1995},{"title":"Fight Club","year":1999}]},
   {"name":"Howard Shore","job":"Original Music Composer","films":[{"title":"Se7en","year":1995}]},
 ],"similar_remakes":[
   {"title":"Silence of the Lambs","year":1991,"budget":19000000,"revenue":272742922},
   {"title":"Zodiac","year":2007,"budget":65000000,"revenue":84787646},
 ]},

{"tmdb_id":562,"remake_status":"none",
 "cast_suggestions":{"theme_score":70.0,"actors":[
   {"name":"Bruce Willis","films":[{"title":"Die Hard","year":1988},{"title":"Pulp Fiction","year":1994}]},
   {"name":"Jeremy Renner","films":[{"title":"The Hurt Locker","year":2008}]},
   {"name":"Dwayne Johnson","films":[{"title":"The Scorpion King","year":2002}]},
 ]},"crew_suggestions":[
   {"name":"John McTiernan","job":"Director","films":[{"title":"Die Hard","year":1988},{"title":"Predator","year":1987}]},
   {"name":"Michael Kamen","job":"Original Music Composer","films":[{"title":"Die Hard","year":1988}],"deceased":True},
 ],"similar_remakes":[
   {"title":"Speed","year":1994,"budget":37000000,"revenue":350448145},
   {"title":"Mission: Impossible","year":1996,"budget":80000000,"revenue":457696359},
 ]},

{"tmdb_id":218,"remake_status":"exists",
 "cast_suggestions":{"theme_score":75.0,"actors":[
   {"name":"Arnold Schwarzenegger","films":[{"title":"The Terminator","year":1984},{"title":"Terminator 2","year":1991}]},
   {"name":"Linda Hamilton","films":[{"title":"The Terminator","year":1984},{"title":"Terminator 2","year":1991}]},
   {"name":"Michael Biehn","films":[{"title":"The Terminator","year":1984},{"title":"Aliens","year":1986}]},
 ]},"crew_suggestions":[
   {"name":"James Cameron","job":"Director","films":[{"title":"The Terminator","year":1984},{"title":"Aliens","year":1986}]},
   {"name":"Brad Fiedel","job":"Original Music Composer","films":[{"title":"The Terminator","year":1984},{"title":"Terminator 2","year":1991}]},
 ],"similar_remakes":[
   {"title":"Terminator 2: Judgment Day","year":1991,"budget":102000000,"revenue":519843345},
   {"title":"Total Recall","year":1990,"budget":65000000,"revenue":261317921},
 ]},

# ── DRAMA ────────────────────────────────────────────────────────────────────
{"tmdb_id":13,"remake_status":"none",
 "cast_suggestions":{"theme_score":52.0,"actors":[
   {"name":"Tom Hanks","films":[{"title":"Forrest Gump","year":1994},{"title":"Cast Away","year":2000}]},
   {"name":"Robin Wright","films":[{"title":"Forrest Gump","year":1994}]},
   {"name":"Gary Sinise","films":[{"title":"Forrest Gump","year":1994},{"title":"Apollo 13","year":1995}]},
 ]},"crew_suggestions":[
   {"name":"Robert Zemeckis","job":"Director","films":[{"title":"Forrest Gump","year":1994},{"title":"Cast Away","year":2000}]},
   {"name":"Alan Silvestri","job":"Original Music Composer","films":[{"title":"Forrest Gump","year":1994},{"title":"Back to the Future","year":1985}]},
 ],"similar_remakes":[
   {"title":"The Green Mile","year":1999,"budget":60000000,"revenue":286801374},
   {"title":"Cast Away","year":2000,"budget":90000000,"revenue":429632142},
 ]},

{"tmdb_id":510,"remake_status":"none",
 "cast_suggestions":{"theme_score":38.0,"actors":[
   {"name":"Jack Nicholson","films":[{"title":"One Flew Over the Cuckoo's Nest","year":1975},{"title":"The Shining","year":1980}]},
   {"name":"Brad Pitt","films":[{"title":"12 Monkeys","year":1995}]},
   {"name":"Edward Norton","films":[{"title":"Fight Club","year":1999},{"title":"American History X","year":1998}]},
 ]},"crew_suggestions":[
   {"name":"Miloš Forman","job":"Director","films":[{"title":"One Flew Over the Cuckoo's Nest","year":1975},{"title":"Amadeus","year":1984}],"deceased":True},
   {"name":"Jack Nitzsche","job":"Original Music Composer","films":[{"title":"One Flew Over the Cuckoo's Nest","year":1975}],"deceased":True},
 ],"similar_remakes":[
   {"title":"Girl Interrupted","year":1999,"budget":35000000,"revenue":55270045},
 ]},

{"tmdb_id":389,"remake_status":"none",
 "cast_suggestions":{"theme_score":22.0,"actors":[
   {"name":"Henry Fonda","films":[{"title":"12 Angry Men","year":1957}],"deceased":True},
   {"name":"Ed Harris","films":[{"title":"The Truman Show","year":1998}]},
   {"name":"Tom Hanks","films":[{"title":"Philadelphia","year":1993}]},
 ]},"crew_suggestions":[
   {"name":"Sidney Lumet","job":"Director","films":[{"title":"12 Angry Men","year":1957},{"title":"Network","year":1976}],"deceased":True},
 ],"similar_remakes":[
   {"title":"A Few Good Men","year":1992,"budget":33000000,"revenue":243048048},
 ]},

{"tmdb_id":103,"remake_status":"none",
 "cast_suggestions":{"theme_score":42.0,"actors":[
   {"name":"Robert De Niro","films":[{"title":"Taxi Driver","year":1976},{"title":"Goodfellas","year":1990}]},
   {"name":"Joaquin Phoenix","films":[{"title":"Joker","year":2019}]},
   {"name":"Harvey Keitel","films":[{"title":"Taxi Driver","year":1976},{"title":"Mean Streets","year":1973}]},
 ]},"crew_suggestions":[
   {"name":"Martin Scorsese","job":"Director","films":[{"title":"Taxi Driver","year":1976},{"title":"Raging Bull","year":1980}]},
   {"name":"Bernard Herrmann","job":"Original Music Composer","films":[{"title":"Taxi Driver","year":1976}],"deceased":True},
   {"name":"Michael Chapman","job":"Director of Photography","films":[{"title":"Taxi Driver","year":1976}]},
 ],"similar_remakes":[
   {"title":"Joker","year":2019,"budget":55000000,"revenue":1079343903},
   {"title":"Falling Down","year":1993,"budget":25000000,"revenue":40902282},
 ]},

# ── HORROR ───────────────────────────────────────────────────────────────────
{"tmdb_id":694,"remake_status":"none",
 "cast_suggestions":{"theme_score":58.0,"actors":[
   {"name":"Jack Nicholson","films":[{"title":"The Shining","year":1980},{"title":"One Flew Over the Cuckoo's Nest","year":1975}]},
   {"name":"Shelley Duvall","films":[{"title":"The Shining","year":1980}]},
   {"name":"Toni Collette","films":[{"title":"The Sixth Sense","year":1999},{"title":"Hereditary","year":2018}]},
 ]},"crew_suggestions":[
   {"name":"Stanley Kubrick","job":"Director","films":[{"title":"The Shining","year":1980},{"title":"2001: A Space Odyssey","year":1968}],"deceased":True},
   {"name":"Wendy Carlos","job":"Original Music Composer","films":[{"title":"The Shining","year":1980}]},
 ],"similar_remakes":[
   {"title":"The Conjuring","year":2013,"budget":20000000,"revenue":319494638},
   {"title":"Hereditary","year":2018,"budget":10000000,"revenue":44069456},
 ]},

{"tmdb_id":9552,"remake_status":"exists",
 "cast_suggestions":{"theme_score":45.0,"actors":[
   {"name":"Max von Sydow","films":[{"title":"The Exorcist","year":1973}],"deceased":True},
   {"name":"Cate Blanchett","films":[{"title":"The Aviator","year":2004}]},
   {"name":"Tilda Swinton","films":[{"title":"Michael Clayton","year":2007}]},
 ]},"crew_suggestions":[
   {"name":"William Friedkin","job":"Director","films":[{"title":"The Exorcist","year":1973},{"title":"The French Connection","year":1971}],"deceased":True},
   {"name":"Mike Oldfield","job":"Original Music Composer","films":[{"title":"The Exorcist","year":1973}]},
 ],"similar_remakes":[
   {"title":"Rosemary's Baby","year":1968,"budget":2300000,"revenue":33395426},
   {"title":"The Omen","year":1976,"budget":2800000,"revenue":60922980},
 ]},

# ── ANIMATION / FAMILY ───────────────────────────────────────────────────────
{"tmdb_id":8587,"remake_status":"exists",
 "cast_suggestions":{"theme_score":48.0,"actors":[
   {"name":"James Earl Jones","films":[{"title":"The Lion King","year":1994}]},
   {"name":"Jeremy Irons","films":[{"title":"The Lion King","year":1994},{"title":"The Mission","year":1986}]},
   {"name":"Matthew Broderick","films":[{"title":"The Lion King","year":1994},{"title":"Ferris Bueller","year":1986}]},
 ]},"crew_suggestions":[
   {"name":"Roger Allers","job":"Director","films":[{"title":"The Lion King","year":1994}]},
   {"name":"Hans Zimmer","job":"Original Music Composer","films":[{"title":"The Lion King","year":1994}]},
 ],"similar_remakes":[
   {"title":"Tarzan","year":1999,"budget":130000000,"revenue":448191819},
   {"title":"Mulan","year":1998,"budget":90000000,"revenue":304320254},
 ]},

{"tmdb_id":862,"remake_status":"none",
 "cast_suggestions":{"theme_score":55.0,"actors":[
   {"name":"Tom Hanks","films":[{"title":"Toy Story","year":1995}]},
   {"name":"Tim Allen","films":[{"title":"Toy Story","year":1995}]},
   {"name":"Don Rickles","films":[{"title":"Toy Story","year":1995}],"deceased":True},
 ]},"crew_suggestions":[
   {"name":"John Lasseter","job":"Director","films":[{"title":"Toy Story","year":1995},{"title":"Toy Story 2","year":1999}]},
   {"name":"Randy Newman","job":"Original Music Composer","films":[{"title":"Toy Story","year":1995},{"title":"Toy Story 2","year":1999}]},
 ],"similar_remakes":[
   {"title":"Toy Story 2","year":1999,"budget":90000000,"revenue":497366869},
   {"title":"A Bug's Life","year":1998,"budget":120000000,"revenue":363398565},
 ]},

{"tmdb_id":8392,"remake_status":"none",
 "cast_suggestions":{"theme_score":30.0,"actors":[
   {"name":"Cate Blanchett","films":[{"title":"The Aviator","year":2004}]},
   {"name":"Elle Fanning","films":[{"title":"Super 8","year":2011}]},
 ]},"crew_suggestions":[
   {"name":"Hayao Miyazaki","job":"Director","films":[{"title":"My Neighbor Totoro","year":1988},{"title":"Castle in the Sky","year":1986}]},
   {"name":"Joe Hisaishi","job":"Original Music Composer","films":[{"title":"My Neighbor Totoro","year":1988},{"title":"Castle in the Sky","year":1986}]},
 ],"similar_remakes":[
   {"title":"Spirited Away","year":2001,"budget":19000000,"revenue":395802760},
 ]},

# ── ROMANCE / COMEDY ─────────────────────────────────────────────────────────
{"tmdb_id":597,"remake_status":"none",
 "cast_suggestions":{"theme_score":35.0,"actors":[
   {"name":"Leonardo DiCaprio","films":[{"title":"Titanic","year":1997},{"title":"Romeo + Juliet","year":1996}]},
   {"name":"Kate Winslet","films":[{"title":"Titanic","year":1997},{"title":"Sense and Sensibility","year":1995}]},
   {"name":"Billy Zane","films":[{"title":"Titanic","year":1997}]},
 ]},"crew_suggestions":[
   {"name":"James Cameron","job":"Director","films":[{"title":"Titanic","year":1997},{"title":"Aliens","year":1986}]},
   {"name":"James Horner","job":"Original Music Composer","films":[{"title":"Titanic","year":1997},{"title":"Braveheart","year":1995}],"deceased":True},
 ],"similar_remakes":[
   {"title":"The English Patient","year":1996,"budget":27000000,"revenue":78682946},
   {"title":"Pearl Harbor","year":2001,"budget":140000000,"revenue":449220945},
 ]},

{"tmdb_id":637,"remake_status":"none",
 "cast_suggestions":{"theme_score":28.0,"actors":[
   {"name":"Roberto Benigni","films":[{"title":"Life Is Beautiful","year":1997}]},
   {"name":"Nikolaj Coster-Waldau","films":[{"title":"Black Hawk Down","year":2001}]},
 ]},"crew_suggestions":[
   {"name":"Roberto Benigni","job":"Director","films":[{"title":"Life Is Beautiful","year":1997}]},
   {"name":"Nicola Piovani","job":"Original Music Composer","films":[{"title":"Life Is Beautiful","year":1997}]},
 ],"similar_remakes":[
   {"title":"The Pianist","year":2002,"budget":35000000,"revenue":120000000},
   {"title":"Schindler's List","year":1993,"budget":22000000,"revenue":321365567},
 ]},

{"tmdb_id":489,"remake_status":"none",
 "cast_suggestions":{"theme_score":50.0,"actors":[
   {"name":"Matt Damon","films":[{"title":"Good Will Hunting","year":1997},{"title":"Rounders","year":1998}]},
   {"name":"Ben Affleck","films":[{"title":"Good Will Hunting","year":1997}]},
   {"name":"Robin Williams","films":[{"title":"Good Will Hunting","year":1997}],"deceased":True},
   {"name":"Minnie Driver","films":[{"title":"Good Will Hunting","year":1997}]},
 ]},"crew_suggestions":[
   {"name":"Gus Van Sant","job":"Director","films":[{"title":"Good Will Hunting","year":1997}]},
   {"name":"Danny Elfman","job":"Original Music Composer","films":[{"title":"Good Will Hunting","year":1997}]},
 ],"similar_remakes":[
   {"title":"Finding Forrester","year":2000,"budget":35000000,"revenue":52999823},
 ]},

# ── WAR ──────────────────────────────────────────────────────────────────────
{"tmdb_id":857,"remake_status":"none",
 "cast_suggestions":{"theme_score":45.0,"actors":[
   {"name":"Tom Hanks","films":[{"title":"Saving Private Ryan","year":1998},{"title":"Forrest Gump","year":1994}]},
   {"name":"Tom Sizemore","films":[{"title":"Saving Private Ryan","year":1998}]},
   {"name":"Matt Damon","films":[{"title":"Saving Private Ryan","year":1998},{"title":"Good Will Hunting","year":1997}]},
   {"name":"Edward Burns","films":[{"title":"Saving Private Ryan","year":1998}]},
 ]},"crew_suggestions":[
   {"name":"Steven Spielberg","job":"Director","films":[{"title":"Saving Private Ryan","year":1998},{"title":"Schindler's List","year":1993}]},
   {"name":"John Williams","job":"Original Music Composer","films":[{"title":"Saving Private Ryan","year":1998},{"title":"Schindler's List","year":1993}]},
   {"name":"Janusz Kamiński","job":"Director of Photography","films":[{"title":"Saving Private Ryan","year":1998},{"title":"Schindler's List","year":1993}]},
 ],"similar_remakes":[
   {"title":"Black Hawk Down","year":2001,"budget":92000000,"revenue":172989651},
   {"title":"The Thin Red Line","year":1998,"budget":52000000,"revenue":98123623},
 ]},

{"tmdb_id":28,"remake_status":"none",
 "cast_suggestions":{"theme_score":32.0,"actors":[
   {"name":"Martin Sheen","films":[{"title":"Apocalypse Now","year":1979},{"title":"Badlands","year":1973}]},
   {"name":"Robert Duvall","films":[{"title":"Apocalypse Now","year":1979},{"title":"The Godfather","year":1972}]},
   {"name":"Marlon Brando","films":[{"title":"Apocalypse Now","year":1979},{"title":"The Godfather","year":1972}],"deceased":True},
   {"name":"Dennis Hopper","films":[{"title":"Apocalypse Now","year":1979},{"title":"Easy Rider","year":1969}],"deceased":True},
 ]},"crew_suggestions":[
   {"name":"Francis Ford Coppola","job":"Director","films":[{"title":"Apocalypse Now","year":1979},{"title":"The Godfather","year":1972}]},
   {"name":"Carmine Coppola","job":"Original Music Composer","films":[{"title":"Apocalypse Now","year":1979}],"deceased":True},
   {"name":"Vittorio Storaro","job":"Director of Photography","films":[{"title":"Apocalypse Now","year":1979}]},
 ],"similar_remakes":[
   {"title":"Full Metal Jacket","year":1987,"budget":30000000,"revenue":46357676},
   {"title":"Platoon","year":1986,"budget":6000000,"revenue":138530565},
 ]},

# ── WESTERN ──────────────────────────────────────────────────────────────────
{"tmdb_id":429,"remake_status":"none",
 "cast_suggestions":{"theme_score":15.0,"actors":[
   {"name":"Clint Eastwood","films":[{"title":"The Good, the Bad and the Ugly","year":1966},{"title":"Unforgiven","year":1992}]},
   {"name":"Eli Wallach","films":[{"title":"The Good, the Bad and the Ugly","year":1966}],"deceased":True},
   {"name":"Lee Van Cleef","films":[{"title":"The Good, the Bad and the Ugly","year":1966}],"deceased":True},
 ]},"crew_suggestions":[
   {"name":"Sergio Leone","job":"Director","films":[{"title":"The Good, the Bad and the Ugly","year":1966},{"title":"Once Upon a Time in America","year":1984}],"deceased":True},
   {"name":"Ennio Morricone","job":"Original Music Composer","films":[{"title":"The Good, the Bad and the Ugly","year":1966},{"title":"Cinema Paradiso","year":1988}],"deceased":True},
 ],"similar_remakes":[
   {"title":"Unforgiven","year":1992,"budget":14400000,"revenue":159157447},
   {"title":"Tombstone","year":1993,"budget":25000000,"revenue":56505065},
 ]},

# ── ADVENTURE ────────────────────────────────────────────────────────────────
{"tmdb_id":85,"remake_status":"none",
 "cast_suggestions":{"theme_score":55.0,"actors":[
   {"name":"Harrison Ford","films":[{"title":"Raiders of the Lost Ark","year":1981},{"title":"Star Wars","year":1977}]},
   {"name":"Karen Allen","films":[{"title":"Raiders of the Lost Ark","year":1981}]},
   {"name":"Paul Freeman","films":[{"title":"Raiders of the Lost Ark","year":1981}]},
 ]},"crew_suggestions":[
   {"name":"Steven Spielberg","job":"Director","films":[{"title":"Raiders of the Lost Ark","year":1981},{"title":"Indiana Jones and the Temple of Doom","year":1984}]},
   {"name":"John Williams","job":"Original Music Composer","films":[{"title":"Raiders of the Lost Ark","year":1981}]},
   {"name":"Douglas Slocombe","job":"Director of Photography","films":[{"title":"Raiders of the Lost Ark","year":1981}],"deceased":True},
 ],"similar_remakes":[
   {"title":"The Mummy","year":1999,"budget":80000000,"revenue":416385333},
   {"title":"National Treasure","year":2004,"budget":100000000,"revenue":347512318},
 ]},

{"tmdb_id":329,"remake_status":"none",
 "cast_suggestions":{"theme_score":68.0,"actors":[
   {"name":"Sam Neill","films":[{"title":"Jurassic Park","year":1993}]},
   {"name":"Laura Dern","films":[{"title":"Jurassic Park","year":1993}]},
   {"name":"Jeff Goldblum","films":[{"title":"Jurassic Park","year":1993},{"title":"The Lost World","year":1997}]},
   {"name":"Richard Attenborough","films":[{"title":"Jurassic Park","year":1993}],"deceased":True},
 ]},"crew_suggestions":[
   {"name":"Steven Spielberg","job":"Director","films":[{"title":"Jurassic Park","year":1993},{"title":"Schindler's List","year":1993}]},
   {"name":"John Williams","job":"Original Music Composer","films":[{"title":"Jurassic Park","year":1993}]},
 ],"similar_remakes":[
   {"title":"The Lost World: Jurassic Park","year":1997,"budget":73000000,"revenue":618638999},
   {"title":"Jurassic World","year":2015,"budget":150000000,"revenue":1671713208},
 ]},

{"tmdb_id":11,"remake_status":"exists",
 "cast_suggestions":{"theme_score":62.0,"actors":[
   {"name":"Harrison Ford","films":[{"title":"Star Wars","year":1977},{"title":"The Empire Strikes Back","year":1980}]},
   {"name":"Carrie Fisher","films":[{"title":"Star Wars","year":1977},{"title":"The Empire Strikes Back","year":1980}],"deceased":True},
   {"name":"Mark Hamill","films":[{"title":"Star Wars","year":1977},{"title":"The Empire Strikes Back","year":1980}]},
   {"name":"Alec Guinness","films":[{"title":"Star Wars","year":1977}],"deceased":True},
 ]},"crew_suggestions":[
   {"name":"George Lucas","job":"Director","films":[{"title":"Star Wars","year":1977},{"title":"American Graffiti","year":1973}]},
   {"name":"John Williams","job":"Original Music Composer","films":[{"title":"Star Wars","year":1977},{"title":"The Empire Strikes Back","year":1980}]},
   {"name":"Gilbert Taylor","job":"Director of Photography","films":[{"title":"Star Wars","year":1977}],"deceased":True},
 ],"similar_remakes":[
   {"title":"The Empire Strikes Back","year":1980,"budget":18000000,"revenue":547969004},
   {"title":"Return of the Jedi","year":1983,"budget":32500000,"revenue":475106177},
 ]},

# ── COMEDY ───────────────────────────────────────────────────────────────────
{"tmdb_id":105,"remake_status":"exists",
 "cast_suggestions":{"theme_score":40.0,"actors":[
   {"name":"Michael J. Fox","films":[{"title":"Back to the Future","year":1985},{"title":"Back to the Future Part II","year":1989}]},
   {"name":"Christopher Lloyd","films":[{"title":"Back to the Future","year":1985},{"title":"Back to the Future Part III","year":1990}]},
   {"name":"Lea Thompson","films":[{"title":"Back to the Future","year":1985}]},
 ]},"crew_suggestions":[
   {"name":"Robert Zemeckis","job":"Director","films":[{"title":"Back to the Future","year":1985},{"title":"Forrest Gump","year":1994}]},
   {"name":"Alan Silvestri","job":"Original Music Composer","films":[{"title":"Back to the Future","year":1985},{"title":"Forrest Gump","year":1994}]},
 ],"similar_remakes":[
   {"title":"Groundhog Day","year":1993,"budget":14900000,"revenue":70906973},
   {"title":"Bill & Ted's Excellent Adventure","year":1989,"budget":10000000,"revenue":40485231},
 ]},

{"tmdb_id":37165,"remake_status":"none",
 "cast_suggestions":{"theme_score":60.0,"actors":[
   {"name":"Jim Carrey","films":[{"title":"The Truman Show","year":1998},{"title":"The Mask","year":1994}]},
   {"name":"Ed Harris","films":[{"title":"The Truman Show","year":1998},{"title":"Apollo 13","year":1995}]},
   {"name":"Laura Linney","films":[{"title":"The Truman Show","year":1998}]},
 ]},"crew_suggestions":[
   {"name":"Peter Weir","job":"Director","films":[{"title":"The Truman Show","year":1998},{"title":"Dead Poets Society","year":1989}]},
   {"name":"Burkhard Dallwitz","job":"Original Music Composer","films":[{"title":"The Truman Show","year":1998}]},
 ],"similar_remakes":[
   {"title":"Pleasantville","year":1998,"budget":60000000,"revenue":70165628},
   {"title":"Dark City","year":1998,"budget":27000000,"revenue":14399588},
 ]},

# ── MYSTERY / THRILLER ───────────────────────────────────────────────────────
{"tmdb_id":745,"remake_status":"none",
 "cast_suggestions":{"theme_score":62.0,"actors":[
   {"name":"Bruce Willis","films":[{"title":"The Sixth Sense","year":1999},{"title":"Die Hard","year":1988}]},
   {"name":"Haley Joel Osment","films":[{"title":"The Sixth Sense","year":1999}]},
   {"name":"Toni Collette","films":[{"title":"The Sixth Sense","year":1999}]},
 ]},"crew_suggestions":[
   {"name":"M. Night Shyamalan","job":"Director","films":[{"title":"The Sixth Sense","year":1999},{"title":"Unbreakable","year":2000}]},
   {"name":"James Newton Howard","job":"Original Music Composer","films":[{"title":"The Sixth Sense","year":1999}]},
 ],"similar_remakes":[
   {"title":"Unbreakable","year":2000,"budget":75000000,"revenue":248118121},
   {"title":"Signs","year":2002,"budget":72000000,"revenue":408247917},
 ]},

{"tmdb_id":629,"remake_status":"none",
 "cast_suggestions":{"theme_score":58.0,"actors":[
   {"name":"Kevin Spacey","films":[{"title":"The Usual Suspects","year":1995},{"title":"Se7en","year":1995}]},
   {"name":"Gabriel Byrne","films":[{"title":"The Usual Suspects","year":1995}]},
   {"name":"Chazz Palminteri","films":[{"title":"The Usual Suspects","year":1995},{"title":"A Bronx Tale","year":1993}]},
   {"name":"Benicio del Toro","films":[{"title":"The Usual Suspects","year":1995}]},
 ]},"crew_suggestions":[
   {"name":"Bryan Singer","job":"Director","films":[{"title":"The Usual Suspects","year":1995}]},
   {"name":"John Ottman","job":"Original Music Composer","films":[{"title":"The Usual Suspects","year":1995}]},
 ],"similar_remakes":[
   {"title":"Memento","year":2000,"budget":9000000,"revenue":39723096},
   {"title":"Se7en","year":1995,"budget":33000000,"revenue":327311859},
 ]},

# ── CRIME ────────────────────────────────────────────────────────────────────
{"tmdb_id":274,"remake_status":"none",
 "cast_suggestions":{"theme_score":65.0,"actors":[
   {"name":"Jodie Foster","films":[{"title":"The Silence of the Lambs","year":1991}]},
   {"name":"Anthony Hopkins","films":[{"title":"The Silence of the Lambs","year":1991},{"title":"The Remains of the Day","year":1993}]},
   {"name":"Scott Glenn","films":[{"title":"The Silence of the Lambs","year":1991}]},
   {"name":"Ted Levine","films":[{"title":"The Silence of the Lambs","year":1991}]},
 ]},"crew_suggestions":[
   {"name":"Jonathan Demme","job":"Director","films":[{"title":"The Silence of the Lambs","year":1991},{"title":"Philadelphia","year":1993}],"deceased":True},
   {"name":"Howard Shore","job":"Original Music Composer","films":[{"title":"The Silence of the Lambs","year":1991}]},
 ],"similar_remakes":[
   {"title":"Hannibal","year":2001,"budget":87000000,"revenue":351692268},
   {"title":"Manhunter","year":1986,"budget":15000000,"revenue":8620929},
 ]},

{"tmdb_id":101,"remake_status":"none",
 "cast_suggestions":{"theme_score":55.0,"actors":[
   {"name":"Jean Reno","films":[{"title":"Léon: The Professional","year":1994}]},
   {"name":"Natalie Portman","films":[{"title":"Léon: The Professional","year":1994}]},
   {"name":"Gary Oldman","films":[{"title":"Léon: The Professional","year":1994},{"title":"Dracula","year":1992}]},
 ]},"crew_suggestions":[
   {"name":"Luc Besson","job":"Director","films":[{"title":"Léon: The Professional","year":1994},{"title":"La Femme Nikita","year":1990}]},
   {"name":"Eric Serra","job":"Original Music Composer","films":[{"title":"Léon: The Professional","year":1994},{"title":"La Femme Nikita","year":1990}]},
 ],"similar_remakes":[
   {"title":"La Femme Nikita","year":1990,"budget":10000000,"revenue":5000000},
   {"title":"Grosse Pointe Blank","year":1997,"budget":15000000,"revenue":28083357},
 ]},

{"tmdb_id":500,"remake_status":"none",
 "cast_suggestions":{"theme_score":62.0,"actors":[
   {"name":"Harvey Keitel","films":[{"title":"Reservoir Dogs","year":1992},{"title":"Pulp Fiction","year":1994}]},
   {"name":"Tim Roth","films":[{"title":"Reservoir Dogs","year":1992},{"title":"Pulp Fiction","year":1994}]},
   {"name":"Steve Buscemi","films":[{"title":"Reservoir Dogs","year":1992},{"title":"Fargo","year":1996}]},
   {"name":"Michael Madsen","films":[{"title":"Reservoir Dogs","year":1992}]},
 ]},"crew_suggestions":[
   {"name":"Quentin Tarantino","job":"Director","films":[{"title":"Reservoir Dogs","year":1992},{"title":"Pulp Fiction","year":1994}]},
   {"name":"Andrzej Sekula","job":"Director of Photography","films":[{"title":"Reservoir Dogs","year":1992},{"title":"Pulp Fiction","year":1994}]},
 ],"similar_remakes":[
   {"title":"Pulp Fiction","year":1994,"budget":8000000,"revenue":213928762},
   {"title":"The Usual Suspects","year":1995,"budget":6000000,"revenue":23341568},
 ]},

{"tmdb_id":275,"remake_status":"none",
 "cast_suggestions":{"theme_score":60.0,"actors":[
   {"name":"Frances McDormand","films":[{"title":"Fargo","year":1996},{"title":"Blood Simple","year":1984}]},
   {"name":"William H. Macy","films":[{"title":"Fargo","year":1996}]},
   {"name":"Steve Buscemi","films":[{"title":"Fargo","year":1996},{"title":"Reservoir Dogs","year":1992}]},
 ]},"crew_suggestions":[
   {"name":"Coen Brothers","job":"Director","films":[{"title":"Fargo","year":1996},{"title":"No Country for Old Men","year":2007}]},
   {"name":"Carter Burwell","job":"Original Music Composer","films":[{"title":"Fargo","year":1996},{"title":"Blood Simple","year":1984}]},
   {"name":"Roger Deakins","job":"Director of Photography","films":[{"title":"Fargo","year":1996},{"title":"No Country for Old Men","year":2007}]},
 ],"similar_remakes":[
   {"title":"Blood Simple","year":1984,"budget":1500000,"revenue":2000000},
   {"title":"No Country for Old Men","year":2007,"budget":25000000,"revenue":171627166},
 ]},
]

# Deduplicate
seen = {}
for row in data:
    seen[row["tmdb_id"]] = row

for row in seen.values():
    try:
        supabase_admin.table("film_extras").upsert(row, on_conflict="tmdb_id").execute()
        print(f"OK {row['tmdb_id']}")
    except Exception as e:
        print(f"SKIP {row['tmdb_id']}: {e}")

print(f"\nDone. {len(seen)} films processed.")
