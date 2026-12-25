# -*- coding: utf-8 -*-
"""Demo data so visitors can try the app immediately.

Posters are NOT stored in the repo: `poster_path` is the TMDB path and the
frontend loads https://image.tmdb.org/t/p/<size><poster_path> from TMDB's CDN.
Synopses are original short summaries written for this project.
"""

from models import db, User, Movie, Rating, Review

# (title, genre, year, director, poster_path, synopsis EN, synopsis FR)
MOVIES = [
    ("Inception", "Science-Fiction", 2010, "Christopher Nolan", "/ljsZTbVsrQSqZgWeep2B1QiDKuh.jpg",
     "A specialist in stealing secrets from dreams is offered one last job: planting an idea instead of taking one.",
     "Un spécialiste du vol de secrets dans les rêves accepte une dernière mission : implanter une idée plutôt que d'en voler une."),
    ("The Godfather", "Crime", 1972, "Francis Ford Coppola", "/3bhkrj58Vtu7enYsRolD1fZdja1.jpg",
     "The youngest son of a New York mafia family is slowly drawn into the business he swore to stay away from.",
     "Le fils cadet d'une famille mafieuse new-yorkaise est peu à peu entraîné dans les affaires qu'il voulait fuir."),
    ("Spirited Away", "Animation", 2001, "Hayao Miyazaki", "/jUo8cNmU400WtZiJss45HNXlQ2e.jpg",
     "Lost in a world of spirits, ten-year-old Chihiro works in a bathhouse for the gods to free her parents.",
     "Perdue dans un monde d'esprits, Chihiro, dix ans, travaille dans des bains pour les dieux afin de sauver ses parents."),
    ("The Dark Knight", "Action", 2008, "Christopher Nolan", "/qJ2tW6WMUDux911r6m7haRef0WH.jpg",
     "Batman, a determined district attorney and a police lieutenant face the Joker, who wants to watch Gotham burn.",
     "Batman, un procureur intègre et un lieutenant de police affrontent le Joker, bien décidé à faire sombrer Gotham."),
    ("Pulp Fiction", "Crime", 1994, "Quentin Tarantino", "/vQWk5YBFWF4bZaofAbv0tShwBvQ.jpg",
     "Hitmen, a boxer and a pair of diner robbers cross paths in interlocking stories of Los Angeles crime.",
     "Tueurs à gages, boxeur et braqueurs de diner se croisent dans des histoires entremêlées du crime à Los Angeles."),
    ("Interstellar", "Science-Fiction", 2014, "Christopher Nolan", "/yQvGrMoipbRoddT0ZR8tPoR7NfX.jpg",
     "As Earth fails, a former pilot leaves his children to cross a wormhole in search of a new home for humanity.",
     "Alors que la Terre se meurt, un ancien pilote quitte ses enfants pour traverser un trou de ver en quête d'un nouveau foyer."),
    ("Parasite", "Thriller", 2019, "Bong Joon-ho", "/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg",
     "A poor family cons its way, one job at a time, into the household of a wealthy Seoul family.",
     "Une famille pauvre s'infiltre, emploi après emploi, dans la maison d'une riche famille de Séoul."),
    ("Amélie", "Comedy", 2001, "Jean-Pierre Jeunet", "/nSxDa3M9aMvGVLoItzWTepQ5h5d.jpg",
     "A shy Montmartre waitress secretly arranges small joys for the people around her, while avoiding her own.",
     "Une serveuse timide de Montmartre orchestre en secret le bonheur des autres, en oubliant le sien."),
    ("The Matrix", "Science-Fiction", 1999, "Lana & Lilly Wachowski", "/dXNAPwY7VrqMAo51EKhhCJfaGb5.jpg",
     "A hacker learns that his everyday world is a simulation and joins the rebels fighting the machines behind it.",
     "Un hacker découvre que son quotidien est une simulation et rejoint les rebelles qui combattent les machines."),
    ("Your Name.", "Animation", 2016, "Makoto Shinkai", "/vfJFJPepRKapMd5G2ro7klIRysq.jpg",
     "A Tokyo boy and a country girl start waking up in each other's bodies, and a comet links their fates.",
     "Un lycéen de Tokyo et une jeune fille de la campagne se réveillent dans le corps de l'autre, liés par une comète."),
    ("The Intouchables", "Comedy", 2011, "Olivier Nakache & Éric Toledano", "/1QU7HKgsQbGpzsJbJK4pAVQV9F5.jpg",
     "A wealthy paralysed aristocrat hires a young man from the suburbs as his carer, and a deep friendship begins.",
     "Un riche aristocrate tétraplégique engage un jeune de banlieue comme aide à domicile : naît une amitié profonde."),
    ("Whiplash", "Drama", 2014, "Damien Chazelle", "/7fn624j5lj3xTme2SgiLCeuedmO.jpg",
     "A young jazz drummer is pushed to breaking point by a ruthless conservatory instructor.",
     "Un jeune batteur de jazz est poussé à bout par un professeur de conservatoire impitoyable."),
]

# (movie index, review) — each review refers to its own film
REVIEWS = [
    (0, "Amazing concept and Hans Zimmer's soundtrack is brilliant, I loved it."),
    (0, "A bit confusing with all the dream levels, but great visuals."),
    (1, "A true masterpiece, the best crime movie ever made."),
    (2, "Beautiful and touching, Miyazaki at his best, perfect for all ages."),
    (3, "Heath Ledger's Joker is incredible. Fantastic movie."),
    (4, "Sharp dialogue and unforgettable scenes, I loved the structure."),
    (5, "Too long and slow in the middle, a little boring despite the visuals."),
    (6, "Stunning and smart, the twist is brilliant. Highly recommend."),
    (7, "Charming and poetic, Paris has never looked so lovely."),
    (8, "Still mind-blowing today, the action scenes are great."),
    (9, "Gorgeous animation and a moving story, I cried at the end."),
    (10, "Funny and warm, a wonderful friendship story."),
    (11, "Intense and stressful, the final drum solo is amazing."),
]


def seed_if_empty():
    if Movie.query.first():
        return
    demo = User(username="demo", email="demo@films.local")
    critic = User(username="critic", email="critic@films.local")
    db.session.add_all([demo, critic])
    movies = [Movie(title=t, genre=g, release_year=y, director=d, poster_path=p,
                    description=en, description_fr=fr)
              for t, g, y, d, p, en, fr in MOVIES]
    db.session.add_all(movies)
    db.session.flush()
    for i, m in enumerate(movies):
        db.session.add(Rating(user_id=critic.id, movie_id=m.id, score=float(3 + i % 3)))
    for idx, text in REVIEWS:
        db.session.add(Review(user_id=critic.id, movie_id=movies[idx].id, content=text))
    db.session.commit()
