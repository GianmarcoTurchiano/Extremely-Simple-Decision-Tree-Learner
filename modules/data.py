spiderman = {
    'name': 'Spiderman',
    'occupation': 'superhero',
    'gender': 'male',
    'species': 'human',
    'skill': 'super strength',
    'residency': 'New York'
}

batman = {
    'name': 'Batman',
    'occupation': 'superhero',
    'gender': 'male',
    'species': 'human',
    'residency': 'Gotham',
    'status': 'rich'
}

superman = {
    'name': 'Superman',
    'occupation': 'superhero',
    'gender': 'male',
    'species': 'alien',
    'skill': 'super speed',
    'residency': 'Metropolis'
}

ironman = {
    'name': 'Ironman',
    'occupation': 'superhero',
    'gender': 'male',
    'species': 'human',
    'equip': 'armor',
    'status': 'rich'
}

flash = {
    'name': 'Flash',
    'occupation': 'superhero',
    'gender': 'male',
    'species': 'human',
    'skill': 'super speed'
}

sonic = {
    'name': 'Sonic the Hedgehog',
    'gender': 'male',
    'species': 'hedgehog',
    'skill': 'super speed'
}

wonder_woman = {
    'name': 'Wonder Woman',
    'occupation': 'superhero',
    'gender': 'female',
    'species': 'amazonian',
    'skill': 'super strength'
}

captain_america = {
    'name': 'Captain America',
    'occupation': 'superhero',
    'gender': 'male',
    'species': 'human',
    'skill': 'super strength',
    'equip': 'shield'
}

thor = {
    'name': 'Thor',
    'occupation': 'superhero',
    'gender': 'male',
    'equip': 'hammer',
    'residency': 'Asgard'
}

hulk = {
    'name': 'Hulk',
    'occupation': 'superhero',
    'gender': 'male',
    'species': 'monster',
    'skill': 'super strength'
}

harry_potter = {
    'name': 'Harry Potter',
    'occupation': 'wizard',
    'gender': 'male',
    'species': 'human',
    'skill': 'magic',
    'residency': 'Hogwarts'
}

sherlock_holmes = {
    'name': 'Sherlock Holmes',
    'occupation': 'detective',
    'gender': 'male',
    'species': 'human',
    'skill': 'deduction',
    'residency': 'London'
}

hermione_granger = {
    'name': 'Hermione Granger',
    'occupation': 'wizard',
    'gender': 'female',
    'species': 'human',
    'skill': 'magic',
    'residency': 'Hogwarts'
}

luke_skywalker = {
    'name': 'Luke Skywalker',
    'occupation': 'Jedi',
    'gender': 'male',
    'skill': 'the force',
    'equip': 'lightsaber',
    'residency': 'Tatooine'
}

characters = [
    spiderman,
    batman,
    superman,
    ironman,
    flash,
    sonic,
    wonder_woman,
    captain_america,
    thor,
    hulk,
    harry_potter,
    sherlock_holmes,
    hermione_granger,
    luke_skywalker
]

numbers = []

for n in range(20):
    remainder = (n % 2)
    
    numbers.append({
        'number': n,
        'division': n // 2,
        'remainder': remainder,
        'is_even': remainder == 0
    })