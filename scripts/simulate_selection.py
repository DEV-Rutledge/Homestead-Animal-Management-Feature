import json
from data.livestockbreed import SPECIES_BREEDS

print('SPECIES_BREEDS JSON:')
print(json.dumps(SPECIES_BREEDS, indent=2))

# Simulate user selecting species
for species in ['Poultry', 'Cattle', 'Goat']:
    print('\nSelected species:', species)
    item = SPECIES_BREEDS.get(species)
    breeds = []
    if isinstance(item, dict):
        for subgroup, lst in item.items():
            for b in lst:
                breeds.append(f"{subgroup} - {b}")
    else:
        breeds = item or []
    print('Breed options:')
    for b in breeds:
        print('-', b)
